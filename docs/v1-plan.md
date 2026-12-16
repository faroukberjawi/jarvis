# Jarvis v1 plan: typed chat window + dot sphere

Written 2026-12-16. Status: **plan only, no code yet.** Code starts only after fruk says OK.

## What v1 is

One window on the laptop. A glowing dot sphere sits on top, a chat box sits under it, and a side list shows your past chats (like Claude). You type a message, Jarvis answers word by word, and the sphere ripples while the words come in. It all runs offline on the laptop.

Not in v1: voice, wake word, screen reading, apps, web search, the Pi. Those come in later phases.

## The pieces (in plain words)

| Piece | What it is | Why this one |
|---|---|---|
| **Brain** | `qwen3:4b` in Ollama (already installed and tested) | Small enough for the 4 GB GPU. We send `think: false` so it answers right away instead of "thinking out loud" first. |
| **Jarvis server** | A small Python program using **FastAPI** | It sits between the window and Ollama. It holds the chat history and the "personality" text, and later it is where voice, tools and the Pi plug in. Runs only on your laptop (`127.0.0.1`), so nothing outside can reach it. |
| **Window** | A web page shown inside a desktop window by **pywebview** | Looks like a normal app window, not a browser tab. Uses Windows' built-in Edge engine, so nothing big to install. The same page can later run full-screen on the Pi. |
| **Sphere** | **Three.js** (a 3D drawing library), saved inside the project | Draws thousands of dots on the graphics card smoothly. The file is kept in the project, so it works with no internet. |

### How a message travels

1. You type "kifak?" and press Enter.
2. The window sends it to the Jarvis server.
3. The server adds the chat history and the personality text, and asks Ollama.
4. Ollama streams the answer back one piece at a time.
5. The server passes each piece to the window. The text appears, and the sphere "talks".

### How the sphere works

- About 6,000 dots placed evenly on a ball (a "Fibonacci sphere").
- A small graphics program (a shader) pushes each dot in and out using smooth noise, so the surface waves like liquid.
- Color goes blue → purple → pink across the ball, on a black background, with a soft glow.
- Three moods:
  - **Idle:** slow gentle waves, slow spin.
  - **Thinking:** waiting for the first word. Dots pulse faster.
  - **Talking:** each new piece of text gives the waves a kick, so it moves with the reply. In the voice phase this kick will come from the real sound volume instead.

## Chats (like Claude)

- Each time you open Jarvis, it starts a **new chat**.
- A **side list** shows past chats, newest first. Click one to reopen it and keep talking.
- A **New chat** button starts a fresh one any time.
- Each chat's name is taken from your first message (later Jarvis can name it itself).
- Chats are saved in one file on your laptop, `data/chats.db`, using **SQLite** (a small database built into Python, nothing to install). It is in `.gitignore`, so your chats never go to GitHub.
- You can delete a chat from the list.

## Files and folders

```
jarvis project/
├── README.md, PROGRESS_LOG.md, docs/
├── requirements.txt        list of Python add-ons to install
├── config.toml             settings: model name, think on/off, window size
├── run_jarvis.bat          double-click to start Jarvis
├── data/chats.db           your saved chats (private, not uploaded)
├── jarvis/                 the Python code
│   ├── main.py             starts the server and opens the window
│   ├── server.py           FastAPI: receives messages, streams answers
│   ├── brain.py            talks to Ollama (the only file that knows about Ollama)
│   ├── chats.py            saves, lists, reopens and deletes chats (SQLite)
│   └── persona.py          Jarvis's personality text (match how fruk talks: English, Arabic, Arabizi)
└── web/                    what the window shows
    ├── index.html          the page: sphere on top, chat below
    ├── style.css           colors and layout
    ├── chat.js             sending messages, showing answers as they arrive
    ├── sphere.js           the dot sphere and its moods
    └── vendor/three.module.js   Three.js, saved locally for offline use
```

Keeping Ollama inside `brain.py` means we can swap the model later (bigger model, fine-tuned Arabizi model) by changing one file or one setting.

## What gets installed (needs your OK)

Into a private Python "virtual environment" (`.venv` folder inside the project, so it doesn't touch the rest of the PC):

- `fastapi` and `uvicorn`: the small server
- `httpx`: lets Python talk to Ollama
- `pywebview`: the app window

Plus one download: the Three.js file (about 1 MB) saved into `web/vendor/`.

Size: about 10 MB to download, about 40 MB on disk. Time: 1 to 3 minutes on normal internet. The window also uses Microsoft Edge WebView2, which already comes with Windows 11.

The `.venv` folder is added to `.gitignore`, so it never goes to GitHub.

## Build steps (each one: I explain, you OK, then I build)

| # | Step | You can test it by | Best model / effort |
|---|---|---|---|
| 1 | Make the `.venv` and install the 3 add-ons | `run_jarvis.bat` prints "ready" | Sonnet, low |
| 2 | `brain.py` + `server.py`: chat with qwen3:4b, thinking off, streaming | Typing in a test page gets answers | Sonnet, medium |
| 3 | Chat window (`index.html`, `chat.js`, `style.css`) in pywebview, with past-chats list and New chat | A real Jarvis window opens, chats, and reopens old chats | Sonnet, medium |
| 4 | The sphere (`sphere.js`) with idle / thinking / talking moods | Sphere waves and reacts to replies | Opus, high (shader math and look matter most) |
| 5 | Persona + Arabizi test: 10 mixed messages, check replies | Replies match how you talk | Opus, medium |
| 6 | Polish, update README + PROGRESS_LOG, you commit in GitHub Desktop | Double-click start works every time | Sonnet, low |

## Things to watch

- **Windows "App Control for Business: Enforced"** was seen on this laptop. It might block the `.venv` Python or the `.bat` file. We find out at step 1; if blocked, we run with the normal Python 3.12 instead.
- **4 GB GPU:** qwen3:4b fits. The sphere uses the same GPU but very lightly.
- **Arabizi quality:** qwen3:4b is OK but not great at Lebanese Arabizi. v1 just measures it; fine-tuning is a later phase.

## Decisions (2026-12-16)

- Chats: like Claude. Past chats saved and reopenable, New chat button, a new chat each time Jarvis opens.
- Step 1 install: done 2026-12-16 (fastapi 0.168.1, uvicorn 0.57.0, httpx 0.29.0, pywebview 6.2.1; .venv 35.8 MB, ~2 min, nothing blocked).
- Window: desktop application (pywebview), not a website. Later: own icon, Start menu shortcut, maybe a single .exe.
