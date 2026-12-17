"""Starts Jarvis: the server in the background, then the Jarvis app window.

Run with:  run_jarvis.bat   (or  .venv\\Scripts\\python -m jarvis.main)
Server only (no window, for testing):  .venv\\Scripts\\python -m jarvis.main --server
"""
import os
import sys
import threading
import time

import httpx
import uvicorn

from .config import SERVER, ROOT

URL = f"http://{SERVER['host']}:{SERVER['port']}"


def run_server():
    uvicorn.run("jarvis.server:app", host=SERVER["host"], port=SERVER["port"], log_level="warning")


def wait_until_ready(timeout=20):
    end = time.time() + timeout
    while time.time() < end:
        try:
            if httpx.get(f"{URL}/api/health", timeout=1).status_code == 200:
                return True
        except httpx.HTTPError:
            pass
        time.sleep(0.2)
    return False


def main():
    if "--server" in sys.argv:
        print(f"Jarvis server running on {URL}")
        run_server()
        return

    import webview  # pywebview: draws Jarvis's own desktop window

    threading.Thread(target=run_server, daemon=True).start()
    if not wait_until_ready():
        sys.exit("Jarvis server did not start. Is port 8765 already in use?")
    webview.create_window("Jarvis", URL, width=1100, height=780, min_size=(720, 520),
                          background_color="#000000")
    webview.start(icon=str(ROOT / "jarvis.ico"))   # returns when the window is closed
    os._exit(0)   # close everything (server, voice, brain loader) so no Jarvis keeps running in the background


if __name__ == "__main__":
    main()
