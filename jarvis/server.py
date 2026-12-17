"""The Jarvis server: sits between the window and the brain.

Only reachable from this laptop (127.0.0.1).
"""
import asyncio
import json
import os
import re
import threading
from contextlib import asynccontextmanager
from urllib.parse import unquote

from fastapi import FastAPI, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import brain, chats, language, memory, persona, voice
from .brain import USED_NOTE, stream_reply
from .config import SERVER, VOICE, WEB_DIR
from .files import MAX_CHARS, read_file
from .tools import OUTPUTS_DIR
from .voice import speak_wav

# Tool use travels inside the reply stream between these two invisible characters;
# chat.js takes it out and shows a chip. Never spoken, never saved as reply text.
TOOL_START, TOOL_END = "\x1e", "\x1f"
ARABIC_LETTERS = voice.ARABIC
LOCAL_ORIGINS = {f"http://{h}:{SERVER['port']}" for h in ("127.0.0.1", "localhost")}


@asynccontextmanager
async def lifespan(app):
    """When Jarvis starts: load the brain and the voice in the background, so the first reply is fast."""
    app.state.warm = asyncio.create_task(brain.warm_up())   # kept in a variable so it isn't dropped
    threading.Thread(target=voice.warm_up, daemon=True).start()
    yield


app = FastAPI(title="Jarvis", lifespan=lifespan)


@app.middleware("http")
async def no_stale_window_files(request: Request, call_next):
    """The window must always load the newest web files, never an old saved copy."""
    response = await call_next(request)
    if not request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-cache"
    return response


class Attachment(BaseModel):
    name: str
    text: str


class UserMessage(BaseModel):
    text: str
    attachments: list[Attachment] = []


@app.get("/api/health")
def health():
    return {"ok": True}


@app.post("/api/chats")
def create_chat():
    return chats.new_chat()


@app.get("/api/chats")
def all_chats():
    return chats.list_chats()


@app.get("/api/chats/{chat_id}")
def one_chat(chat_id: str):
    chat = chats.get_chat(chat_id)
    if chat is None:
        raise HTTPException(404, "Chat not found")
    return chat


@app.delete("/api/chats/{chat_id}")
def remove_chat(chat_id: str):
    if not chats.delete_chat(chat_id):
        raise HTTPException(404, "Chat not found")
    return {"deleted": chat_id}


@app.post("/api/chats/{chat_id}/message")
async def send_message(chat_id: str, msg: UserMessage):
    """Save the user's message, then stream Jarvis's answer back as plain text."""
    chat = chats.get_chat(chat_id)
    if chat is None:
        raise HTTPException(404, "Chat not found")
    text = msg.text.strip()
    if not text and not msg.attachments:
        raise HTTPException(400, "Empty message")

    # The saved chat only notes the file names; the brain gets the files' text this one time.
    names = ", ".join(a.name for a in msg.attachments)
    saved = text + (f"\n[attached: {names}]" if names else "")
    for_brain = text or "Please look at the attached file."
    room = MAX_CHARS
    for a in msg.attachments:
        part = a.text[:room]
        room -= len(part)
        for_brain += f"\n\n--- Attached file: {a.name} ---\n{part}"
        if len(part) < len(a.text):
            for_brain += "\n[file cut here: too long]"

    chats.add_message(chat_id, "user", saved)
    history = chat["messages"] + [{"role": "user", "content": for_brain}]

    async def answer():
        pieces, used = [], []
        try:
            async for piece in stream_reply(history):
                if isinstance(piece, dict):   # he used a tool: tell the window (a hidden marker, not text)
                    used.append(piece["path"] if piece.get("path") else piece["label"])
                    yield TOOL_START + json.dumps(piece) + TOOL_END
                    continue
                pieces.append(piece)
                yield piece
        except Exception as e:  # show the problem in the chat instead of failing silently
            note = f"\n[Jarvis problem: {e}]"
            pieces.append(note)
            yield note
        finally:
            if pieces or used:
                note = f"[used: {', '.join(dict.fromkeys(used))}]\n" if used else ""
                chats.add_message(chat_id, "assistant", note + "".join(pieces).strip())

    return StreamingResponse(answer(), media_type="text/plain; charset=utf-8")


@app.post("/api/chats/{chat_id}/spoken")
async def spoken(chat_id: str):
    """What Jarvis says out loud about his last answer (streamed text; the window turns it into sound).

    Short plain answers are said as they are. Math, lists, code and long answers get a short
    spoken explanation from the brain instead of being read word for word.
    """
    chat = chats.get_chat(chat_id)
    if chat is None:
        raise HTTPException(404, "Chat not found")
    msgs = chat["messages"]
    if not msgs or msgs[-1]["role"] != "assistant":
        return Response(status_code=204)
    used = (USED_NOTE.match(msgs[-1]["content"]) or [""])[0]   # "[used: calculator]"
    answer = USED_NOTE.sub("", msgs[-1]["content"]).strip()
    question = next((m["content"] for m in reversed(msgs) if m["role"] == "user"), "")
    lang = persona.reply_language(msgs[:-1])
    if lang == language.ARABIC or not answer or ARABIC_LETTERS.search(answer):
        return Response(status_code=204)   # George only speaks English and Arabizi for now
    if answer.startswith("[Jarvis problem"):
        return StreamingResponse(iter(["Something went wrong there. The details are on screen."]),
                                 media_type="text/plain; charset=utf-8")
    if not brain.needs_spoken_version(answer, question, used):
        return StreamingResponse(iter([answer]), media_type="text/plain; charset=utf-8")

    async def talk():
        said = False
        try:
            async for piece in brain.stream_spoken(question, answer, lang):
                said = True
                yield piece
        except Exception:   # brain busy or down: say the first sentence instead
            if not said:
                yield re.split(r"(?<=[.!?])\s", answer, maxsplit=1)[0][:200]

    return StreamingResponse(talk(), media_type="text/plain; charset=utf-8")


@app.get("/api/voice")
def voice_settings():
    """Tells the window if Jarvis should speak, and how strong the echo effect is."""
    return {"enabled": bool(VOICE.get("enabled")), "echo": VOICE.get("echo", 0)}


@app.post("/api/speak")
async def speak(msg: UserMessage):
    """Turn one sentence into speech (a WAV file). 204 = nothing to say."""
    # Kokoro is slow-ish work, so it runs in a side thread and the server stays responsive.
    audio = await run_in_threadpool(speak_wav, msg.text)
    if not audio:
        return Response(status_code=204)
    return Response(audio, media_type="audio/wav")


# --- Jarvis's notebook (memory.py): lessons and facts about you ---

class MemoryItem(BaseModel):
    kind: str   # "lessons" or "about_me"
    text: str


class LearnCheck(BaseModel):
    user_text: str     # what you just said
    before: str = ""   # Jarvis's reply just before it (the one you may be correcting)


@app.get("/api/memory")
def get_memory():
    return memory.load()


@app.post("/api/memory")
def add_memory(item: MemoryItem):
    saved = memory.add(item.kind, item.text)
    if saved is None:
        raise HTTPException(400, "Empty, unknown kind, or already saved")
    return saved


@app.delete("/api/memory/{item_id}")
def delete_memory(item_id: str):
    if not memory.delete(item_id):
        raise HTTPException(404, "Not found")
    return {"deleted": item_id}


@app.post("/api/learn")
async def learn(check: LearnCheck):
    """Called by the window after each reply. If your message looks like a correction or a fact
    about you, ask the brain to write it down as one short line, and save it."""
    if not memory.worth_checking(check.user_text):
        return {"saved": []}
    prompt = memory.EXTRACT_PROMPT.format(before=check.before[-600:] or "(none)", user=check.user_text[:1000])
    try:
        answer = await brain.ask_json(prompt)
    except Exception:
        return {"saved": []}   # learning is a bonus: never break the chat over it
    saved = []
    for it in answer.get("items", []) if isinstance(answer, dict) else []:
        kind = {"lesson": "lessons"}.get(it.get("kind"), it.get("kind"))
        item = memory.add(kind, str(it.get("text", "")))
        if item:
            saved.append(item)
    return {"saved": saved}


@app.post("/api/open-outputs")
def open_outputs(request: Request):
    """Open the outputs folder (where Jarvis saves files) in File Explorer. This laptop only."""
    origin = request.headers.get("origin")
    if request.client.host not in ("127.0.0.1", "::1") or (origin and origin not in LOCAL_ORIGINS):
        raise HTTPException(403, "Only Jarvis's own window may do this")
    OUTPUTS_DIR.mkdir(exist_ok=True)
    os.startfile(OUTPUTS_DIR)   # always this one fixed folder; nothing from the request is used
    return {"opened": str(OUTPUTS_DIR)}


@app.post("/api/extract")
async def extract(request: Request):
    """The window sends one attached file (raw bytes, its name in the X-Filename header).
    We send back its text, or a note saying why we can't read it."""
    name = unquote(request.headers.get("X-Filename", "file"))
    data = await request.body()
    if len(data) > 25 * 1024 * 1024:
        raise HTTPException(413, "File too big (max 25 MB)")
    return await run_in_threadpool(read_file, name, data)


# The window's files (sphere and chat page) are served from web/ once they exist (step 3).
if WEB_DIR.is_dir():
    app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")
