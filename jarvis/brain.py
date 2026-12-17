"""The only file that talks to Ollama. Swap models here (or in config.toml)."""
import json
import re
from collections.abc import AsyncIterator
from pathlib import Path

import httpx

from .config import BRAIN, ROOT
from .persona import build_system_prompt
from .tools import LABELS, SCHEMAS, run_tool

# The model sometimes adds emojis even when told not to; strip them out.
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿️‍]+")
# Saved replies start with a "[used: calculator]" note; the brain must not see (and copy) it.
USED_NOTE = re.compile(r"^\[used: [^\]\n]*\]\n?")
MAX_TOOL_ROUNDS = 3


async def warm_up() -> None:
    """Load the model into memory now, so the first real question is answered fast.

    Asking Ollama with no prompt only loads the model; it answers nothing.
    """
    body = {"model": BRAIN["model"], "keep_alive": BRAIN.get("keep_alive", "30m")}
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(10.0, read=120.0)) as client:
            await client.post(f"{BRAIN['ollama_url']}/api/generate", json=body)
    except httpx.HTTPError:
        pass   # Ollama not running yet: the first question will just be slower


async def ask_json(prompt: str) -> dict:
    """One quick, non-streamed question to the same model, answered as JSON (used for learning)."""
    body = {
        "model": BRAIN["model"],
        "messages": [{"role": "user", "content": prompt}],
        "think": BRAIN["think"],
        "stream": False,
        "format": "json",
        "options": {"temperature": 0},
        "keep_alive": BRAIN.get("keep_alive", "30m"),
    }
    async with httpx.AsyncClient(timeout=httpx.Timeout(10.0, read=120.0)) as client:
        resp = await client.post(f"{BRAIN['ollama_url']}/api/chat", json=body)
        resp.raise_for_status()
        return json.loads(resp.json()["message"]["content"])


def _tool_event(name: str, result: str) -> dict:
    """What the window shows about one tool use (a small grey chip above the reply)."""
    event = {"tool": name, "label": LABELS.get(name, name), "ok": not result.startswith("Error")}
    if name == "save_file" and event["ok"]:
        full = Path(result.split(" to ", 1)[1])
        event["path"] = str(full.relative_to(ROOT)) if full.is_relative_to(ROOT) else str(full)
    return event


async def stream_reply(history: list[dict]) -> AsyncIterator[str | dict]:
    """Send the chat to Ollama and yield the answer piece by piece.

    history: [{"role": "user" or "assistant", "content": "..."}], oldest first.
    Yields text pieces (str). When the brain uses a tool, also yields one dict per tool
    ({"tool", "label", "ok", maybe "path"}) so the window can show it.
    """
    messages = [{"role": "system", "content": build_system_prompt(history)}]   # includes what he learned
    for m in history[-BRAIN["keep_last"]:]:
        if m["role"] == "assistant":
            m = {**m, "content": USED_NOTE.sub("", m["content"])}
        messages.append(m)

    timeout = httpx.Timeout(10.0, read=300.0)  # the first word can take a while if the model is loading
    async with httpx.AsyncClient(timeout=timeout) as client:
        for round_no in range(MAX_TOOL_ROUNDS + 1):
            body = {
                "model": BRAIN["model"],
                "messages": messages,
                "think": BRAIN["think"],
                "stream": True,
                "keep_alive": BRAIN.get("keep_alive", "30m"),
            }
            if round_no < MAX_TOOL_ROUNDS:   # last round: no tools, so he has to answer
                body["tools"] = SCHEMAS
            text, calls = [], []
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
                    msg = part.get("message", {})
                    calls += msg.get("tool_calls") or []
                    piece = EMOJI.sub("", msg.get("content", ""))
                    if piece:
                        text.append(piece)
                        yield piece
                    if part.get("done"):
                        break
            if not calls:
                return
            # He asked for tools: run them, hand back the results, and let him continue.
            messages.append({"role": "assistant", "content": "".join(text), "tool_calls": calls})
            for call in calls:
                fn = call.get("function", {})
                name, args = fn.get("name", ""), fn.get("arguments", {})
                if isinstance(args, str):   # some models send the inputs as a JSON string
                    try:
                        args = json.loads(args)
                    except json.JSONDecodeError:
                        args = None
                result = run_tool(name, args)
                yield _tool_event(name, result)
                messages.append({"role": "tool", "content": result, "tool_name": name})
            if text:
                yield "\n\n"   # keep the words before and after the tool apart
