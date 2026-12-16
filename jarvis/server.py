"""The Jarvis server: sits between the window and the brain.

Only reachable from this laptop (127.0.0.1).
"""
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import chats
from .brain import stream_reply
from .config import WEB_DIR

app = FastAPI(title="Jarvis")


class UserMessage(BaseModel):
    text: str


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
    if not text:
        raise HTTPException(400, "Empty message")

    chats.add_message(chat_id, "user", text)
    history = chat["messages"] + [{"role": "user", "content": text}]

    async def answer():
        pieces = []
        try:
            async for piece in stream_reply(history):
                pieces.append(piece)
                yield piece
        except Exception as e:  # show the problem in the chat instead of failing silently
            note = f"\n[Jarvis problem: {e}]"
            pieces.append(note)
            yield note
        finally:
            if pieces:
                chats.add_message(chat_id, "assistant", "".join(pieces))

    return StreamingResponse(answer(), media_type="text/plain; charset=utf-8")


# The window's files (sphere and chat page) are served from web/ once they exist (step 3).
if WEB_DIR.is_dir():
    app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")
