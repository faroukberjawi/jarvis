r"""Asks the real brain (Ollama must be running) the questions that went wrong before, and prints
what Jarvis writes and what he would say out loud, with timings. Nothing is saved to your chats.
Run:  .venv\Scripts\python tests\live_check.py
"""
import asyncio
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from jarvis import brain, language, persona, voice  # noqa: E402

CHATS = [
    ["hii jarvis", "what time is it ?"],
    ["convert 72f to celcius"],
    ["what is 17 times 23?"],
    ["can you curse ?", "talk and swear"],
    ["kifak 3am tefham 3laye"],
    ["can you explain el photosynthesis bi kelmten?"],
    ["cant you speak arabic why didnt the voice come ?"],
    ["what updates you got since our last chat ?"],
    ["shu a7san tari2a 2edros la exam?"],
]
BAD = ["2edros", "tari2a", "kif fiye se3dak", "shway", "2albe"]


async def run():
    problems = 0
    for chat in CHATS:
        history = []
        print("=" * 70)
        for q in chat:
            history.append({"role": "user", "content": q})
            t0 = time.time()
            first, text, tools = None, "", []
            async for piece in brain.stream_reply(history):
                if isinstance(piece, dict):
                    tools.append(piece["label"])
                    continue
                first = first or time.time() - t0
                text += piece
            total = time.time() - t0
            history.append({"role": "assistant", "content": text})
            lang = persona.reply_language(history[:-1])
            print(f"YOU: {q}\n  [{lang}] tools={tools} first word {first or 0:.1f}s, done {total:.1f}s")
            print("  WRITES:", text.strip().replace("\n", " / ")[:700])
        t0 = time.time()
        if brain.needs_spoken_version(text, chat[-1], ", ".join(tools)):
            spoken = "".join([p async for p in brain.stream_spoken(chat[-1], text, lang)])
        else:
            spoken = text
        print(f"  SAYS ({time.time() - t0:.1f}s):", voice.clean(spoken)[:400])
        if lang != language.ARABIZI and "kif fiye" in (text + spoken).lower():
            problems += 1
            print("  !! lesson phrase added where it does not fit")
        if lang == language.ENGLISH:
            found = [w for w in BAD if w in text.lower()]
            if found:
                problems += 1
                print("  !! Arabizi words in an English reply:", found)
        if "calculate(" in text or "convert_units(" in text:
            problems += 1
            print("  !! tool call written as text")
    print("=" * 70)
    print("problems found:", problems)


asyncio.run(run())
