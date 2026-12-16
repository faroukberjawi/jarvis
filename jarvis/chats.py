"""Saves chats on this laptop in data/chats.db (SQLite, built into Python)."""
import sqlite3
import time
import uuid

from .config import DATA_DIR

DB_PATH = DATA_DIR / "chats.db"


def _db() -> sqlite3.Connection:
    DATA_DIR.mkdir(exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript("""
        CREATE TABLE IF NOT EXISTS chats (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            created REAL NOT NULL,
            updated REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id TEXT NOT NULL REFERENCES chats(id) ON DELETE CASCADE,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created REAL NOT NULL
        );
    """)
    return con


def new_chat() -> dict:
    now = time.time()
    chat = {"id": uuid.uuid4().hex, "title": "New chat", "created": now, "updated": now}
    with _db() as con:
        con.execute("INSERT INTO chats VALUES (:id, :title, :created, :updated)", chat)
    return chat


def list_chats() -> list[dict]:
    """Chats that have at least one message, newest first."""
    with _db() as con:
        rows = con.execute("""
            SELECT c.* FROM chats c
            WHERE EXISTS (SELECT 1 FROM messages m WHERE m.chat_id = c.id)
            ORDER BY c.updated DESC
        """).fetchall()
    return [dict(r) for r in rows]


def get_chat(chat_id: str) -> dict | None:
    with _db() as con:
        chat = con.execute("SELECT * FROM chats WHERE id = ?", (chat_id,)).fetchone()
        if chat is None:
            return None
        msgs = con.execute(
            "SELECT role, content FROM messages WHERE chat_id = ? ORDER BY id", (chat_id,)
        ).fetchall()
    return {**dict(chat), "messages": [dict(m) for m in msgs]}


def add_message(chat_id: str, role: str, content: str) -> None:
    now = time.time()
    with _db() as con:
        con.execute(
            "INSERT INTO messages (chat_id, role, content, created) VALUES (?, ?, ?, ?)",
            (chat_id, role, content, now),
        )
        con.execute("UPDATE chats SET updated = ? WHERE id = ?", (now, chat_id))
        # Name the chat after the first thing the user said.
        if role == "user":
            title = " ".join(content.split())[:40] or "New chat"
            con.execute(
                "UPDATE chats SET title = ? WHERE id = ? AND title = 'New chat'", (title, chat_id)
            )


def delete_chat(chat_id: str) -> bool:
    with _db() as con:
        cur = con.execute("DELETE FROM chats WHERE id = ?", (chat_id,))
    return cur.rowcount > 0
