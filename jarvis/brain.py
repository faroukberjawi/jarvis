"""The only file that talks to Ollama. Swap models here (or in config.toml)."""
import json
import re
from collections.abc import AsyncIterator

import httpx

from .config import BRAIN
from .persona import SYSTEM_PROMPT

# The model sometimes adds emojis even when told not to; strip them out.
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿️‍]+")


async def stream_reply(history: list[dict]) -> AsyncIterator[str]:
    """Send the chat to Ollama and yield the answer piece by piece.

    history: [{"role": "user" or "assistant", "content": "..."}], oldest first.
    """
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages += history[-BRAIN["keep_last"]:]
    body = {
        "model": BRAIN["model"],
        "messages": messages,
        "think": BRAIN["think"],
        "stream": True,
    }
    timeout = httpx.Timeout(10.0, read=300.0)  # the first word can take a while if the model is loading
    async with httpx.AsyncClient(timeout=timeout) as client:
        async with client.stream("POST", f"{BRAIN['ollama_url']}/api/chat", json=body) as resp:
            if resp.status_code != 200:
                detail = (await resp.aread()).decode(errors="replace")
                raise RuntimeError(f"Ollama error {resp.status_code}: {detail}")
            async for line in resp.aiter_lines():
                if not line:
                    continue
                part = json.loads(line)
                if "error" in part:
                    raise RuntimeError(f"Ollama error: {part['error']}")
                piece = EMOJI.sub("", part.get("message", {}).get("content", ""))
                if piece:
                    yield piece
                if part.get("done"):
                    break
