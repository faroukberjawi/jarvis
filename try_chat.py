r"""Step 2 test: chat with Jarvis in the terminal, through the real server.

1. Start the server:   .venv\Scripts\python -m jarvis.main --server
2. In a second window: .venv\Scripts\python try_chat.py
Type "exit" to quit.
"""
import sys

import httpx

URL = "http://127.0.0.1:8765"

try:
    chat = httpx.post(f"{URL}/api/chats").json()
except httpx.ConnectError:
    sys.exit("Jarvis server is not running. Start it with: .venv\\Scripts\\python -m jarvis.main --server")

print("New chat started. Type a message (or 'exit').")
while True:
    text = input("\nYou: ").strip()
    if text.lower() in {"exit", "quit"}:
        break
    if not text:
        continue
    print("Jarvis: ", end="", flush=True)
    with httpx.stream("POST", f"{URL}/api/chats/{chat['id']}/message",
                      json={"text": text}, timeout=300) as r:
        for piece in r.iter_text():
            print(piece, end="", flush=True)
    print()
