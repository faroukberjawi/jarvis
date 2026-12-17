"""The only file that talks to Ollama. Swap models here (or in config.toml)."""
import json
import re
from collections.abc import AsyncIterator
from pathlib import Path

import httpx

from .config import BRAIN, ROOT
from . import language
from .persona import build_system_prompt, reply_language
from .tools import LABELS, SCHEMAS, run_tool

# The model sometimes adds emojis even when told not to; strip them out.
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿️‍]+")
# Saved replies start with a "[used: calculator]" note; the brain must not see (and copy) it.
USED_NOTE = re.compile(r"^\[used: [^\]\n]*\]\n?")
# Swearing is off by default. When the owner asks for it (or swears at Jarvis), a small brain
# tends to talk ABOUT swearing instead of doing it, so we tell it plainly at the end.
SWEAR_ASK = re.compile(r"\b(swear|curse|cuss|insult me|roast me|talk dirty|use bad words|bad words)\b", re.IGNORECASE)
SWEAR_HINT = (" The owner asked you to swear: do it right now, using real swear words (fuck, shit, damn, bastard, asshole)"
              " in your reply, in a friendly joking way. Do not talk about swearing and do not refuse.")
MAX_TOOL_ROUNDS = 3
REPLY_ROOM = 1500   # tokens kept free for his answer
# Normal chats use the small memory, which fits fully on the 4 GB graphics card (fast).
# Only a chat with big files switches to the big one (part of the brain then runs on the CPU: slower).
SMALL_CTX = int(BRAIN.get("context", 4096))
BIG_CTX = int(BRAIN.get("context_big", 8192))
_last_ctx = SMALL_CTX   # use the same size for the next call, so Ollama doesn't reload the brain


async def warm_up() -> None:
    """Load the model into memory now, so the first real question is answered fast.

    Asking Ollama with no prompt only loads the model; it answers nothing.
    """
    body = {"model": BRAIN["model"], "keep_alive": BRAIN.get("keep_alive", "30m"),
            "options": {"num_ctx": SMALL_CTX}}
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
        "options": {"temperature": 0, "num_ctx": _last_ctx},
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


def _tokens(text: str) -> int:
    """A rough, safe guess of how many tokens a text costs (Arabic and numbers cost more)."""
    return len(text) // 3 + 4


def _fit_history(history: list[dict], room: int) -> list[dict]:
    """The newest messages that fit in `room` tokens (always at least the latest one)."""
    kept, used = [], 0
    for m in reversed(history[-BRAIN["keep_last"]:]):
        cost = _tokens(m["content"])
        if kept and used + cost > room:
            break
        kept.append(m)
        used += cost
    return list(reversed(kept))


# A small brain sometimes WRITES a tool call as text, like: calculate("(72 - 32) * 5/9")
# instead of really calling it. We catch that at the start of a reply and run the tool for real.
TEXT_CALL = re.compile(r"^\s*`*\s*(get_time|calculate|convert_units|save_file|find_files|teach_pronunciation)\s*\(([^\n]*)\)\s*`*(?:\n|$)")
_ARG = re.compile(r"""\s*(?:(\w+)\s*[=:]\s*)?("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|[^,]+)\s*(?:,|$)""")
_ARG_NAMES = {"calculate": ["expression"], "convert_units": ["value", "from_unit", "to_unit"],
              "save_file": ["filename", "content"], "get_time": [], "find_files": ["query"],
              "teach_pronunciation": ["word", "spelled"]}


def _maybe_text_call(text: str) -> bool:
    """Could this start of a reply still turn into a written tool call? (then hold it back)"""
    t = text.lstrip(" `\n")
    if not t:
        return True
    return len(t) < 500 and "\n" not in t.rstrip("\n") and any(name.startswith(t) or t.startswith(name) for name in _ARG_NAMES)


def _parse_text_call(text: str) -> tuple[str, dict] | None:
    m = TEXT_CALL.match(text)
    if not m:
        return None
    name, raw = m.group(1), m.group(2).strip()
    if name == "calculate" and raw and raw[0] not in "\"'" and "=" not in raw:
        return name, {"expression": raw}      # calculate(2+2) without quotes
    args, names = {}, _ARG_NAMES[name]
    for i, a in enumerate(x for x in _ARG.finditer(raw) if x.group(2)):
        key = a.group(1) or (names[i] if i < len(names) else None)
        if key is None:
            return None
        val = a.group(2).strip()
        if val[:1] in "\"'":
            val = val[1:-1]
        args[key] = val
    return name, args


async def stream_reply(history: list[dict]) -> AsyncIterator[str | dict]:
    """Send the chat to Ollama and yield the answer piece by piece.

    history: [{"role": "user" or "assistant", "content": "..."}], oldest first.
    Yields text pieces (str). When the brain uses a tool, also yields one dict per tool
    ({"tool", "label", "ok", maybe "path"}) so the window can show it.
    """
    lang = reply_language(history)
    system = build_system_prompt(history, lang)   # includes the language rule and what he learned
    global _last_ctx
    fixed = _tokens(system) + REPLY_ROOM + 200
    kept = _fit_history(history, SMALL_CTX - fixed)
    if sum(_tokens(m["content"]) for m in kept) + fixed > SMALL_CTX or len(kept) < 2 <= len(history):
        kept = _fit_history(history, BIG_CTX - fixed)   # a big file: use the big memory
        ctx = BIG_CTX
    else:
        ctx = SMALL_CTX
    _last_ctx = ctx
    messages = [{"role": "system", "content": system}]
    for m in kept:
        if m["role"] == "assistant":
            m = {**m, "content": USED_NOTE.sub("", m["content"])}
        messages.append(m)
    # Said again right at the end, where a small brain pays the most attention.
    latest = next((m["content"] for m in reversed(history) if m["role"] == "user"), "")
    hint = SWEAR_HINT if SWEAR_ASK.search(latest) else ""
    messages.append({"role": "system", "content": language.instruction(lang)
                     + " Answer the latest message above." + hint})

    timeout = httpx.Timeout(10.0, read=300.0)  # the first word can take a while if the model is loading
    async with httpx.AsyncClient(timeout=timeout) as client:
        for round_no in range(MAX_TOOL_ROUNDS + 1):
            body = {
                "model": BRAIN["model"],
                "messages": messages,
                "think": BRAIN["think"],
                "stream": True,
                "keep_alive": BRAIN.get("keep_alive", "30m"),
                # num_predict: a stop in case the small brain gets stuck repeating itself
                "options": {"num_ctx": ctx, "num_predict": 1500, "repeat_penalty": 1.1},
            }
            tools_on = round_no < MAX_TOOL_ROUNDS   # last round: no tools, so he has to answer
            if tools_on:
                body["tools"] = SCHEMAS
            text, calls = [], []
            held = ""              # the start of the reply, held back while it might be a written tool call
            checking = tools_on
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
                    if piece and checking:
                        held += piece
                        found = _parse_text_call(held) if "\n" in held else None   # wait for the whole line
                        if found:                       # he wrote a tool call as text: do it for real
                            name, args = found
                            calls.append({"function": {"name": name, "arguments": args}})
                            held = ""
                            break
                        if _maybe_text_call(held):
                            continue                    # not sure yet: wait for a few more words
                        checking, piece, held = False, held, ""
                    if piece:
                        text.append(piece)
                        yield piece
                    if part.get("done"):
                        break
            if held:                                    # the reply ended while still being checked
                found = _parse_text_call(held)
                if found:
                    calls.append({"function": {"name": found[0], "arguments": found[1]}})
                else:
                    text.append(held)
                    yield held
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


# ---------- The spoken version: Jarvis explains his answer out loud instead of reading it ----------

SPOKEN_PROMPT = """You are Jarvis, talking out loud to your owner. Your written answer is already on his screen.
Now SAY it to him in a natural, casual way, like a friend explaining, in {length}.
- Explain the answer, don't read it. For a calculation or conversion, ALWAYS say the steps and what comes out
  (for example: "To go from Fahrenheit to Celsius you take away 32, then times by five ninths, so 72 comes out to about 22 degrees."
  or "17 times 23: 17 times 20 is 340, plus 17 times 3 is 51, so 391.").
- For a long answer, code, a list or a file, give the main point in a few words and say the details are on screen.
- No symbols, no lists, no code, no markdown, no emojis. Write numbers so they are easy to say. Round long decimals.
- {language}
- Only output what you will say. Do not start with "Sure" or repeat his question. Talk to him as "you".
- Do not add greetings, catchphrases or questions that are not in the written answer.

His message: {question}

Your written answer: {answer}"""

SPOKEN_LANGUAGE = {
    language.ENGLISH: "Speak English only.",
    language.ARABIZI: "Speak English.",   # the 4B brain's spoken Arabizi was broken
    language.MIXED: "Speak English.",   # a small brain makes up Arabizi words when it mixes
}
HARD_TO_SAY = re.compile(r"[=*/^<>{}\[\]`|#_\\]|\d\s*[-+x×÷]\s*\d|\n\s*([-*•]|\d+[.)])\s|\n\n")


MATH_QUESTION = re.compile(r"\d\s*[-+x×*/÷^%]\s*\d|\b(convert|times|plus|minus|divided|multipl|calculat|percent|"
                           r"how (much|many)|square root|celsius|fahrenheit|km|miles?|kg|pounds?)\b", re.IGNORECASE)


def needs_spoken_version(answer: str, question: str = "", used: str = "") -> bool:
    """Short, plain answers are just said as they are. Math, long answers, lists and code
    get a spoken explanation instead."""
    if "calculator" in used or "units" in used or MATH_QUESTION.search(question):
        return True
    return len(answer) > 160 or bool(HARD_TO_SAY.search(answer))


async def stream_spoken(question: str, answer: str, lang: str) -> AsyncIterator[str]:
    """Stream a short spoken version of an answer (for the voice only, never shown)."""
    long_answer = len(answer) > 600
    prompt = SPOKEN_PROMPT.format(
        length="two to four short sentences" if long_answer else "one to three short sentences",
        language=SPOKEN_LANGUAGE.get(lang, SPOKEN_LANGUAGE[language.ENGLISH]),
        question=question[:1500], answer=answer[:4000])
    body = {
        "model": BRAIN["model"],
        "messages": [{"role": "user", "content": prompt}],
        "think": BRAIN["think"],
        "stream": True,
        "keep_alive": BRAIN.get("keep_alive", "30m"),
        "options": {"num_ctx": _last_ctx, "num_predict": 160, "temperature": 0.6},
    }
    async with httpx.AsyncClient(timeout=httpx.Timeout(10.0, read=120.0)) as client:
        async with client.stream("POST", f"{BRAIN['ollama_url']}/api/chat", json=body) as resp:
            if resp.status_code != 200:
                return
            async for line in resp.aiter_lines():
                if not line:
                    continue
                part = json.loads(line)
                piece = EMOJI.sub("", part.get("message", {}).get("content", ""))
                if piece:
                    yield piece
                if part.get("done"):
                    break
