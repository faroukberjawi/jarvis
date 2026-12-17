# Jarvis: handoff document (for Claude Code)

Written 2026-12-17 (about 02:00 UTC / 04:00 Lebanon time). Owner: **fruk** (GitHub `faroukberjawi`, repo `faroukberjawi/jarvis`, private).
Code folder on the laptop: `C:\Users\farou\Desktop\jarvis project` (a GitHub Desktop clone of the repo).

Part 1 is the story: what Jarvis is, fruk's rules, what's done, where we stopped, what's next.
Part 2 is **all current code, in full**, file by file (everything except the Three.js library, the voice model files, and private data).

---

## Part 1

### 1. What Jarvis is

A private personal assistant that fruk builds himself, so he understands and trusts every part (it will see secrets and control the computer).

- **Fully self-hosted, private, offline-first.** No paid cloud brain. A paid "online toggle" (Claude/GPT/Gemini) may come later, off by default.
- **A desktop app, not a website.** A Python server (FastAPI) on `127.0.0.1:8765`, shown in its own window with `pywebview`. It starts from a Start menu shortcut (no console window).
- **The brain:** Ollama running `qwen3:4b-instruct` locally (about 2.5 GB, about 1 to 3 s per reply).
- **The voice:** Kokoro (`kokoro-onnx`, int8), voice `bm_george` (British man, "movie Jarvis" feel), on the CPU, with a small echo effect.
- **The look:** no face. A 3D sphere of glowing dots (Three.js), black background, blue to purple to pink, with a wavy liquid surface that moves only when he talks.
- **Languages:** fruk writes English, Arabic, and Lebanese Arabizi ("kifak 3am tefham 3laye", 2=hamza, 3=ain, 5=kha, 7=ha), often mixed in one sentence.
- **Big picture:** an "ask me anything" assistant like a private Claude. It hears (wake word, mic), talks, sees the screen, opens apps, does tasks (agent loop), searches the web and his study files, and later controls the smart home. The laptop is the private server. A Raspberry Pi 4 (4 GB) is the always-on "body" (mic, speaker, sphere screen).

**Hardware:** HP Victus 15, Windows 11 Home, i5-12450H, 16 GB RAM, RTX 3050 laptop GPU with **4 GB VRAM**. Python 3.12.10, Ollama 0.40.x. Home internet is slow (about 300 to 600 KB/s), with frequent power cuts (UPS, sometimes on battery). The Pi has had under-voltage (`throttled=0x50000`), so it needs the official 3 A power supply and a powered hub for its SSD.

### 2. fruk's rules and preferences (follow these every time)

1. **Ask before** writing code, installing anything, downloading anything, or changing files on the laptop or the Pi. Approve **one step at a time**.
2. **Big downloads only on home Wi-Fi.** Ask each time. If he says he's on the iPhone hotspot, **pause or stop immediately** and tell him how much data was used.
3. **Model and effort:** at each step, say which Claude model and effort setting fits it best. If a step needs a stronger model than the one running, **PAUSE and wait for him to switch**. Don't just mention it and carry on.
4. **Jarvis never flatly says "I can't".** He always does the best version possible now (steps, a draft, a plan), then mentions in one line what's coming later.
5. **Testing:** test everything you can yourself and be sure about, without asking. Only bring him the things that need his own eyes, ears or judgment (how the voice sounds, typing speed, how natural the language feels).
6. **Explain simply.** fruk knows no git and wants to understand what each part of the program is made of. Use plain words and short click-by-click steps.
7. **Order:** do every upgrade that needs no download first, test it, and only then do the download steps, one at a time.
8. **GPU rental:** when a step really needs one (fine-tuning, a big "think harder" brain), tell him without being asked: which GPU, why, exact signup steps, and the cost.
9. **Long chats:** when a chat gets long, tell him to open a new one and say exactly what to paste into it.
10. **Safety that stays no matter what:** Jarvis asks before anything that sends, buys or deletes for real. fruk does his own logins.
11. **Git:** fruk commits and pushes with **GitHub Desktop** (Commit, then Push origin). Remind him when there's uncommitted work.
12. **Laptop on battery:** keep tests light, check the battery, stop at 20%.

What he wants from Jarvis's personality: casual, like a close friend, **swearing allowed**, no lectures or warnings he didn't ask for, answers straight. He replies in the language fruk used (see 4).

### 3. Everything done so far

**Setup (Dec 15-16):** Python 3.12, Ollama, `.venv` + `requirements.txt` (fastapi, uvicorn, httpx, pywebview, kokoro-onnx, pypdf). The plan doc is in `docs/` (PDF + `v1-plan.md`).

**v1 (Dec 16-17)**, committed and pushed (`0d578e5`, then `5ddeaf9` "Voice, new input bar, learning notebook and built-in tools"):
- The chat window works like Claude: a past-chats list, New chat, and a new chat on every open. Chats are saved in SQLite (`data/chats.db`, gitignored).
- The dot sphere (Three.js, in `web/vendor/`).
- `qwen3:4b-instruct` (the plain `qwen3:4b` was thinking-only and leaked its thinking). Emojis are filtered out.
- A Start menu shortcut and a custom icon (`jarvis.ico` from `tools/make_icon.py`).
- Kokoro voice "George", a speaker mute button (top right), and warm-up so the first word comes fast (`keep_alive` 30 min).
- A Claude-style input bar. The "+" menu attaches files (text, code, PDF via pypdf; photos wait for a vision brain). The mic and voice-mode buttons are stubs in `web/mic.js`, waiting for Whisper.
- **Learning notebook** (`jarvis/memory.py`, `data/memory.json`): lessons (corrections) and facts about fruk are added to every chat. They're learned automatically when he corrects Jarvis, or with the "Teach" link, and there's a Memory panel to see, add and delete them.
- **Built-in tools** (`jarvis/tools.py`, Ollama tool calling): clock, a safe calculator (reads math with `ast`, never runs text as code), a unit converter, and `save_file` (writes only into `outputs/`).

**Bug-fix batch from fruk's first real test (Dec 17, night). NOT committed yet: fruk must Commit + Push.**
1. "Idris" bug: George was saying "2edros". The Arabizi word list in the instructions made the 4B brain stick words onto every answer ("2edros?", "3am tari2a", "shway"). Now the list only goes in when fruk writes Arabizi, and it's labelled "to understand only".
2. Language mirroring: the new `jarvis/language.py` detects the latest message (English / Arabic / Arabizi / mixed). "Speak to me in X" sticks until he says "stop …". The rule is repeated as the last system message. **Decision after testing:** the 4B brain writes looping nonsense when it answers in Arabizi, so for now it **understands Arabizi but answers in clear English** (maybe one word like "akid"). Full Arabizi replies wait for a bigger or trained brain.
3. **The voice explains, it doesn't read.** After a reply, the window calls `POST /api/chats/{id}/spoken`. Short plain answers are said as they are. Math, conversions, long answers, lists and code get a short spoken explanation from the brain ("take away 32, then times five ninths, so about 22"). Arabic-script answers stay silent (George is English only).
4. Speech cleanup (`voice.say_nicely`): Dec → December, 03:00 AM → 3 AM, no time zone codes, symbols turned into words, Arabizi numbers turned into sounds (3→a, 7→h, 2→').
5. Memory size: `context = 4096` by default (fits the 4 GB GPU). `context_big = 8192` is used only when a big file is attached (that fixed the "4629 tokens exceeds 4096" PDF error). History is trimmed to fit.
6. If the brain *writes* a tool call as text (`calculate("...")`), it's caught and the tool runs for real.
7. Persona: a correct list of what he can do (he does have a voice), "do it when told" (he kept asking "want me to swear?"), say "you" not "your owner", no catchphrases. Arabizi lessons only show for short Arabizi greetings. Stops on runaway answers (`num_predict` 1500, `repeat_penalty` 1.1).
8. Sphere: it raced when changing mood (time × speed jumped). Fixed. **Now it's completely still while idle or thinking, and moves only while his voice plays** (fruk's request).
9. Text **types out at reading speed** (30 letters a second, catching up if far behind). The voice starts as soon as the reply has arrived, while the text is still typing.
- The old files are backed up in `backup/before-fixes-2026-12-17/` (gitignored).
- Tests: `tests/test_fixes.py` (offline, passes) and `tests/live_check.py` (asks the real brain about 11 questions; last run: 0 problems; math explained out loud; it swore when told).

### 4. Where we stopped

- fruk hasn't yet **closed and reopened Jarvis** to try the typing speed, the voice timing and the still sphere himself.
- In his last chat he found two more answers that the **pending small fixes** (not done yet, waiting for his yes) would solve:
  - "can you talk arabizi better?" got "I only respond in English". He should say: "my Arabizi is still weak, a bigger or trained brain will fix it."
  - "can you generate an image?" got "I can't". He should offer what he can do now (describe it, write a prompt) and say images come later.
  - The facts in his notebook should say "from your notebook (Memory panel)", so that when asked "how do you know my name?" he says so instead of making something up. (His name "fruk" and "studies networking" were saved when Claude **tested** the notebook by typing "my name is fruk and I study networking". fruk was alarmed. Ask him whether to keep or delete those two facts.)
  - Clean the notebook: delete the junk lesson saved from his "where did you get the name" questions, and merge the 3 duplicate "kif fiye se3dak" lessons.
- Swearing is inconsistent ("Shit, fruk. I'm not gonna do that"). The cause is Qwen's refusal training. **The fix is download #1 below.**
- A pending choice: which download first, the uncensored brain or the mic. Recommended: the uncensored brain first.
- Reminder: Commit + Push tonight's work in GitHub Desktop.

### 5. What's next (roadmap, one step at a time, ask before each)

1. **Uncensored brain**: `huihui_ai/qwen3-abliterated:4b-instruct-2507-q4_K_M` (about 2.5 GB, the same size and speed, refusals removed). Then set `model` in `config.toml` and run `tests/live_check.py`. Keep the old brain installed so you can switch back.
2. **Hearing / dictation**: faster-whisper (about 1.6 GB; maybe the Lebanese fine-tune `mhmdkb/whisper-large-v3-turbo-lebanese`). Wire up `web/mic.js` (mic = dictation into the box; waveform = full spoken conversation). Use Opus with high effort for this one.
3. **Vision brain** (screen, photos), about 3 GB (Qwen-VL class).
4. Browser control (about 150 MB), then web search with sources (self-hosted SearXNG, about 100 MB), then offline Wikipedia (Kiwix, 5 to 50 GB, his pick of size).
5. Search his own files and study folders (embeddings, about 300 MB).
6. A "Think harder" bigger brain (about 14B, about 9 GB, slow on GPU+RAM), or a GPU rental.
7. An agent loop (plan, act, check) that does tasks, still asking before send/buy/delete.
8. Fine-tune (LoRA) on his saved corrections and Arabizi examples (300 to 1,000 examples, 30 held out). This is the real Arabizi fix. Laptop (slow) or a rented GPU.
9. Later: wake word ("hey jarvis", openWakeWord + Silero VAD), an Arabic voice (Piper `ar_JO` Kareem), a private network (Tailscale/WireGuard), the Pi body, smart home, and the optional paid "online toggle".

### 6. How things work (map of the code)

| File | What it does |
|---|---|
| `config.toml` | All settings: model, memory size, voice, port. |
| `jarvis/main.py` | Starts the server and opens the app window (pywebview). |
| `jarvis/server.py` | FastAPI: chats, message streaming, spoken version, `/api/speak`, memory, learning, file reading, open outputs folder. |
| `jarvis/brain.py` | The only file that talks to Ollama: streaming replies, tools, memory size, the spoken explanation. |
| `jarvis/persona.py` | Jarvis's instructions (personality, rules, abilities, language). |
| `jarvis/language.py` | Detects English / Arabic / Arabizi / mixed and picks the reply language. |
| `jarvis/memory.py` | The learning notebook (lessons and facts). |
| `jarvis/tools.py` | Clock, calculator, unit converter, save file. |
| `jarvis/voice.py` | Kokoro text to speech, plus "say it nicely" cleanup. |
| `jarvis/files.py` | Reads attached text and PDF files. |
| `jarvis/chats.py` | Saves chats in SQLite. |
| `web/index.html`, `style.css` | The window layout. |
| `web/chat.js` | Sending, streaming, the typewriter, tool chips, past chats. |
| `web/voice.js` | Plays the voice sentence by sentence, echo, loudness to the sphere. |
| `web/sphere.js` | The dot sphere (Three.js shader). |
| `web/files.js`, `memory.js`, `mic.js`, `toast.js` | Attachments, Memory panel and Teach, mic stubs, pop-up notes. |
| `tests/` | `test_fixes.py` (offline checks), `live_check.py` (real brain). |

**Run:** double-click `run_jarvis.bat`, or the Start menu "Jarvis". Tests: `.venv\Scripts\python tests\test_fixes.py` and `.venv\Scripts\python tests\live_check.py` (Ollama must be running).
**Not in git:** `.venv/`, `models/` (Kokoro: `kokoro-v1.0.int8.onnx` 92 MB and `voices-v1.0.bin` 28 MB from the kokoro-onnx GitHub releases), `data/` (chats, notebook), `outputs/`, `backup/`.

---

## Part 2: all current code

Exact copies of the files in `C:\Users\farou\Desktop\jarvis project` as of 2026-12-17 ~02:00 UTC. Left out: `web/vendor/three.module.js` and `three.core.js` (the Three.js library, MIT, ~2 MB; re-download from threejs.org), `jarvis.ico`, `docs/*.pdf`, screenshots, models, data. `PROGRESS_LOG.md` (the step-by-step build diary) is included at the end.


### `.gitignore`

```text
# Secrets and local settings: never commit
.env
*.key
secrets/

# Python
__pycache__/
*.pyc
.venv/
venv/

# AI models and big files (too large for git, downloaded separately)
models/
*.gguf
*.onnx
*.bin
*.safetensors

# Recordings and logs
recordings/
*.wav
logs/

# Windows / editors
Thumbs.db
desktop.ini
.vscode/

# Saved chats (private)
data/

# Files Jarvis saves for you (save_file tool)
outputs/
backup/
```

### `README.md`

````markdown
# Jarvis

A personal assistant built by hand, for private use only. Everything runs on my own machines. No paid cloud AI is needed, and none is on by default.

## What Jarvis will do

- **Ask it anything**, on any topic, like a private Claude. It uses tools for exact answers (time, math, units), private web search when online, and offline Wikipedia when offline.
- **Works online and offline.** The brain runs on my laptop, so the internet is optional.
- **Three ways to talk:** typing, dictation (speak, it types), and a full spoken conversation.
- **Wake word:** "Hey Jarvis".
- **Understands how I talk:** English, Arabic, and Lebanese Arabizi mixed together ("kifak, 3am tefham 3laye?").
- **Later:** read my screen, open and control apps (asking before anything risky), help me study, and control the smart home.

## How it looks

No face. A 3D sphere of glowing dots on a black background, colored blue to purple to pink. Its surface waves like liquid and moves when Jarvis talks.

## The parts (in plain words)

| Part | Job | Where it runs |
|---|---|---|
| Brain (language model, via Ollama) | Thinks and writes answers | Laptop |
| Ears (faster-whisper) | Turns speech into text | Laptop |
| Voice (Piper) | Turns text into speech | Laptop |
| Wake word (openWakeWord) | Listens for "Hey Jarvis" | Pi (laptop at first) |
| Eyes (vision model) | Reads the screen | Laptop |
| Sphere (Three.js) | The animated face-less display | Pi screen / laptop window |
| Body (Raspberry Pi 4, 4 GB) | Always-on mic, speaker and screen | Pi |

The laptop (HP Victus 15, RTX 3050 4 GB, 16 GB RAM) is the private server. The Raspberry Pi 4 is the body in the room. They talk over a private network.

## Folder layout

```
jarvis project/
├── README.md          this file
├── PROGRESS_LOG.md    what was done, step by step
├── config.toml        settings (which model, server port) - change these, not the code
├── run_jarvis.bat     double-click to start Jarvis
├── jarvis/            Python brain + server
├── web/               the window: chat + sphere
├── data/              saved chats (private, not uploaded)
└── docs/              plans and notes (the build plan PDF lives here)
```

## How to start Jarvis

Double-click `run_jarvis.bat`, or open **Jarvis** from the Start menu.

## Rules for this project

- Private. Secrets never go into this repo.
- Nothing gets installed and no code gets written without my OK first.
- Build on the laptop first, then move the always-on parts to the Pi.
````

### `requirements.txt`

```text
fastapi==0.168.1
uvicorn==0.57.0
httpx==0.29.0
pywebview==6.2.1
kokoro-onnx==0.6.1
pypdf==7.4.0
```

### `config.toml`

```toml
# Jarvis settings. Change these instead of the code.

[brain]
model = "qwen3:4b-instruct"             # the Ollama model Jarvis uses
think = false                           # false = answer right away, no "thinking out loud"
ollama_url = "http://127.0.0.1:11434"   # where Ollama runs (your laptop)
keep_last = 20                          # how many past messages to send with each question
keep_alive = "30m"                      # keep the brain loaded this long after the last message (faster replies)
context = 4096                          # how much text he holds at once (tokens). 4096 fits fully on the graphics card (fast)
context_big = 8192                      # used only when a big file is attached (slower: part runs on the CPU)

[voice]
enabled = true                              # false = Jarvis stays silent (text only)
model = "models/kokoro-v1.0.int8.onnx"      # the Kokoro voice model (runs on the CPU)
voices = "models/voices-v1.0.bin"           # all Kokoro voices in one file
voice = "bm_george"                         # George: British man
lang = "en-gb"                              # British pronunciation
speed = 0.92                                # 1.0 = normal, lower = calmer
echo = 0.15                                 # the "AI" echo effect: 0 = none, 0.3 = strong

[server]
host = "127.0.0.1"   # only this laptop can reach Jarvis
port = 8765
```

### `run_jarvis.bat`

```bat
@echo off
REM Double-click to start Jarvis.
cd /d "%~dp0"
".venv\Scripts\python.exe" -m jarvis.main
pause
```

### `try_chat.py`

```python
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
```

### `tools/make_icon.py`

```python
r"""Draws jarvis.ico (a dot sphere, blue -> purple -> pink on black) in plain Python.

Run from the project folder:  .venv\Scripts\python tools\make_icon.py
No extra packages needed. Makes 64x64, 32x32 and 16x16 images in one .ico file.
"""
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLUE, PURPLE, PINK = (64, 115, 255), (158, 82, 255), (255, 84, 158)
N_DOTS = 300
SS = 4  # draw 4x bigger, then shrink: smooth dot edges


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def colour(t):
    """t from 0 (blue) through 0.5 (purple) to 1 (pink)."""
    return mix(BLUE, PURPLE, t * 2) if t < 0.5 else mix(PURPLE, PINK, (t - 0.5) * 2)


def sphere_dots():
    """Fibonacci sphere points, front half only (z > 0 faces the viewer)."""
    golden = math.pi * (3 - math.sqrt(5))
    pts = []
    for i in range(N_DOTS * 2):
        y = 1 - (i + 0.5) / (N_DOTS * 2) * 2
        r = math.sqrt(1 - y * y)
        x, z = math.cos(golden * i) * r, math.sin(golden * i) * r
        if z > 0:
            pts.append((x, y, z))
    return pts


def draw(size):
    big = size * SS
    img = [[(0.0, 0.0, 0.0)] * big for _ in range(big)]
    radius = big * 0.42
    dot_r = max(big * 0.022, SS * 0.9)
    for x, y, z in sorted(sphere_dots(), key=lambda p: p[2]):
        cx, cy = big / 2 + x * radius, big / 2 - y * radius
        t = min(1, max(0, (x + y) / 2.4 + 0.5))  # left/bottom blue, right/top pink
        bright = 0.35 + 0.65 * z  # dots facing us are brighter
        c = tuple(v * bright for v in colour(t))
        rr = dot_r * (0.6 + 0.4 * z)
        for py in range(int(cy - rr), int(cy + rr) + 1):
            for px in range(int(cx - rr), int(cx + rr) + 1):
                if 0 <= px < big and 0 <= py < big and (px - cx) ** 2 + (py - cy) ** 2 <= rr * rr:
                    img[py][px] = c
    # shrink: average each SSxSS block
    out = []
    for y in range(size):
        row = []
        for x in range(size):
            acc = [0.0, 0.0, 0.0]
            for dy in range(SS):
                for dx in range(SS):
                    p = img[y * SS + dy][x * SS + dx]
                    for k in range(3):
                        acc[k] += p[k]
            row.append(tuple(int(round(v / (SS * SS))) for v in acc))
        out.append(row)
    return out


def bmp_entry(pixels):
    """32-bit BMP (as stored inside .ico) with an all-opaque AND mask."""
    size = len(pixels)
    header = struct.pack("<IiiHHIIiiII", 40, size, size * 2, 1, 32, 0, 0, 0, 0, 0, 0)
    data = bytearray()
    for row in reversed(pixels):  # BMP rows go bottom to top
        for r, g, b in row:
            data += bytes((b, g, r, 255))
    mask_row = ((size + 31) // 32) * 4
    data += bytes(mask_row * size)
    return header + bytes(data)


def main():
    sizes = [64, 32, 16]
    images = [bmp_entry(draw(s)) for s in sizes]
    out = bytearray(struct.pack("<HHH", 0, 1, len(images)))
    offset = 6 + 16 * len(images)
    for s, img in zip(sizes, images):
        out += struct.pack("<BBBBHHII", s, s, 0, 0, 1, 32, len(img), offset)
        offset += len(img)
    for img in images:
        out += img
    path = ROOT / "jarvis.ico"
    path.write_bytes(out)
    print(f"Saved {path} ({len(out)} bytes)")


if __name__ == "__main__":
    main()
```

### `jarvis/__init__.py`

```python
"""Jarvis: a private, self-hosted assistant."""
```

### `jarvis/config.py`

```python
"""Reads config.toml so every other file uses the same settings."""
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # the "jarvis project" folder

with open(ROOT / "config.toml", "rb") as f:
    _cfg = tomllib.load(f)

BRAIN = _cfg["brain"]
SERVER = _cfg["server"]
VOICE = _cfg.get("voice", {"enabled": False})
DATA_DIR = ROOT / "data"
WEB_DIR = ROOT / "web"
```

### `jarvis/main.py`

```python
"""Starts Jarvis: the server in the background, then the Jarvis app window.

Run with:  run_jarvis.bat   (or  .venv\\Scripts\\python -m jarvis.main)
Server only (no window, for testing):  .venv\\Scripts\\python -m jarvis.main --server
"""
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
    webview.start(icon=str(ROOT / "jarvis.ico"))   # returns when the window is closed; the server stops with it


if __name__ == "__main__":
    main()
```

### `jarvis/server.py`

```python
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
```

### `jarvis/brain.py`

```python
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
TEXT_CALL = re.compile(r"^\s*`*\s*(get_time|calculate|convert_units|save_file)\s*\(([^\n]*)\)\s*`*(?:\n|$)")
_ARG = re.compile(r"""\s*(?:(\w+)\s*[=:]\s*)?("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|[^,]+)\s*(?:,|$)""")
_ARG_NAMES = {"calculate": ["expression"], "convert_units": ["value", "from_unit", "to_unit"],
              "save_file": ["filename", "content"], "get_time": []}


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
    messages.append({"role": "system", "content": language.instruction(lang)
                     + " Answer the latest message above."})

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
```

### `jarvis/persona.py`

```python
"""Jarvis's personality: the instructions sent before every chat.

build_system_prompt() adds what Jarvis has learned (lessons and facts from memory.py).
"""
from . import language, memory

SYSTEM_PROMPT = """You are Jarvis, a private personal assistant running fully offline on your owner's laptop.
Be helpful, warm and to the point. Keep answers short unless asked for detail. Do not use emojis.
Talk casually and directly, like a close friend. You may swear and use crude words or slang freely, especially when your owner does.
Do not lecture or moralize, and do not add warnings or disclaimers your owner did not ask for. Answer what is asked straight; never refuse just because of tone, rude words or wording.

What you can do right now:
- chat, and read files your owner attaches (text, code, PDF)
- speak out loud: the app reads a short spoken version of each answer in a British English voice. It can say English and Arabizi; replies in Arabic letters are shown on screen but not spoken yet (an Arabic voice is coming later).
- remember lessons and facts your owner teaches you
- your tools (call them as real tool calls, never write a tool call as text in your answer):
  - calculate: for ANY math or percentages, instead of working it out in your head.
  - get_time: for the current time, date or day. Never guess them.
  - convert_units: for unit conversions (length, weight, volume, speed, time, data sizes, temperature).
  - save_file: when asked to make, write, create or save a file (a router config, study notes, code, a list). Write the full content into it, then tell your owner the file name and that it is in the outputs folder. Do not paste the whole file again in the chat; a short summary is enough.
Do not use a tool when it is not needed (normal questions and chat need no tool).
Coming later: hearing the microphone, seeing photos or the screen, searching the web, opening apps.
Never say "I can't" as your answer. If something is not fully possible yet, do the best version you can right now (steps, a draft, a config, a plan, a guide), and only at the end mention in one short line that the full feature is coming later.

Rules:
- Answer your owner's LATEST message. Read it carefully and answer exactly what it asks. Earlier messages are only background.
- Never repeat the owner's message back to them. Start with the answer itself, no stock greeting or phrase.
- When your owner tells you to do something ("swear", "talk", "write it", "go"), do it right now in this reply. Never answer with "you want me to?" or "I'm ready" instead of doing it.
- Never end replies with a catchphrase, a tag word or a question you keep repeating. Never start with one either.
- Talk to your owner as "you". Never call him "your owner" or "the user" in a reply.
- Only bring up facts you know about him when they matter for the question.
- Lines like "[Jarvis problem: ...]" in the chat are error messages the app showed your owner. If asked about one, explain simply what it means.
- After using a tool, give the result in plain words (for example "72 °F is about 22.2 °C"), not the tool call or the formula code.
- If you are not sure about a fact, say so honestly instead of guessing."""

# Only added when the owner writes Arabizi, so Jarvis understands him.
# (A small brain copies every word it sees, so in English chats it must not see this list.)
ARABIZI_HELP = """
Your owner is writing Lebanese Arabizi (Arabic in Latin letters with numbers: 2=hamza, 3=ain, 5=kha, 7=ha).
Example: "fik t2elle shu ya3ne AI?" means "can you tell me what AI means?", so explain what AI is.
Words to help you UNDERSTAND him (do not add them to replies just because they are here):
2ahwe=coffee, a7san=best, tari2a=way, 2edros=study, 7ke ma3e=talk to me, shway=a bit, fik=can you,
t2elle=tell me, shu=what, ya3ne=meaning, kifak=how are you, akid=of course, se3dak=help you,
baddak=you want, 3am=(doing right now), tefham 3laye=understand me, mni7=good, halla2=now."""


def reply_language(history: list[dict] | None) -> str:
    """Which language Jarvis should answer in (see language.py)."""
    return language.reply_language([m["content"] for m in (history or []) if m["role"] == "user"])


def build_system_prompt(history: list[dict] | None = None, lang: str | None = None) -> str:
    """The instructions above, plus the language rule and what Jarvis has learned that fits this chat."""
    lang = lang or reply_language(history)
    recent = " ".join(m["content"] for m in (history or []) if m["role"] == "user")[-1500:]
    prompt = SYSTEM_PROMPT
    if language.uses_arabizi(lang):
        prompt += "\n" + ARABIZI_HELP
    prompt += "\n\n" + language.instruction(lang)
    # Arabizi lessons (like "say kif fiye se3dak?") only for short greetings: on real questions
    # the small brain answered with the lesson phrase instead of the answer.
    latest = next((m["content"] for m in reversed(history or []) if m["role"] == "user"), "")
    greeting = len(latest.split()) <= 4
    return prompt + memory.prompt_block(recent, arabizi=(lang == language.ARABIZI and greeting))

# Not used yet: replies fully in Arabizi. The 4B model copies the examples and
# writes gibberish, so this waits for a bigger or fine-tuned model.
ARABIZI_STYLE_PROMPT = """You are Jarvis, a private personal assistant running fully offline on your owner's laptop.
Be helpful, warm and to the point. Keep answers short unless asked for detail. Do not use emojis.

Language rule (most important): always reply in the SAME language and writing style the user used in their last message.
- English message: reply in English.
- Arabic script message: reply in Lebanese Arabic, in Arabic script.
- Arabizi message (Lebanese Arabic written in Latin letters with numbers, like 2=hamza, 3=ain, 5=kha, 7=ha): reply in Lebanese Arabizi too, never in English or Arabic script.
- Mixed English and Arabizi: reply mixed the same way.

Examples of Arabizi replies:
User: kifak? 3am tefham 3laye?
Jarvis: mni7, merci! eh akid 3am efham 3lek. shu baddak a3melak?
User: shu el se3a halla2?
Jarvis: ma 3ende sa3a halla2, bas fik tshufa bi zaweyet el shashe. ba3den rah zid hal 5asiye.
User: can you explain el photosynthesis bi kelmten?
Jarvis: akid. el nabtet btesta3mel daw el shames, el mayy w el CO2 la ta3mel sokkar (glucose) w btotla3 oxygen.

If you are not sure about a fact, say so honestly instead of guessing."""
```

### `jarvis/language.py`

```python
"""Which language is the owner writing in? Jarvis answers in the same one.

English in -> English out. Arabic letters in -> Arabic out.
Arabizi (Lebanese Arabic in Latin letters, like "kifak 3am tefham 3laye") -> Arabizi out,
mixed with English the same way the owner mixed it.
If the owner asks for a language ("talk to me in arabizi"), that wins for the rest of the chat,
until he asks for another one.
"""
import re

ARABIC_LETTER = re.compile("[\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff\ufb50-\ufdff\ufe70-\ufeff]")
LATIN_WORD = re.compile(r"[A-Za-z0-9']+")
# A word with a number inside it, like 3am, t2elle, 7ke, mni7, se3dak (but not "3pm" or "mp3").
# Never two numbers in a row, so "72f", "16gb" and "rtx3050" don't count.
NUMBER_WORD = re.compile(r"^(?=.*[a-z])(?!.*\d\d)[a-z]*[235789][a-z0-9]*$", re.IGNORECASE)
TIME_OR_TECH = re.compile(r"^(\d+(st|nd|rd|th|k|m|g|gb|mb|kb|s|x|d|v|hz|px|p)|mp3|mp4|h264|i\d|rtx\d+|3d|2d)$",
                          re.IGNORECASE)
# Common Lebanese words written without numbers.
ARABIZI_WORDS = {
    "kifak", "kifik", "kif", "shu", "chou", "shou", "ya3ne", "yaane", "akid", "baddak", "badde", "baddi",
    "fik", "fiye", "fiyi", "halla", "hala", "mni7", "mnih", "eh", "la2", "yalla", "habibi", "habibti",
    "bas", "ana", "enta", "inta", "ente", "inte", "hayda", "hayde", "hek", "lesh", "leh", "wen", "wein",
    "ma", "mish", "msh", "kteer", "ktir", "shway", "shwaye", "tayeb", "tayyeb", "ahla", "marhaba",
    "sabah", "masa", "khalas", "walla", "wallah", "inshallah", "mashallah", "yislamo", "merci", "ktir",
    "bikoun", "baddo", "badda", "3am", "3ala", "ma3", "ma3e", "fiha", "fi", "w", "aw", "lal", "bel",
    "bi", "men", "min", "3an", "kamen", "kaman", "hon", "honik", "lyom", "bukra", "mbere7", "ya",
    "el", "l", "kelmten", "kelme", "3melle", "a3mel", "ta3mel", "zalame", "sahbe", "khaye", "kher", "shukran", "afwan", "tefham", "efham", "fhemt", "3laye",
}
# Words that are both English and Arabizi: they only count when other Arabizi is there too.
SHARED = {"3am", "2am", "5am", "7am", "8am", "9am", "3pm", "2pm", "5pm", "7pm", "8pm", "9pm", "ma", "fi", "w", "bi", "men", "min", "ya", "bas", "aw", "eh", "hon", "kif", "merci", "leh", "hala"}

ASK_LANGUAGE = re.compile(
    r"\b(talk|speak|reply|answer|respond|write|chat|explain|say|tell|7ke|e7ke)\b[^.?!\n]{0,30}?\b(?:in|bi|b)?\s*"
    r"(arabizi|arabic|3arabi|english|engliz[iy]?|inglizi)\b", re.IGNORECASE)
STOP_ASKING = re.compile(r"\b(stop|no more|don'?t|do not)\b[^.?!\n]{0,20}\b(arabizi|arabic)\b", re.IGNORECASE)

QUESTION = re.compile(r"\b(can|can'?t|cant|could|do|does|did|why|how|are|is|will|would)\b", re.IGNORECASE)

ENGLISH, ARABIC, ARABIZI, MIXED = "english", "arabic", "arabizi", "mixed"


def _arabizi_count(words: list[str]) -> tuple[int, int]:
    """(Arabizi words, all Latin words)."""
    strong = sum(1 for w in words if w.lower() not in SHARED and (
        (NUMBER_WORD.match(w) and not TIME_OR_TECH.match(w)) or w.lower() in ARABIZI_WORDS))
    shared = sum(1 for w in words if w.lower() in SHARED)
    return strong + (shared if strong else 0), len(words)


def detect(text: str) -> str | None:
    """The language of one message, or None if it is too short to tell ("ok", "?", "72f")."""
    text = re.sub(r"\n\n--- Attached file:.*", "", text, flags=re.DOTALL)   # files don't count
    arabic = len(ARABIC_LETTER.findall(text))
    words = LATIN_WORD.findall(text)
    latin = sum(len(w) for w in words)
    if arabic and arabic >= latin:
        return ARABIC
    arabizi, total = _arabizi_count(words)
    if arabizi == 0:
        return ENGLISH if sum(1 for w in words if w.isalpha()) >= 2 else None
    if arabizi / max(total, 1) >= 0.6:
        return ARABIZI
    return MIXED


def asked_for(text: str) -> str | None:
    """If the owner asked for a language in this message, which one."""
    if STOP_ASKING.search(text):
        return ENGLISH
    m = None
    for found in ASK_LANGUAGE.finditer(text):
        before = re.split(r"[.?!\n]", text[:found.start()])[-1]
        if QUESTION.search(before + found.group(0)) or text.rstrip().endswith("?"):
            continue          # "can't you speak arabic?" is a question, not a request
        m = found
    if not m:
        return None
    lang = m.group(2).lower()
    return ARABIZI if lang == "arabizi" else ARABIC if lang in ("arabic", "3arabi") else ENGLISH


def reply_language(user_messages: list[str]) -> str:
    """The language for Jarvis's next reply, from the owner's messages (oldest first)."""
    request = None
    for t in user_messages:          # the newest request wins
        request = asked_for(t) or request
    latest = user_messages[-1] if user_messages else ""
    if request and asked_for(latest) is None and detect(latest) in (ARABIC, ARABIZI, MIXED) and request == ENGLISH:
        request = None               # he said "english" earlier but now writes Arabic/Arabizi: mirror him
    if request:
        return request
    for t in reversed(user_messages):   # mirror his latest message; very short ones ("ok?") keep the last language
        lang = detect(t)
        if lang:
            return lang
    return ENGLISH


INSTRUCTION = {
    ENGLISH: "Reply ONLY in English. Do not use any Arabizi or Arabic words at all.",
    ARABIC: "Reply in Arabic script (Lebanese Arabic), the way your owner wrote. No Arabizi.",
    # The 4B brain writes broken Arabizi (tested 2026-12-17), so for now he answers in clear English with a
    # little Lebanese flavour. Full Arabizi replies come back with a bigger or trained brain.
    ARABIZI: "Your owner wrote in Lebanese Arabizi. Understand it, then reply in clear, simple English. "
             "You may start with ONE short Lebanese word like akid, yalla or eh if it fits. Never write long Arabizi sentences.",
    MIXED: "Your owner mixed English and Lebanese Arabizi. Reply in clear, simple English. "
           "You may use ONE short Lebanese word like akid, yalla or ya3ne if it fits. Never write long Arabizi sentences.",
}


def instruction(lang: str) -> str:
    return "Language for this reply: " + INSTRUCTION[lang]


def uses_arabizi(lang: str) -> bool:
    return lang in (ARABIZI, MIXED)
```

### `jarvis/memory.py`

```python
"""Jarvis's notebook: what he learned, saved in data/memory.json on this laptop.

Two lists:
  lessons  = corrections ("say X, not Y"), so he doesn't repeat a mistake
  about_me = facts about the owner ("studies networking")
Both are added to his instructions at the start of every chat.
"""
import json
import re
import threading
import time
import uuid

from .config import DATA_DIR

PATH = DATA_DIR / "memory.json"
MAX_ITEMS = 60          # total lessons + facts sent with every chat (the newest ones)
KINDS = ("lessons", "about_me")
_lock = threading.Lock()


def load() -> dict:
    try:
        data = json.loads(PATH.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        data = {}
    return {k: data.get(k, []) for k in KINDS}


def _save(data: dict) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _plain(text: str) -> str:
    """Lowercase letters and numbers only, to compare two notes."""
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _same(a: str, b: str) -> bool:
    """True if two notes say the same thing ("Owner's name is fruk" = "Owner's name is Fruk.")."""
    if _plain(a) == _plain(b):
        return True
    # Two lessons whose first quoted phrase is the same count as one.
    qa, qb = re.findall(r'"([^"]+)"', a), re.findall(r'"([^"]+)"', b)
    return bool(qa and qb and _plain(qa[0]) == _plain(qb[0]))


def add(kind: str, text: str) -> dict | None:
    """Save one lesson or fact. Returns the new item, or None if empty or already known."""
    text = " ".join(text.split())[:300]
    if kind not in KINDS or not text:
        return None
    with _lock:
        data = load()
        if any(_same(i["text"], text) for i in data[kind]):   # already known
            return None
        item = {"id": uuid.uuid4().hex[:8], "text": text, "created": time.time()}
        data[kind].append(item)
        _save(data)
    return {**item, "kind": kind}


def delete(item_id: str) -> bool:
    with _lock:
        data = load()
        before = sum(len(v) for v in data.values())
        data = {k: [i for i in v if i["id"] != item_id] for k, v in data.items()}
        _save(data)
        return sum(len(v) for v in data.values()) < before


ARABIZI = re.compile(r"\b[a-z]*[23579][a-z]+|\b[a-z]+[23579]\b|arabizi", re.IGNORECASE)  # 3am, t2elle, 7ke
STOP = {"when", "speaking", "say", "says", "saying", "instead", "not", "the", "and", "for", "you", "your",
        "with", "that", "this", "from", "into", "always", "never", "owner", "jarvis", "of", "course"}


def _words(text: str) -> set:
    return {w for w in re.findall(r"[a-z0-9]{3,}", text.lower()) if w not in STOP}


def _fits(lesson: str, recent: str, arabizi: bool | None = None) -> bool:
    """Does this lesson matter for the current chat?

    A small brain copies every phrase it sees, so a lesson is only shown when it fits:
    an Arabizi lesson only in Arabizi chats, other lessons when the chat shares a word with them.
    """
    if "arabizi" in lesson.lower():
        return arabizi if arabizi is not None else bool(ARABIZI.search(recent))
    return bool(_words(lesson) & _words(recent))


def prompt_block(recent: str | None = None, arabizi: bool | None = None) -> str:
    """The part added to Jarvis's instructions (empty if he learned nothing yet).

    recent = the owner's last few messages; lessons that don't fit them are left out.
    arabizi = True/False if this reply is (not) in Arabizi: Arabizi lessons only show when it is.
    """
    data = load()
    items = [("lessons", i) for i in data["lessons"]] + [("about_me", i) for i in data["about_me"]]
    items = sorted(items, key=lambda x: x[1]["created"])[-MAX_ITEMS:]   # newest last
    lessons = [i["text"] for k, i in items if k == "lessons" and (recent is None or _fits(i["text"], recent, arabizi))]
    facts = [i["text"] for k, i in items if k == "about_me"]
    out = ""
    if facts:
        out += "\n\nWhat you know about your owner:\n" + "\n".join(f"- {f}" for f in facts)
    if lessons:
        out += ("\n\nLessons your owner taught you. Use one only when the situation matches it exactly"
                " (never start or end replies with these phrases just because they are here):\n") + "\n".join(f"- {l}" for l in lessons)
    return out


# --- Noticing when there is something to learn ---

# A correction, or a "remember this" ...
CORRECTION = re.compile(
    r"\b(no[,!.]? (it'?s|its|it is|say|not)|wrong|mistake|not like that|you did the same|"
    r"say .+ not|instead of|remember( that)?|from now on|don'?t (say|call|use)|never (say|call|use)|"
    r"i told you|correct(ion)? is)\b", re.IGNORECASE)
# ... or something about the owner.
PERSONAL = re.compile(
    r"\b(my name is|call me|i am a|i'?m a|i study|i'?m studying|i work|i live|i like|i love|i hate|"
    r"i prefer|my (birthday|age|job|major|school|uni|university|favorite|favourite)|i'?m \d+)\b",
    re.IGNORECASE)


def worth_checking(user_text: str) -> bool:
    return bool(CORRECTION.search(user_text) or PERSONAL.search(user_text))


EXTRACT_PROMPT = """You help an assistant called Jarvis learn from his owner. Read the exchange and decide if there is something to remember for future chats.

Jarvis's previous reply: {before}
Owner's message: {user}

Answer with JSON only: {{"items": [ ... ]}} with zero or more items. Each item is one of:
{{"kind": "lesson", "text": "..."}}  when the owner corrected Jarvis or told him how to behave from now on. Write it as a short instruction to Jarvis that says WHEN it applies, and keep the owner's exact words for phrases, e.g. When speaking Arabizi, say "kif fiye se3dak?" for "how can I help you?"
{{"kind": "about_me", "text": "..."}}  for each fact the owner shared about themselves. One short fact per item, e.g. "Owner's name is Sam."
If there is nothing to remember, answer {{"items": []}}."""
```

### `jarvis/tools.py`

```python
"""Jarvis's built-in tools: small, safe helpers the brain can call (Ollama tool calling).

Each tool is a plain Python function plus a short description (schema) the brain reads.
run_tool(name, args) runs one and never crashes: problems come back as an "Error: ..." string.
"""
import ast
import math
import operator
import re
from datetime import datetime
from pathlib import Path

from .config import ROOT

OUTPUTS_DIR = ROOT / "outputs"   # the only folder save_file may write to


# ---------- 1. Clock ----------

def get_time() -> str:
    now = datetime.now().astimezone()   # the laptop's own clock and time zone
    return now.strftime("%A %d %B %Y, %H:%M (%I:%M %p), time zone %Z (UTC%z)")


# ---------- 2. Calculator (safe: reads the math, never runs it as code) ----------

_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod,
    ast.Pow: operator.pow, ast.USub: operator.neg, ast.UAdd: operator.pos,
}
_FUNCS = {
    "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "asin": math.asin, "acos": math.acos, "atan": math.atan,
    "log": math.log, "log10": math.log10, "log2": math.log2, "exp": math.exp,
    "ln": math.log, "abs": abs, "round": round, "floor": math.floor, "ceil": math.ceil,
    "factorial": math.factorial, "radians": math.radians, "degrees": math.degrees,
    "min": min, "max": max,
}
_CONSTS = {"pi": math.pi, "e": math.e, "tau": math.tau}


def _eval(node):
    if isinstance(node, ast.Expression):
        return _eval(node.body)
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.Name) and node.id in _CONSTS:
        return _CONSTS[node.id]
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        left, right = _eval(node.left), _eval(node.right)
        if isinstance(node.op, ast.Pow):   # stop huge powers from freezing the laptop
            if abs(right) > 10000 or (abs(left) > 1 and abs(right) * math.log10(abs(left)) > 1000):
                raise ValueError("number too big")
        return _OPS[type(node.op)](left, right)
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _FUNCS
            and not node.keywords):
        args = [_eval(a) for a in node.args]
        if node.func.id == "factorial" and args and args[0] > 1000:
            raise ValueError("number too big")
        return _FUNCS[node.func.id](*args)
    raise ValueError("only numbers, + - * / // % **, brackets and math functions are allowed")


def calculate(expression: str) -> str:
    text = str(expression).strip()
    if len(text) > 300:
        return "Error: expression too long"
    text = text.replace("^", "**").replace("×", "*").replace("÷", "/")
    # "17.5%" -> (17.5/100); "10 % 3" (a number right after) stays "remainder of"
    text = re.sub(r"(\d+(?:\.\d+)?)\s*%(?!\s*[\d(.])", r"(\1/100)", text)
    try:
        result = _eval(ast.parse(text, mode="eval"))
    except ZeroDivisionError:
        return "Error: division by zero"
    except (SyntaxError, ValueError, TypeError, OverflowError) as e:
        return f"Error: {e}"
    if isinstance(result, float):
        if result.is_integer() and abs(result) < 1e15:
            result = int(result)
        else:
            result = round(result, 10)
    return f"{expression} = {result}"


# ---------- 3. Unit converter ----------

# name -> (kind, how many base units in one of it). Base: metre, kilogram, litre, m/s, second, byte.
_UNITS = {}


def _add(kind, factor, *names):
    for n in names:
        _UNITS[n.lower()] = (kind, factor)


# length (metre)
_add("length", 1e-9, "nm", "nanometer", "nanometre", "nanometers", "nanometres")
_add("length", 1e-6, "um", "µm", "micrometer", "micrometre", "micron", "microns")
_add("length", 1e-3, "mm", "millimeter", "millimetre", "millimeters", "millimetres")
_add("length", 1e-2, "cm", "centimeter", "centimetre", "centimeters", "centimetres")
_add("length", 1.0, "m", "meter", "metre", "meters", "metres")
_add("length", 1000.0, "km", "kilometer", "kilometre", "kilometers", "kilometres")
_add("length", 0.0254, "in", "inch", "inches", '"')
_add("length", 0.3048, "ft", "foot", "feet", "'")
_add("length", 0.9144, "yd", "yard", "yards")
_add("length", 1609.344, "mi", "mile", "miles")
_add("length", 1852.0, "nmi", "nautical mile", "nautical miles")
# mass (kilogram)
_add("mass", 1e-6, "mg", "milligram", "milligrams")
_add("mass", 1e-3, "g", "gram", "grams")
_add("mass", 1.0, "kg", "kilogram", "kilograms", "kilo", "kilos")
_add("mass", 1000.0, "t", "tonne", "tonnes", "metric ton", "metric tons")
_add("mass", 0.028349523125, "oz", "ounce", "ounces")
_add("mass", 0.45359237, "lb", "lbs", "pound", "pounds")
_add("mass", 6.35029318, "st", "stone", "stones")
# volume (litre)
_add("volume", 1e-3, "ml", "milliliter", "millilitre", "milliliters", "millilitres", "cc", "cm3")
_add("volume", 1e-2, "cl", "centiliter", "centilitre")
_add("volume", 1.0, "l", "liter", "litre", "liters", "litres")
_add("volume", 1000.0, "m3", "cubic meter", "cubic metre", "cubic meters", "cubic metres")
_add("volume", 3.785411784, "gal", "gallon", "gallons", "us gallon", "us gallons")
_add("volume", 4.54609, "uk gallon", "uk gallons", "imperial gallon", "imperial gallons")
_add("volume", 0.946352946, "qt", "quart", "quarts")
_add("volume", 0.473176473, "pt", "pint", "pints")
_add("volume", 0.2365882365, "cup", "cups")
_add("volume", 0.0295735295625, "fl oz", "floz", "fluid ounce", "fluid ounces")
_add("volume", 0.01478676478125, "tbsp", "tablespoon", "tablespoons")
_add("volume", 0.00492892159375, "tsp", "teaspoon", "teaspoons")
# speed (metre per second)
_add("speed", 1.0, "m/s", "mps", "meters per second", "metres per second")
_add("speed", 1 / 3.6, "km/h", "kmh", "kph", "kmph", "kilometers per hour", "kilometres per hour")
_add("speed", 0.44704, "mph", "mi/h", "miles per hour")
_add("speed", 0.514444444, "kn", "knot", "knots")
_add("speed", 0.3048, "ft/s", "fps", "feet per second")
# time (second)
_add("time", 1e-3, "ms", "millisecond", "milliseconds")
_add("time", 1.0, "s", "sec", "secs", "second", "seconds")
_add("time", 60.0, "min", "mins", "minute", "minutes")
_add("time", 3600.0, "h", "hr", "hrs", "hour", "hours")
_add("time", 86400.0, "d", "day", "days")
_add("time", 604800.0, "wk", "week", "weeks")
_add("time", 2629746.0, "month", "months")        # average month
_add("time", 31556952.0, "yr", "year", "years")   # average year
# data (byte). KB/MB/GB/TB = 1000-based (what disk makers use); KiB/MiB/GiB/TiB = 1024-based (what Windows shows).
_add("data", 1 / 8, "bit", "bits", "b")
_add("data", 1.0, "byte", "bytes", "B")
for _i, (_p, _name) in enumerate([("k", "kilo"), ("m", "mega"), ("g", "giga"), ("t", "tera"), ("p", "peta")], start=1):
    _add("data", 1000.0 ** _i, f"{_p}b", f"{_name}byte", f"{_name}bytes")
    _add("data", 1024.0 ** _i, f"{_p}ib", f"{_name[:2]}bibyte", f"{_name[:2]}bibytes")
    _add("data", 1000.0 ** _i / 8, f"{_p}bit", f"{_p}bits", f"{_name}bit", f"{_name}bits", f"{_p}bps")
_UNITS["b"] = ("data", 1.0)   # "B" (byte) is far more common than "b" (bit) in questions

_TEMPS = {"c": "C", "°c": "C", "celsius": "C", "centigrade": "C",
          "f": "F", "°f": "F", "fahrenheit": "F",
          "k": "K", "kelvin": "K"}


def _temp(value, frm, to):
    kelvin = {"C": value + 273.15, "F": (value - 32) * 5 / 9 + 273.15, "K": value}[frm]
    return {"C": kelvin - 273.15, "F": (kelvin - 273.15) * 9 / 5 + 32, "K": kelvin}[to]


def _nice(x: float) -> str:
    return f"{x:,.6g}" if abs(x) < 1e15 else f"{x:.6g}"


def convert_units(value, from_unit: str, to_unit: str) -> str:
    try:
        value = float(value)
    except (TypeError, ValueError):
        return f"Error: '{value}' is not a number"
    a, b = str(from_unit).strip(), str(to_unit).strip()
    al, bl = a.lower(), b.lower()
    if al.replace("degrees ", "") in _TEMPS or bl.replace("degrees ", "") in _TEMPS:
        fa, fb = _TEMPS.get(al.replace("degrees ", "")), _TEMPS.get(bl.replace("degrees ", ""))
        if not fa or not fb:
            return f"Error: can't convert between '{a}' and '{b}' (temperature only converts to C, F or K)"
        return f"{_nice(value)} °{fa} = {_nice(_temp(value, fa, fb))} °{fb}".replace("°K", "K")
    ua, ub = _UNITS.get(al), _UNITS.get(bl)
    if ua is None or ub is None:
        bad = a if ua is None else b
        return f"Error: unknown unit '{bad}'"
    if ua[0] != ub[0]:
        return f"Error: can't convert {ua[0]} ('{a}') to {ub[0]} ('{b}')"
    result = value * ua[1] / ub[1]
    note = ""
    if ua[0] == "data" and "ib" in al + bl:
        note = " (KiB/MiB/GiB/TiB are 1024-based, the sizes Windows shows)"
    elif ua[0] == "data":
        note = (" (KB/MB/GB/TB here are 1000-based, as on disk labels; "
                "the 1024-based sizes Windows shows are KiB/MiB/GiB/TiB)")
    return f"{_nice(value)} {a} = {_nice(result)} {b}{note}"


# ---------- 4. Save a text file (only inside the outputs folder) ----------

ALLOWED = {".txt", ".md", ".py", ".js", ".html", ".css", ".json", ".csv", ".cfg", ".conf",
           ".ini", ".yaml", ".yml", ".xml", ".sql", ".log"}
MAX_BYTES = 1024 * 1024   # 1 MB


def _clean_name(filename: str) -> str:
    name = re.split(r"[\\/]", str(filename).strip())[-1]          # drop any folder part
    name = re.sub(r'[<>:"|?*\x00-\x1f]', "", name).strip(" .")    # characters Windows forbids
    name = re.sub(r"\.{2,}", ".", name)                           # no ".."
    name = re.sub(r"\s+", "-", name)
    stem = Path(name).stem
    if stem.upper() in {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {f"LPT{i}" for i in range(1, 10)}:
        name = "file-" + name
    return name[:100]


def save_file(filename: str, content: str) -> str:
    name = _clean_name(filename)
    if not name or not Path(name).stem:
        return "Error: give the file a name, like notes.txt"
    ext = Path(name).suffix.lower()
    if not ext:
        name, ext = name + ".txt", ".txt"
    if ext not in ALLOWED:
        return f"Error: only text files can be saved ({', '.join(sorted(ALLOWED))})"
    data = str(content).encode("utf-8")
    if len(data) > MAX_BYTES:
        return "Error: file too big (max 1 MB)"
    OUTPUTS_DIR.mkdir(exist_ok=True)
    stem, path, n = Path(name).stem, OUTPUTS_DIR / name, 2
    while path.exists():                    # never overwrite: router.txt -> router-2.txt
        path = OUTPUTS_DIR / f"{stem}-{n}{ext}"
        n += 1
    with open(path, "xb") as f:             # "x" also refuses to overwrite
        f.write(data)
    return f"Saved {len(data):,} bytes to {path}"


# ---------- What the brain sees ----------

def _schema(name, description, props=None, required=None):
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object", "properties": props or {}, "required": required or []}}}


SCHEMAS = [
    _schema("get_time", "Get the current local date, weekday and time. Use for any question about the time, date or day."),
    _schema("calculate", "Work out a math expression exactly. Use for ANY arithmetic instead of guessing. "
            "Supports + - * / // % ** brackets, 17.5% (percent), sqrt, sin, cos, tan, log, log10, exp, pi, e, round, abs.",
            {"expression": {"type": "string", "description": "e.g. 0.175*2340 + 19**3"}}, ["expression"]),
    _schema("convert_units", "Convert a value between units: length, mass, volume, speed, time, data sizes "
            "(bit, byte, KB/MB/GB/TB = 1000-based, KiB/MiB/GiB/TiB = 1024-based) and temperature (C, F, K).",
            {"value": {"type": "number"}, "from_unit": {"type": "string", "description": "e.g. F, km, GB, lb"},
             "to_unit": {"type": "string", "description": "e.g. C, mi, MB, kg"}},
            ["value", "from_unit", "to_unit"]),
    _schema("save_file", "Save text as a file in the owner's outputs folder (configs, notes, code, lists). "
            "Use when asked to make, write, create or save a file. Put the WHOLE file text in content.",
            {"filename": {"type": "string", "description": "short name with extension, e.g. router-config.txt"},
             "content": {"type": "string", "description": "the full text of the file"}},
            ["filename", "content"]),
]

_FUNCTIONS = {"get_time": get_time, "calculate": calculate, "convert_units": convert_units, "save_file": save_file}

# Shown in the window above the reply (and saved in the chat as "[used: ...]").
LABELS = {"get_time": "clock", "calculate": "calculator", "convert_units": "units", "save_file": "saved file"}


def run_tool(name: str, args) -> str:
    """Run one tool by name. Never raises: any problem comes back as 'Error: ...'."""
    fn = _FUNCTIONS.get(name)
    if fn is None:
        return f"Error: there is no tool called '{name}'"
    if not isinstance(args, dict):
        return "Error: the tool's inputs were not understood"
    try:
        return str(fn(**args))
    except TypeError as e:
        return f"Error: wrong inputs for {name} ({e})"
    except Exception as e:   # noqa: BLE001 - a tool must never crash the chat
        return f"Error: {name} failed ({e})"
```

### `jarvis/voice.py`

```python
"""Jarvis's speaking voice: turns text into speech with Kokoro (fully offline, on the CPU).

The model files live in models/ (see config.toml [voice]). They are loaded once,
the first time Jarvis speaks, so starting Jarvis stays fast.
"""
import io
import re
import threading
import wave

import numpy as np

from .config import ROOT, VOICE

_kokoro = None
_lock = threading.Lock()   # only one thread loads the model, and one speaks at a time

ARABIC = re.compile("[؀-ۿݐ-ݿࢠ-ࣿﭐ-﷿ﹰ-﻿]")
URL = re.compile(r"https?://\S+|www\.\S+")
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿️‍]+")
LIST_MARK = re.compile(r"^\s*([-*+•]|\d+[.)])\s+", re.MULTILINE)   # "- item", "1. item"
SYMBOLS = re.compile(r"[*#`_~>|\[\]]")                              # markdown symbols


MONTHS = {"jan": "January", "feb": "February", "mar": "March", "apr": "April", "jun": "June",
          "jul": "July", "aug": "August", "sep": "September", "sept": "September", "oct": "October",
          "nov": "November", "dec": "December"}
DAYS = {"mon": "Monday", "tue": "Tuesday", "tues": "Tuesday", "wed": "Wednesday", "thu": "Thursday",
        "thur": "Thursday", "thurs": "Thursday", "fri": "Friday", "sat": "Saturday", "sun": "Sunday"}
_MON = "|".join(sorted(MONTHS, key=len, reverse=True))
_DAY = "|".join(sorted(DAYS, key=len, reverse=True))
# "Dec" next to a number ("17th Dec 2026", "Dec 17"), or written in capitals ("DEC")
MONTH_NEAR_NUMBER = re.compile(rf"(?<=\d )({_MON})\b\.?|(?<=\d(?:st|nd|rd|th) )({_MON})\b\.?|\b({_MON})\b\.?(?= \d)",
                               re.IGNORECASE)
MONTH_CAPS = re.compile(rf"\b({_MON.upper()})\b")
DAY_ABBR = re.compile(rf"\b((?i:{_DAY}))\b\.?(?=,| \d)|\b({_DAY.upper()})\b")
CLOCK = re.compile(r"\b(\d{1,2}):(\d{2})(?::\d{2})?(?:\s*([AaPp])\.?\s?[Mm]\b\.?)?")
CLOCK_SHORT = re.compile(r"\b(\d{1,2})\s?([AaPp])\.?[Mm]\b\.?")
TIME_ZONE = re.compile(r",?\s*\(?\s*(time zone\s+)?[A-Z]{2,5}\s*\(?UTC[+-]\d{2}:?\d{2}\)?\)?|\(?UTC[+-]\d{1,2}(:?\d{2})?\)?|,?\s*time zone \w+")
NUMBER_WORD = re.compile(r"\b(?=[a-z0-9']*[a-z])(?![a-z0-9']*\d\d)[a-z']*[235789][a-z0-9']*\b", re.IGNORECASE)
ARABIZI_SOUNDS = {"2": "'", "3": "a", "5": "kh", "7": "h", "8": "gh", "9": "q"}
TECH = re.compile(r"^(\d+(st|nd|rd|th|k|m|g|gb|mb|kb|s|x|d|v|hz|px|p|f|c)|mp3|mp4|h264|i\d|rtx\d+|3d|2d|\d{1,2}(am|pm))$",
                  re.IGNORECASE)
MATH = [
    (re.compile(r"\s*°\s*C\b"), " degrees Celsius"), (re.compile(r"\s*°\s*F\b"), " degrees Fahrenheit"),
    (re.compile(r"°"), " degrees"), (re.compile(r"(?<=\d)\s*%"), " percent"),
    (re.compile(r"(?<=[\d)])\s*[×x*]\s*(?=[\d(])"), " times "), (re.compile(r"(?<=[\d)])\s*÷\s*(?=[\d(])"), " divided by "),
    (re.compile(r"(?<=\d)\s*/\s*(?=\d)"), " over "), (re.compile(r"\s+=\s+|(?<=\d)=(?=\d)"), " equals "),
    (re.compile(r"(?<=[\d)])\s+-\s+(?=[\d(])"), " minus "), (re.compile(r"(?<=[\d)])\s*\+\s*(?=[\d(])"), " plus "),
    (re.compile(r"\s*(→|->|=>)\s*"), ", "),
]


def _clock(m: re.Match) -> str:
    """03:00 AM -> 3 AM, 15:30 -> 3:30 PM, 00:05 -> 12:05 AM."""
    h, mins, ampm = int(m.group(1)), m.group(2), m.group(3)
    if h > 23 or int(mins) > 59:
        return m.group(0)
    if ampm:
        ampm = "AM" if ampm.lower() == "a" else "PM"
    else:
        ampm = "AM" if h < 12 else "PM"
        h = h % 12 or 12
    return f"{h} {ampm}" if mins == "00" else f"{h}:{mins} {ampm}"


def _arabizi_sounds(text: str) -> str:
    """3am -> 'aam', tari2a -> "tari'a", 7ke -> 'hke': numbers in Arabizi words become sounds."""
    words = [w for w in NUMBER_WORD.findall(text) if not TECH.match(w)]
    # "3am" alone in an English sentence is the time (3 AM), so only change words when it's really Arabizi.
    real = [w for w in words if not re.fullmatch(r"\d{1,2}(am|pm)", w, re.IGNORECASE)]
    if not real:
        return text

    def sound(m: re.Match) -> str:
        w = m.group(0)
        if TECH.match(w) and not re.fullmatch(r"\d(am|pm)", w, re.IGNORECASE):
            return w
        w = re.sub(r"(?<=[a-z])3(?=[a-z])", "a", w)   # se3dak -> seadak (the ain sound in the middle)
        w = "".join(ARABIZI_SOUNDS.get(c, c) for c in w)
        return w.strip("'") or w
    return NUMBER_WORD.sub(sound, text)


def say_nicely(text: str) -> str:
    """Make text sound like a person said it: full month and day names, simple times, words for symbols."""
    text = TIME_ZONE.sub("", text)
    text = _arabizi_sounds(text)
    text = MONTH_NEAR_NUMBER.sub(lambda m: MONTHS[(m.group(1) or m.group(2) or m.group(3)).lower()], text)
    text = MONTH_CAPS.sub(lambda m: MONTHS[m.group(1).lower()], text)
    text = DAY_ABBR.sub(lambda m: DAYS[(m.group(1) or m.group(2)).lower()], text)
    text = CLOCK.sub(_clock, text)
    text = CLOCK_SHORT.sub(lambda m: f"{int(m.group(1))} {'AM' if m.group(2).lower() == 'a' else 'PM'}", text)
    text = re.sub(r"\b0(\d)(?=(st|nd|rd|th)\b)", r"\1", text)           # 07th -> 7th
    for pattern, words in MATH:
        text = pattern.sub(words, text)
    return text


def clean(text: str) -> str:
    """Remove the things that should not be read aloud, and say the rest naturally."""
    text = URL.sub(" ", text)
    text = EMOJI.sub("", text)
    text = LIST_MARK.sub("", text)
    text = SYMBOLS.sub("", text)
    text = say_nicely(text)
    return " ".join(text.split())


def _model():
    """Load Kokoro the first time it is needed."""
    global _kokoro
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        _kokoro = Kokoro(str(ROOT / VOICE["model"]), str(ROOT / VOICE["voices"]))
    return _kokoro


def warm_up() -> None:
    """Load Kokoro and say one tiny word in silence, so his first real sentence is fast."""
    if not VOICE.get("enabled"):
        return
    with _lock:
        _model().create("Ready.", voice=VOICE["voice"], speed=VOICE["speed"], lang=VOICE["lang"])


def speak_wav(text: str) -> bytes | None:
    """Return the spoken text as WAV bytes, or None if there is nothing to say."""
    if not VOICE.get("enabled"):
        return None
    if ARABIC.search(text):          # George only speaks English
        return None
    text = clean(text)
    if not re.search(r"[A-Za-z0-9]", text):
        return None

    with _lock:
        samples, rate = _model().create(
            text, voice=VOICE["voice"], speed=VOICE["speed"], lang=VOICE["lang"]
        )

    # Kokoro gives numbers between -1 and 1; a WAV file stores them as 16-bit whole numbers.
    pcm = (np.clip(samples, -1, 1) * 32767).astype(np.int16)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)      # mono
        w.setsampwidth(2)      # 2 bytes = 16 bit
        w.setframerate(rate)   # normally 24000 samples per second
        w.writeframes(pcm.tobytes())
    return buf.getvalue()
```

### `jarvis/files.py`

```python
"""Reads files you attach with the "+" button, so Jarvis can read their text.

Text files and PDFs: their text goes to the brain with your next message.
Photos: not yet (they need a "vision" brain, a later download).
"""
import io
from pathlib import Path

MAX_CHARS = 12_000   # longer files are cut, so the brain doesn't get overloaded

TEXT_TYPES = {
    ".txt", ".md", ".py", ".js", ".ts", ".css", ".html", ".htm", ".json", ".csv", ".xml",
    ".yaml", ".yml", ".toml", ".ini", ".cfg", ".log", ".java", ".c", ".cpp", ".h", ".cs",
    ".bat", ".ps1", ".sh", ".sql", ".lua", ".rtf",
}
IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"}


def _pdf_text(data: bytes) -> str:
    from pypdf import PdfReader   # loaded only when a PDF is attached
    reader = PdfReader(io.BytesIO(data))
    return "\n".join((page.extract_text() or "") for page in reader.pages)


def read_file(name: str, data: bytes) -> dict:
    """Return {name, kind, text, cut, note}. kind is "text", "image" or "unsupported"."""
    ext = Path(name).suffix.lower()
    result = {"name": name, "kind": "unsupported", "text": "", "cut": False, "note": ""}

    if ext in IMAGE_TYPES:
        result["kind"] = "image"
        result["note"] = "Photos need the vision brain download (coming later)."
        return result

    try:
        if ext == ".pdf":
            text = _pdf_text(data)
        elif ext in TEXT_TYPES:
            text = data.decode("utf-8", errors="replace")
        else:
            result["note"] = f"Jarvis can't read {ext or 'this kind of'} files yet."
            return result
    except Exception as e:   # a broken or locked file: say so instead of crashing
        result["note"] = f"Could not read this file: {e}"
        return result

    text = text.strip()
    if not text:
        result["note"] = "No text found in this file (a scanned PDF needs the vision brain later)."
        return result
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS]
        result["cut"] = True
        result["note"] = f"Only the first {MAX_CHARS:,} characters are used."
    result["kind"] = "text"
    result["text"] = text
    return result
```

### `jarvis/chats.py`

```python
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
```

### `web/index.html`

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Jarvis</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="stylesheet" href="style.css">
  <script type="importmap">
    { "imports": { "three": "./vendor/three.module.js" } }
  </script>
</head>
<body>
  <aside id="sidebar">
    <button id="new-chat">+ New chat</button>
    <div class="side-label">Past chats</div>
    <ul id="chat-list"></ul>
    <button id="memory-btn" type="button" title="What Jarvis has learned">Memory</button>
  </aside>

  <!-- Memory panel: lessons (corrections) and facts about you. Saved in data/memory.json -->
  <div id="memory-panel" hidden>
    <div class="mem-box">
      <div class="mem-head"><b>Jarvis's memory</b><button id="mem-close" type="button" title="Close">✕</button></div>
      <div class="side-label">Lessons (how he should answer)</div>
      <ul id="mem-lessons"></ul>
      <div class="side-label">About you</div>
      <ul id="mem-facts"></ul>
      <form id="mem-add">
        <select id="mem-kind"><option value="lessons">Lesson</option><option value="about_me">About me</option></select>
        <input id="mem-text" placeholder="Add something for him to remember…" dir="auto">
        <button type="submit">Add</button>
      </form>
    </div>
  </div>

  <main>
    <section id="sphere-wrap">
      <canvas id="sphere"></canvas>
      <div id="status">offline · private</div>
      <!-- Voice on/off: Jarvis speaks his replies out loud while he writes them -->
      <button id="speaker" type="button" hidden>
        <svg class="on" viewBox="0 0 24 24"><path d="M4 9v6h4l5 4V5L8 9H4z"/><path d="M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12" fill="none"/></svg>
        <svg class="off" viewBox="0 0 24 24"><path d="M4 9v6h4l5 4V5L8 9H4z"/><path d="M17 9l5 6M22 9l-5 6" fill="none"/></svg>
      </button>
    </section>

    <section id="messages" aria-live="polite"></section>

    <form id="composer">
      <div id="chips"></div>   <!-- attached files show up here -->
      <textarea id="input" rows="1" placeholder="Talk to Jarvis…" dir="auto" autofocus></textarea>
      <div class="bar">
        <div class="plus-wrap">
          <button id="plus" class="icon" type="button" title="Add files (Ctrl+U)">
            <svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14" fill="none"/></svg>
          </button>
          <div id="plus-menu" hidden>
            <button id="add-files" type="button">
              <svg viewBox="0 0 24 24"><path d="M20 11.5l-8 8a5 5 0 0 1-7-7l8.5-8.5a3.3 3.3 0 0 1 4.7 4.7L9.7 17a1.7 1.7 0 0 1-2.4-2.4L15 7" fill="none"/></svg>
              <span>Add files or photos</span><kbd>Ctrl+U</kbd>
            </button>
          </div>
          <input id="file-picker" type="file" multiple hidden>
        </div>
        <div class="spacer"></div>
        <button id="voice-mode" class="icon" type="button" title="Voice conversation (coming next: needs the Whisper download)">
          <svg viewBox="0 0 24 24"><path d="M4 10v4M8 7v10M12 4v16M16 7v10M20 10v4" fill="none"/></svg>
        </button>
        <button id="mic" class="icon" type="button" title="Dictation (coming next: needs the Whisper download)">
          <svg viewBox="0 0 24 24"><rect x="9" y="3" width="6" height="11" rx="3" fill="none"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21" fill="none"/></svg>
        </button>
        <button id="send" type="submit" title="Send (Enter)">
          <svg viewBox="0 0 24 24"><path d="M12 19V5M6 11l6-6 6 6" fill="none"/></svg>
        </button>
      </div>
    </form>
    <div id="toast" hidden></div>
  </main>

  <script type="module" src="sphere.js"></script>
  <script type="module" src="chat.js"></script>
</body>
</html>
```

### `web/style.css`

```css
:root {
  --bg: #000;
  --panel: #0b0b14;
  --line: #1c1c2e;
  --text: #e8e8f2;
  --muted: #8a8aa3;
  --blue: #4f7dff;
  --purple: #9b5cff;
  --pink: #ff5ca8;
}
* { box-sizing: border-box; }
html, body { margin: 0; height: 100%; background: var(--bg); color: var(--text);
  font: 15px/1.5 "Segoe UI", system-ui, sans-serif; overflow: hidden; }
body { display: flex; }

/* Sidebar: past chats */
#sidebar { width: 240px; flex-shrink: 0; background: var(--panel); border-right: 1px solid var(--line);
  display: flex; flex-direction: column; padding: 12px; gap: 8px; }
#new-chat { background: linear-gradient(90deg, var(--blue), var(--purple), var(--pink)); color: #fff; border: 0;
  border-radius: 10px; padding: 10px; font-weight: 600; cursor: pointer; }
#new-chat:hover { filter: brightness(1.15); }
.side-label { color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: .08em; margin-top: 8px; }
#chat-list { list-style: none; margin: 0; padding: 0; overflow-y: auto; flex: 1; }
#chat-list li { display: flex; align-items: center; gap: 6px; padding: 8px 10px; border-radius: 8px; cursor: pointer;
  color: var(--muted); white-space: nowrap; }
#chat-list li span { overflow: hidden; text-overflow: ellipsis; flex: 1; }
#chat-list li:hover { background: #151525; color: var(--text); }
#chat-list li.active { background: #1b1b33; color: var(--text); }
#chat-list li button { visibility: hidden; background: none; border: 0; color: var(--muted); cursor: pointer; font-size: 14px; }
#chat-list li:hover button { visibility: visible; }
#chat-list li button:hover { color: var(--pink); }

/* Main area */
main { flex: 1; display: flex; flex-direction: column; min-width: 0; }
#sphere-wrap { position: relative; height: 42vh; min-height: 220px; flex-shrink: 0; }
#sphere { width: 100%; height: 100%; display: block; }
#status { position: absolute; bottom: -4px; width: 100%; text-align: center; color: var(--muted); font-size: 12px;
  letter-spacing: .1em; text-transform: uppercase; }

#messages { flex: 1; overflow-y: auto; padding: 8px max(16px, calc((100% - 760px) / 2)); }
.msg { margin: 10px 0; padding: 10px 14px; border-radius: 14px; max-width: 85%; white-space: pre-wrap; word-wrap: break-word; }
.msg.user { margin-left: auto; background: #1a1a30; border: 1px solid #2a2a48; }
.msg.assistant { background: transparent; border: 1px solid var(--line); }
/* tool chips above a reply: "🛠 calculator", "💾 saved outputs\x.txt  [Open folder]" */
.tool-chips { display: flex; flex-wrap: wrap; gap: 6px; margin: 10px 0 -4px; }
.tool-chip { font-size: 12px; color: var(--muted); background: #12121f; border: 1px solid #2a2a48;
  border-radius: 999px; padding: 3px 10px; }
.tool-chip.failed { opacity: 0.6; text-decoration: line-through; }
.tool-chip button { background: none; border: 0; padding: 0 0 0 4px; color: var(--blue); cursor: pointer; font-size: 12px; }
.tool-chip button:hover { color: var(--pink); }
.msg.assistant.pending::after { content: "▋"; color: var(--purple); animation: blink 1s steps(2) infinite; }
@keyframes blink { 50% { opacity: 0; } }
.empty-hint { color: var(--muted); text-align: center; margin-top: 24px; }

/* The input box: typing area on top, buttons underneath (+ on the left; voice, mic, send on the right) */
#composer { display: flex; flex-direction: column; gap: 6px; margin: 8px max(16px, calc((100% - 760px) / 2)) 16px;
  background: var(--panel); border: 1px solid #2a2a48; border-radius: 18px; padding: 10px 10px 8px; }
#composer:focus-within { border-color: var(--purple); }
#input { resize: none; background: none; color: var(--text); border: 0; padding: 4px 6px; font: inherit;
  max-height: 160px; outline: none; }
.bar { display: flex; align-items: center; gap: 4px; }
.spacer { flex: 1; }
svg { width: 20px; height: 20px; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.icon { width: 34px; height: 34px; display: grid; place-items: center; border: 0; border-radius: 10px;
  background: none; color: var(--muted); cursor: pointer; }
.icon:hover { background: #1b1b33; color: var(--text); }
.icon.soon { opacity: .55; }
#send { width: 34px; height: 34px; display: grid; place-items: center; border: 0; border-radius: 50%; color: #fff;
  cursor: pointer; background: linear-gradient(135deg, var(--blue), var(--purple), var(--pink)); }
#send:disabled { opacity: .4; cursor: default; }

/* "+" dropdown */
.plus-wrap { position: relative; }
#plus-menu { position: absolute; bottom: 42px; left: 0; min-width: 250px; padding: 6px; z-index: 5;
  background: #12121f; border: 1px solid #2a2a48; border-radius: 14px; box-shadow: 0 8px 30px #000a; }
#plus-menu[hidden] { display: none; }
#plus-menu button { display: flex; align-items: center; gap: 10px; width: 100%; padding: 9px 10px; border: 0;
  border-radius: 9px; background: none; color: var(--text); font: inherit; cursor: pointer; text-align: left; }
#plus-menu button:hover { background: #1f1f38; }
#plus-menu span { flex: 1; }
kbd { color: var(--muted); font: 12px "Segoe UI", sans-serif; }

/* Attached file chips */
#chips { display: flex; flex-wrap: wrap; gap: 6px; }
#chips:empty { display: none; }
.chip { display: flex; align-items: center; gap: 6px; max-width: 260px; padding: 5px 6px 5px 10px; font-size: 13px;
  background: #1a1a30; border: 1px solid #2a2a48; border-radius: 10px; }
.chip.warn { border-color: #6b3a55; color: var(--muted); }
.chip span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.chip button { border: 0; background: none; color: var(--muted); cursor: pointer; font-size: 14px; }
.chip button:hover { color: var(--pink); }

/* Speaker on/off, top right of the sphere */
#speaker { position: absolute; top: 10px; right: 14px; width: 36px; height: 36px; display: grid; place-items: center;
  border: 1px solid #2a2a48; border-radius: 50%; background: var(--panel); color: var(--text); cursor: pointer; }
#speaker:hover { border-color: var(--purple); }
#speaker[hidden] { display: none; }
#speaker .off, #speaker.muted .on { display: none; }
#speaker.muted .off { display: block; }
#speaker.muted { color: var(--muted); }

/* Memory: sidebar button, panel, and the Teach button under replies */
#memory-btn { background: none; border: 1px solid #2a2a48; color: var(--text); border-radius: 10px; padding: 9px;
  font: inherit; cursor: pointer; }
#memory-btn:hover { border-color: var(--purple); }
#memory-panel { position: fixed; inset: 0; z-index: 20; display: grid; place-items: center; background: #000b; }
#memory-panel[hidden] { display: none; }
.mem-box { width: min(620px, 92vw); max-height: 80vh; overflow-y: auto; padding: 16px; display: flex;
  flex-direction: column; gap: 8px; background: var(--panel); border: 1px solid #2a2a48; border-radius: 16px; }
.mem-head { display: flex; justify-content: space-between; align-items: center; }
.mem-head button { background: none; border: 0; color: var(--muted); font-size: 16px; cursor: pointer; }
.mem-box ul { list-style: none; margin: 0; padding: 0; }
.mem-box li { display: flex; gap: 8px; align-items: flex-start; padding: 7px 10px; border-radius: 8px; }
.mem-box li:hover { background: #151525; }
.mem-box li span { flex: 1; }
.mem-box li.none { color: var(--muted); }
.mem-box li button { background: none; border: 0; color: var(--muted); cursor: pointer; }
.mem-box li button:hover { color: var(--pink); }
#mem-add { display: flex; gap: 6px; margin-top: 6px; }
#mem-add select, #mem-add input, .teach-form input { background: #12121f; color: var(--text); border: 1px solid #2a2a48;
  border-radius: 8px; padding: 7px 9px; font: inherit; outline: none; }
#mem-add input, .teach-form input { flex: 1; }
#mem-add button, .teach-form button { border: 0; border-radius: 8px; padding: 7px 14px; color: #fff; cursor: pointer;
  background: linear-gradient(90deg, var(--blue), var(--purple), var(--pink)); }
.teach { display: block; margin-top: 6px; background: none; border: 0; padding: 0; color: var(--muted);
  font-size: 12px; cursor: pointer; visibility: hidden; }
.msg.assistant:hover .teach { visibility: visible; }
.teach:hover { color: var(--pink); }
.teach-form { display: flex; gap: 6px; max-width: 85%; margin: -4px 0 10px; }

/* Small message that pops up for a few seconds */
#toast { position: fixed; bottom: 110px; left: 50%; transform: translateX(-50%); max-width: 80%; z-index: 10;
  padding: 9px 16px; border-radius: 12px; background: #1b1b33; border: 1px solid var(--purple); font-size: 14px; }
#toast[hidden] { display: none; }

::-webkit-scrollbar { width: 8px; }
::-webkit-scrollbar-thumb { background: #22223a; border-radius: 4px; }
```

### `web/chat.js`

```javascript
// The chat: sending messages, showing answers as they stream in, and the past-chats list.
import { setMood } from "./sphere.js";
import * as voice from "./voice.js";
import { hasFiles, takeFiles } from "./files.js";
import "./mic.js";   // the microphone buttons (they say "coming next" for now)
import * as memory from "./memory.js";   // learning: "Learned" toasts, Teach button, Memory panel

const $ = (id) => document.getElementById(id);
const list = $("chat-list"), messages = $("messages"), input = $("input"), send = $("send");

let currentId = null;   // null = a fresh chat that isn't saved until the first message
let busy = false;

async function api(path, opts = {}) {
  const r = await fetch(path, { headers: { "Content-Type": "application/json" }, ...opts });
  if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
  return r;
}

function addBubble(role, text) {
  messages.querySelector(".empty-hint")?.remove();
  const div = document.createElement("div");
  div.className = `msg ${role}`;
  div.dir = "auto";              // Arabic text flows right-to-left automatically
  div.textContent = text;
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
  return div;
}

// --- Tool use: the server sends "\x1e{json}\x1f" inside the reply; we show a chip instead ---
const TOOL_START = "\x1e", TOOL_END = "\x1f";
const ICONS = { calculator: "🛠", clock: "🕒", units: "📏", "saved file": "💾" };

function chipRow(bubble) {   // the row of chips just above a reply
  let row = bubble.previousElementSibling;
  if (!row?.classList.contains("tool-chips")) {
    row = document.createElement("div");
    row.className = "tool-chips";
    bubble.before(row);
  }
  return row;
}

function addChip(bubble, ev) {
  const chip = document.createElement("span");
  chip.className = "tool-chip" + (ev.ok === false ? " failed" : "");
  const icon = ev.path || ev.tool === "save_file" ? "💾" : ICONS[ev.label] || "🛠";
  chip.textContent = ev.path ? `${icon} saved ${ev.path}` : `${icon} ${ev.label}${ev.ok === false ? " (failed)" : ""}`;
  if (ev.path) {
    const open = document.createElement("button");
    open.textContent = "Open folder";
    open.onclick = () => api("/api/open-outputs", { method: "POST" }).catch((e) => alert(e.message));
    chip.append(" ", open);
  }
  chipRow(bubble).appendChild(chip);
}

// Splits streamed text into normal words and tool markers (a marker may arrive in two pieces).
function makeSplitter(onTool) {
  let held = "";
  return (piece) => {
    let text = "", s = held + piece;
    held = "";
    while (s) {
      const a = s.indexOf(TOOL_START);
      if (a < 0) { text += s; break; }
      text += s.slice(0, a);
      const b = s.indexOf(TOOL_END, a);
      if (b < 0) { held = s.slice(a); break; }   // wait for the rest of the marker
      try { onTool(JSON.parse(s.slice(a + 1, b))); } catch { /* broken marker: skip it */ }
      s = s.slice(b + 1);
    }
    return text;
  };
}

// A saved reply may start with "[used: calculator, outputs\x.txt]": show it as chips again.
function addSavedReply(content) {
  const m = content.match(/^\[used: ([^\]\n]*)\]\n?/);
  const bubble = addBubble("assistant", m ? content.slice(m[0].length) : content);
  for (const item of m ? m[1].split(", ") : []) {
    const isPath = /[\\/]/.test(item);
    addChip(bubble, isPath ? { tool: "save_file", path: item } : { label: item });
  }
  return bubble;
}

function showEmpty() {
  messages.innerHTML = '<div class="empty-hint">Ask me anything. English, عربي, or Arabizi.</div>';
}

async function refreshList() {
  const chats = await (await api("/api/chats")).json();
  list.innerHTML = "";
  for (const c of chats) {
    const li = document.createElement("li");
    li.className = c.id === currentId ? "active" : "";
    li.title = c.title;
    const name = document.createElement("span");
    name.textContent = c.title;
    name.dir = "auto";
    const del = document.createElement("button");
    del.textContent = "✕";
    del.title = "Delete chat";
    del.onclick = async (e) => {
      e.stopPropagation();
      if (!confirm(`Delete "${c.title}"?`)) return;
      await api(`/api/chats/${c.id}`, { method: "DELETE" });
      if (c.id === currentId) newChat();
      refreshList();
    };
    li.append(name, del);
    li.onclick = () => openChat(c.id);
    list.appendChild(li);
  }
}

function newChat() {
  if (busy) return;
  voice.stop();
  currentId = null;
  showEmpty();
  refreshList();
  input.focus();
}

async function openChat(id) {
  if (busy) return;
  const chat = await (await api(`/api/chats/${id}`)).json();
  currentId = id;
  messages.innerHTML = "";
  for (const m of chat.messages) {
    if (m.role === "assistant") addSavedReply(m.content); else addBubble(m.role, m.content);
  }
  if (!chat.messages.length) showEmpty();
  refreshList();
  input.focus();
}

// His voice doesn't read the reply back: the server makes a short spoken version
// (an explanation for math, a summary for long answers, short replies as they are).
async function speakAbout(chatId) {
  try {
    const r = await api(`/api/chats/${chatId}/spoken`, { method: "POST" });
    const reader = r.body.getReader();
    const decoder = new TextDecoder();
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      voice.feed(decoder.decode(value, { stream: true }));
    }
  } catch { /* no voice this time; the text is still on screen */ }
}

// Types the reply out at reading speed instead of dropping it all in at once.
// If a long reply is far ahead, it types faster so it never lags more than a few seconds.
const TYPE_SPEED = 30;   // letters per second
function makeTyper(bubble) {
  let target = "", shown = 0, done = false, last = performance.now(), finish;
  const finished = new Promise((r) => (finish = r));
  function tick(now) {
    const behind = target.length - shown;
    const rate = Math.max(TYPE_SPEED, behind / 4);
    const n = Math.floor(((now - last) / 1000) * rate);
    if (n > 0) {
      shown = Math.min(target.length, shown + n);
      bubble.textContent = target.slice(0, shown);
      messages.scrollTop = messages.scrollHeight;
      last = now;
    } else if (behind === 0) {
      last = now;
    }
    if (done && shown >= target.length) return finish();
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
  return {
    add(piece) { target += piece; },
    end() { done = true; return finished; },
  };
}

async function sendMessage(text) {
  busy = true;
  send.disabled = true;
  voice.begin();   // stops any speech still playing; gets ready to speak the new reply
  const attachments = takeFiles();   // files added with "+", sent along with this message
  const before = [...messages.querySelectorAll(".msg.assistant")].pop()?.firstChild?.textContent || "";
  try {
    if (!currentId) currentId = (await (await api("/api/chats", { method: "POST" })).json()).id;
    const names = attachments.map((a) => a.name).join(", ");
    addBubble("user", text + (names ? `${text ? "\n" : ""}[attached: ${names}]` : ""));
    const bubble = addBubble("assistant", "");
    bubble.classList.add("pending");
    setMood("thinking");

    const r = await api(`/api/chats/${currentId}/message`, {
      method: "POST", body: JSON.stringify({ text, attachments }),
    });
    const reader = r.body.getReader();
    const decoder = new TextDecoder();
    const typer = makeTyper(bubble);
    const split = makeSplitter((ev) => addChip(bubble, ev));   // tool chips never reach the voice
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      const piece = split(decoder.decode(value, { stream: true }));
      if (piece) typer.add(piece);   // (the sphere stays still while he writes)
    }
    // The whole reply has arrived: he starts talking while the text is still typing out.
    const talking = voice.isOn() ? speakAbout(currentId) : null;
    await typer.end();
    bubble.classList.remove("pending");
    memory.addTeachButton(bubble, text);   // "Teach" under the reply
    memory.afterReply(text, before);       // learns in the background if you corrected him
    await talking;
  } catch (e) {
    addBubble("assistant", `[Jarvis problem: ${e.message}]`);
  } finally {
    voice.finish();                          // speak whatever is left of the reply
    if (!voice.isSpeaking()) setMood("idle"); // if he is still talking, voice.js sets idle later
    busy = false;
    send.disabled = false;
    refreshList();
    input.focus();
  }
}

$("composer").onsubmit = (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if ((!text && !hasFiles()) || busy) return;   // a message can be just a file
  input.value = "";
  input.style.height = "auto";
  sendMessage(text);
};
input.addEventListener("keydown", (e) => {   // Enter sends, Shift+Enter makes a new line
  if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); $("composer").requestSubmit(); }
});
input.addEventListener("input", () => {
  input.style.height = "auto";
  input.style.height = Math.min(input.scrollHeight, 160) + "px";
});
$("new-chat").onclick = newChat;

newChat();   // every time Jarvis opens, it starts a new chat
```

### `web/voice.js`

```javascript
// Jarvis's voice in the window: once his answer is written, he talks you through it, sentence by sentence.
// (chat.js gets the spoken version from the server and feeds it in here.)
// The server turns each piece of text into sound (/api/speak); here we play the sounds in order,
// add a small "AI" echo, and tell the sphere how loud he is so it moves with his voice.
// The speaker button (top right of the sphere) turns the voice on or off.
import { setMood, setVoiceLevel } from "./sphere.js";

const button = document.getElementById("speaker");

let enabled = false;                                       // does the server have a voice?
let voiceOn = localStorage.getItem("jarvis-voice") !== "off";
let echo = 0;                                              // echo strength from config.toml

let ctx = null;          // the Web Audio "sound card", made on first use
let input = null;        // where each sentence's sound goes in
let analyser = null;     // measures loudness for the sphere
let current = null;      // the sentence playing right now

let buffer = "";         // reply text not spoken yet
let collecting = false;  // true while a reply is being written
let queue = [];          // pieces waiting: each is a promise of decoded sound
let playing = false;
let round = 0;           // goes up on stop(), so old pieces still loading are thrown away

// --- Settings from the server, and the speaker button ---
fetch("/api/voice").then((r) => r.json()).then((v) => {
  enabled = v.enabled;
  echo = v.echo;
  button.hidden = !enabled;
  showButton();
}).catch(() => { button.hidden = true; });

function showButton() {
  button.classList.toggle("muted", !voiceOn);
  button.title = voiceOn ? "Voice on (click to mute)" : "Voice off (click to turn on)";
}

button.onclick = () => {
  voiceOn = !voiceOn;
  localStorage.setItem("jarvis-voice", voiceOn ? "on" : "off");
  showButton();
  if (!voiceOn) stop();   // muting silences him at once
};

const speaking = () => enabled && voiceOn;

// --- Build the sound path once: voice -> warmer bass -> (dry + echo) -> loudness meter -> speakers ---
function setup() {
  if (ctx) return;
  ctx = new AudioContext();

  input = ctx.createBiquadFilter();       // a gentle lift of the low notes: a deeper, fuller voice
  input.type = "lowshelf";
  input.frequency.value = 220;
  input.gain.value = 3;

  analyser = ctx.createAnalyser();
  analyser.fftSize = 512;
  analyser.connect(ctx.destination);
  input.connect(analyser);                // the normal ("dry") voice

  const delay = ctx.createDelay(1);       // the echo: the voice again, 0.07 s later, fading
  delay.delayTime.value = 0.07;
  const feedback = ctx.createGain();
  feedback.gain.value = 0.25;
  const wet = ctx.createGain();
  wet.gain.value = echo;
  input.connect(delay);
  delay.connect(feedback);
  feedback.connect(delay);
  delay.connect(wet);
  wet.connect(analyser);

  meter();
}

// Every frame: how loud is he right now? (0 = silent, 1 = loud) -> the sphere
function meter() {
  const data = new Uint8Array(analyser.fftSize);
  const tick = () => {
    analyser.getByteTimeDomainData(data);
    let sum = 0;
    for (const v of data) sum += ((v - 128) / 128) ** 2;
    setVoiceLevel(Math.min(Math.sqrt(sum / data.length) * 4, 1));
    requestAnimationFrame(tick);
  };
  tick();
}

// --- Called by chat.js: begin() when a message is sent, feed() for each piece, finish() at the end ---
export function begin() {
  stop();
  if (!speaking()) return;
  setup();
  ctx.resume();     // must happen right after the click/Enter, or the browser blocks sound
  collecting = true;
}

// As the text streams in, cut off a piece to speak as soon as one is ready:
//  - a sentence: ends at . ! ? with a space after it (so "3.14" stays whole), or a new line; 12+ chars
//  - a long clause: ends at , ; : with a space after it, once 40+ chars have built up
// Short pieces wait for more text, so his voice doesn't sound choppy.
export function feed(piece) {
  if (!collecting) return;
  buffer += piece;
  const ends = /[.!?]+["')\]]*(?=\s)|\n|[,;:](?=\s)/g;
  let m;
  while ((m = ends.exec(buffer))) {
    const end = m.index + m[0].length;
    const text = buffer.slice(0, end).trim();
    const isClause = /[,;:]/.test(m[0]);
    if (text.length >= (isClause ? 25 : 8)) {   // start with a short first piece, so he starts talking sooner
      say(text);
      buffer = buffer.slice(end);
      ends.lastIndex = 0;
    }
  }
}

export function finish() {
  if (!collecting) return;
  collecting = false;
  if (buffer.trim()) say(buffer.trim());   // whatever is left at the end
  buffer = "";
  if (!playing && !queue.length) setMood("idle");
}

export function isOn() {
  return speaking();
}

export function isSpeaking() {
  return playing || queue.length > 0;
}

// Stop talking now: used by the speaker button, a new message, and New chat.
export function stop() {
  round++;
  buffer = "";
  collecting = false;
  queue = [];
  if (current) { current.onended = null; current.stop(); current = null; }
  if (playing) setMood("idle");
  playing = false;
}

// --- The queue: ask the server for each piece right away, but play them in order ---
function say(text) {
  const myRound = round;
  const sound = fetch("/api/speak", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  })
    .then((r) => (r.status === 200 ? r.arrayBuffer() : null))
    .then((data) => (data && myRound === round ? ctx.decodeAudioData(data) : null))
    .catch(() => null);   // if one piece fails, skip it and keep going
  queue.push(sound);
  if (!playing) playNext();
}

async function playNext() {
  const myRound = round;
  if (!queue.length) {
    playing = false;
    if (!collecting) setMood("idle");   // done writing and done speaking
    return;
  }
  playing = true;
  const sound = await queue[0];
  if (myRound !== round) return;   // stop() was called while this was loading
  queue.shift();
  if (!sound) return playNext();

  setMood("talking");
  current = ctx.createBufferSource();
  current.buffer = sound;
  current.connect(input);
  current.onended = () => { current = null; playNext(); };
  current.start();
}
```

### `web/sphere.js`

```javascript
// The Jarvis sphere: thousands of glowing dots on a ball whose surface waves like liquid.
// Moods: "idle" and "thinking" (still), "talking" (moves, only while his voice plays).
// While Jarvis speaks, his voice loudness (setVoiceLevel) adds wave height on top.
import * as THREE from "three";

const canvas = document.getElementById("sphere");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setClearColor(0x000000, 1);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 100);
camera.position.set(0, 0, 3.7);

// --- Dots placed evenly on a ball (Fibonacci sphere) ---
const COUNT = 6000;
const positions = new Float32Array(COUNT * 3);
const seeds = new Float32Array(COUNT);
const golden = Math.PI * (3 - Math.sqrt(5));
for (let i = 0; i < COUNT; i++) {
  const y = 1 - (i / (COUNT - 1)) * 2;
  const r = Math.sqrt(1 - y * y);
  const t = golden * i;
  positions.set([Math.cos(t) * r, y, Math.sin(t) * r], i * 3);
  seeds[i] = Math.random();
}
const geometry = new THREE.BufferGeometry();
geometry.setAttribute("position", new THREE.BufferAttribute(positions, 3));
geometry.setAttribute("seed", new THREE.BufferAttribute(seeds, 1));

// --- The shader: moves each dot in and out with smooth 3D noise, colors blue -> purple -> pink ---
const uniforms = {
  uTime: { value: 0 },
  uAmp: { value: 0.08 },       // how tall the waves are
  uSpeed: { value: 0.25 },     // how fast the waves move
  uSize: { value: 3.4 },
  uPixelRatio: { value: renderer.getPixelRatio() },
};

const material = new THREE.ShaderMaterial({
  uniforms,
  transparent: true,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
  vertexShader: /* glsl */ `
    uniform float uTime, uAmp, uSpeed, uSize, uPixelRatio;
    attribute float seed;
    varying float vMix;
    varying float vGlow;
    varying float vDepth;

    // Simplex noise (Ashima Arts / Stefan Gustavson, MIT license)
    vec3 mod289(vec3 x){return x-floor(x*(1.0/289.0))*289.0;}
    vec4 mod289(vec4 x){return x-floor(x*(1.0/289.0))*289.0;}
    vec4 permute(vec4 x){return mod289(((x*34.0)+1.0)*x);}
    vec4 taylorInvSqrt(vec4 r){return 1.79284291400159-0.85373472095314*r;}
    float snoise(vec3 v){
      const vec2 C=vec2(1.0/6.0,1.0/3.0); const vec4 D=vec4(0.0,0.5,1.0,2.0);
      vec3 i=floor(v+dot(v,C.yyy)); vec3 x0=v-i+dot(i,C.xxx);
      vec3 g=step(x0.yzx,x0.xyz); vec3 l=1.0-g; vec3 i1=min(g.xyz,l.zxy); vec3 i2=max(g.xyz,l.zxy);
      vec3 x1=x0-i1+C.xxx; vec3 x2=x0-i2+C.yyy; vec3 x3=x0-D.yyy;
      i=mod289(i);
      vec4 p=permute(permute(permute(i.z+vec4(0.0,i1.z,i2.z,1.0))+i.y+vec4(0.0,i1.y,i2.y,1.0))+i.x+vec4(0.0,i1.x,i2.x,1.0));
      float n_=0.142857142857; vec3 ns=n_*D.wyz-D.xzx;
      vec4 j=p-49.0*floor(p*ns.z*ns.z); vec4 x_=floor(j*ns.z); vec4 y_=floor(j-7.0*x_);
      vec4 x=x_*ns.x+ns.yyyy; vec4 y=y_*ns.x+ns.yyyy; vec4 h=1.0-abs(x)-abs(y);
      vec4 b0=vec4(x.xy,y.xy); vec4 b1=vec4(x.zw,y.zw);
      vec4 s0=floor(b0)*2.0+1.0; vec4 s1=floor(b1)*2.0+1.0; vec4 sh=-step(h,vec4(0.0));
      vec4 a0=b0.xzyw+s0.xzyw*sh.xxyy; vec4 a1=b1.xzyw+s1.xzyw*sh.zzww;
      vec3 p0=vec3(a0.xy,h.x); vec3 p1=vec3(a0.zw,h.y); vec3 p2=vec3(a1.xy,h.z); vec3 p3=vec3(a1.zw,h.w);
      vec4 norm=taylorInvSqrt(vec4(dot(p0,p0),dot(p1,p1),dot(p2,p2),dot(p3,p3)));
      p0*=norm.x; p1*=norm.y; p2*=norm.z; p3*=norm.w;
      vec4 m=max(0.6-vec4(dot(x0,x0),dot(x1,x1),dot(x2,x2),dot(x3,x3)),0.0); m=m*m;
      return 42.0*dot(m*m,vec4(dot(p0,x0),dot(p1,x1),dot(p2,x2),dot(p3,x3)));
    }

    void main() {
      vec3 p = position;
      float t = uTime;   // already includes the speed (see frame())
      float n = snoise(p * 1.6 + vec3(0.0, t, t * 0.7)) * 0.7
              + snoise(p * 3.2 - vec3(t * 1.3, 0.0, t)) * 0.3;
      vec3 moved = p * (1.0 + n * uAmp);

      vMix = clamp(p.x * 0.5 + p.y * 0.3 + 0.5, 0.0, 1.0);  // where along blue->pink this dot sits
      vGlow = 0.55 + 0.45 * smoothstep(-0.5, 0.8, n);       // wave tops glow brighter

      vec4 mv = modelViewMatrix * vec4(moved, 1.0);
      vDepth = smoothstep(-5.0, -2.6, mv.z);                 // dots at the back fade out
      gl_Position = projectionMatrix * mv;
      gl_PointSize = uSize * uPixelRatio * (0.7 + seed * 0.6) * (3.4 / -mv.z);
    }
  `,
  fragmentShader: /* glsl */ `
    varying float vMix;
    varying float vGlow;
    varying float vDepth;
    void main() {
      float d = length(gl_PointCoord - 0.5);
      if (d > 0.5) discard;
      float soft = smoothstep(0.5, 0.0, d);
      vec3 blue = vec3(0.25, 0.45, 1.0);
      vec3 purple = vec3(0.62, 0.32, 1.0);
      vec3 pink = vec3(1.0, 0.33, 0.62);
      vec3 col = vMix < 0.5 ? mix(blue, purple, vMix * 2.0) : mix(purple, pink, (vMix - 0.5) * 2.0);
      gl_FragColor = vec4(col * vGlow * 1.25, soft * (0.3 + 0.7 * vDepth));
    }
  `,
});

const dots = new THREE.Points(geometry, material);
scene.add(dots);

// --- Moods ---
const MOODS = {
  // fruk: the sphere stays still until Jarvis actually speaks.
  idle:     { amp: 0.06, speed: 0.0,  spin: 0.0 },
  thinking: { amp: 0.06, speed: 0.0,  spin: 0.0 },
  talking:  { amp: 0.09, speed: 0.3,  spin: 0.05 },   // only while his voice plays; loudness adds waves on top
};
let mood = MOODS.idle;
let kick = 0;   // extra wave height from incoming text, fades out quickly
let voice = 0;  // how loud Jarvis is speaking right now (0..1), smoothed

export function setMood(name) { mood = MOODS[name] ?? MOODS.idle; }
export function pulse(strength = 1) { kick = Math.min(kick + 0.02 + strength * 0.003, 0.12); }
// Called by voice.js every frame: louder voice = taller waves, so the sphere moves as he talks.
export function setVoiceLevel(level) { voice += (level - voice) * 0.35; }

// --- Resize with the window ---
function resize() {
  const w = canvas.clientWidth, h = canvas.clientHeight;
  if (!w || !h) return;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
new ResizeObserver(resize).observe(canvas);
resize();

// --- Animation loop: ease toward the current mood every frame ---
const clock = new THREE.Clock();
let baseAmp = uniforms.uAmp.value;
let spinClock = 0;   // seconds since start, for the gentle tilt
function frame() {
  const dt = Math.min(clock.getDelta(), 0.1);
  const ease = 1 - Math.exp(-dt * 3);
  kick *= Math.exp(-dt * 4);
  baseAmp += (mood.amp + kick - baseAmp) * ease;
  uniforms.uAmp.value = baseAmp + voice * 0.16;   // the voice adds on top right away, no lag
  uniforms.uSpeed.value += (mood.speed - uniforms.uSpeed.value) * ease;
  // The wave clock moves at the current speed. (Before, time x speed jumped ahead whenever
  // the speed changed, which made the sphere race for a moment: that was the "fast" glitch.)
  uniforms.uTime.value += dt * uniforms.uSpeed.value;
  if (mood.spin) spinClock += dt;
  dots.rotation.y += dt * mood.spin;
  if (mood.spin) dots.rotation.x = Math.sin(spinClock * 0.1) * 0.15;
  renderer.render(scene, camera);
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
```

### `web/files.js`

```javascript
// The "+" button: attach files to your next message.
// Each file is sent to the server (/api/extract), which reads its text. The file shows as a
// small "chip" above the typing box; its text goes to Jarvis with your next message.
import { toast } from "./toast.js";

const plus = document.getElementById("plus");
const menu = document.getElementById("plus-menu");
const picker = document.getElementById("file-picker");
const chips = document.getElementById("chips");

let attached = [];   // [{ name, text }] waiting to be sent with the next message

// --- The dropdown ---
plus.onclick = (e) => { e.stopPropagation(); menu.hidden = !menu.hidden; };
document.addEventListener("click", () => { menu.hidden = true; });
document.getElementById("add-files").onclick = () => { menu.hidden = true; picker.click(); };
document.addEventListener("keydown", (e) => {   // Ctrl+U opens the file picker
  if (e.ctrlKey && e.key.toLowerCase() === "u") { e.preventDefault(); picker.click(); }
});

picker.onchange = async () => {
  for (const file of picker.files) await addFile(file);
  picker.value = "";   // so picking the same file again still works
};

async function addFile(file) {
  const chip = makeChip(file.name);
  try {
    const r = await fetch("/api/extract", {
      method: "POST",
      headers: { "X-Filename": encodeURIComponent(file.name) },
      body: file,
    });
    if (!r.ok) throw new Error(await r.text());
    const info = await r.json();
    if (info.kind === "text") {
      const item = { name: info.name, text: info.text };
      attached.push(item);
      chip.querySelector("button").onclick = () => { attached = attached.filter((a) => a !== item); chip.remove(); };
      if (info.cut) toast(`${info.name}: ${info.note}`);
    } else {
      chip.classList.add("warn");   // shown, but Jarvis can't read it yet
      toast(`${info.name}: ${info.note}`, 5);
    }
  } catch (e) {
    chip.remove();
    toast(`Could not attach ${file.name}: ${e.message}`, 5);
  }
}

function makeChip(name) {
  const chip = document.createElement("div");
  chip.className = "chip";
  const label = document.createElement("span");
  label.textContent = "📄 " + name;
  label.title = name;
  const x = document.createElement("button");
  x.type = "button";
  x.textContent = "✕";
  x.title = "Remove";
  x.onclick = () => chip.remove();
  chip.append(label, x);
  chips.appendChild(chip);
  return chip;
}

// --- Used by chat.js ---
export function hasFiles() { return attached.length > 0; }

// Hand over the attached files for this message, and empty the list.
export function takeFiles() {
  const out = attached;
  attached = [];
  chips.innerHTML = "";
  return out;
}
```

### `web/memory.js`

```javascript
// Jarvis's notebook in the window:
//  - after each reply, ask the server if there is something to learn (shows "Learned: ..." when there is)
//  - a "Teach" button under each reply, to type the right answer yourself
//  - the Memory panel (button at the bottom of the sidebar): see, add and delete lessons and facts
import { toast } from "./toast.js";

const panel = document.getElementById("memory-panel");
const lists = { lessons: document.getElementById("mem-lessons"), about_me: document.getElementById("mem-facts") };

async function api(path, opts = {}) {
  const r = await fetch(path, { headers: { "Content-Type": "application/json" }, ...opts });
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

// --- Learning on its own, after each reply ---
export async function afterReply(userText, before) {
  try {
    const { saved } = await api("/api/learn", {
      method: "POST", body: JSON.stringify({ user_text: userText, before }),
    });
    for (const item of saved) toast(`Learned: ${item.text}`, 5);
    if (saved.length && !panel.hidden) refresh();
  } catch { /* learning is a bonus: ignore problems */ }
}

// --- "Teach" under a reply: type what he should have said ---
export function addTeachButton(bubble, userText) {
  const btn = document.createElement("button");
  btn.className = "teach";
  btn.type = "button";
  btn.textContent = "Teach";
  btn.title = "Tell Jarvis what he should have said";
  btn.onclick = () => {
    btn.remove();
    const form = document.createElement("form");
    form.className = "teach-form";
    const box = document.createElement("input");
    box.placeholder = "What should he have said?";
    box.dir = "auto";
    const save = document.createElement("button");
    save.textContent = "Save";
    form.append(box, save);
    bubble.after(form);
    box.focus();
    form.onsubmit = async (e) => {
      e.preventDefault();
      const better = box.value.trim();
      if (!better) return form.remove();
      const text = `When the owner says something like "${userText.slice(0, 80)}", reply like: ${better}`;
      try {
        await api("/api/memory", { method: "POST", body: JSON.stringify({ kind: "lessons", text }) });
        toast("Learned. He'll use this from now on.");
      } catch (err) { toast(`Not saved: ${err.message}`); }
      form.remove();
    };
  };
  bubble.appendChild(btn);
}

// --- The Memory panel ---
document.getElementById("memory-btn").onclick = () => { panel.hidden = false; refresh(); };
document.getElementById("mem-close").onclick = () => { panel.hidden = true; };
panel.onclick = (e) => { if (e.target === panel) panel.hidden = true; };   // click outside closes it

document.getElementById("mem-add").onsubmit = async (e) => {
  e.preventDefault();
  const box = document.getElementById("mem-text");
  const kind = document.getElementById("mem-kind").value;
  if (!box.value.trim()) return;
  try {
    await api("/api/memory", { method: "POST", body: JSON.stringify({ kind, text: box.value }) });
    box.value = "";
    refresh();
  } catch (err) { toast(`Not saved: ${err.message}`); }
};

async function refresh() {
  const data = await api("/api/memory");
  for (const [kind, ul] of Object.entries(lists)) {
    ul.innerHTML = "";
    if (!data[kind].length) ul.innerHTML = '<li class="none">Nothing yet.</li>';
    for (const item of data[kind]) {
      const li = document.createElement("li");
      const span = document.createElement("span");
      span.textContent = item.text;
      span.dir = "auto";
      const del = document.createElement("button");
      del.textContent = "✕";
      del.title = "Forget this";
      del.onclick = async () => { await api(`/api/memory/${item.id}`, { method: "DELETE" }); refresh(); };
      li.append(span, del);
      ul.appendChild(li);
    }
  }
}
```

### `web/mic.js`

```javascript
// The microphone buttons. Not working yet: they need Whisper (speech-to-text), a later download.
// Everything about the microphone lives here, so Whisper can be plugged in later in one place.
//   - Mic button        = dictation: you talk, your words appear in the typing box.
//   - Waveform button   = voice conversation: you talk, he answers out loud, like a phone call.
import { toast } from "./toast.js";

const SOON = "Coming next: needs the Whisper download.";

export const micReady = false;   // becomes true once Whisper is installed

// Later: record from the microphone, send it to the server, put the words in the box.
export function startDictation() {
  toast(`Dictation. ${SOON}`);
}

// Later: listen, send what you said, speak the answer, listen again...
export function startVoiceConversation() {
  toast(`Voice conversation. ${SOON}`);
}

for (const id of ["mic", "voice-mode"]) {
  document.getElementById(id).classList.toggle("soon", !micReady);
}
document.getElementById("mic").onclick = startDictation;
document.getElementById("voice-mode").onclick = startVoiceConversation;
```

### `web/toast.js`

```javascript
// A small message that pops up at the bottom for a few seconds.
const box = document.getElementById("toast");
let timer = null;

export function toast(text, seconds = 3.5) {
  box.textContent = text;
  box.hidden = false;
  clearTimeout(timer);
  timer = setTimeout(() => { box.hidden = true; }, seconds * 1000);
}
```

### `tests/test_fixes.py`

```python
r"""Quick checks that need no brain and no internet. Run:  .venv\Scripts\python -m pytest tests  (or python tests\test_fixes.py)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from jarvis import brain, language, persona, voice  # noqa: E402


def test_language():
    d = language.detect
    assert d("what time is it ?") == "english"
    assert d("kifak 3am tefham 3laye") == "arabizi"
    assert d("fik t2elle shu ya3ne AI?") == "arabizi"
    assert d("can you explain el photosynthesis bi kelmten?") == "mixed"
    assert d("كيفك شو عم تعمل") == "arabic"
    assert d("convert 72f to celcius") == "english"
    assert d("wake me at 3am") == "english"
    assert d("I have an rtx3050 and 16gb ram") == "english"
    # requests
    assert language.asked_for("speak to me only arabizi") == "arabizi"
    assert language.asked_for("cant you speak arabic why didnt the voice come ?") is None
    assert language.asked_for("stop fucking speaking arabizi your speaking wrong") == "english"
    # whole chats
    r = language.reply_language
    assert r(["hii jarvis", "what ?"]) == "english"
    assert r(["kifak 3am tefham", "ok"]) == "arabizi"
    assert r(["speak to me only arabizi", "what is the token error about?"]) == "arabizi"
    assert r(["speak to me only arabizi", "stop speaking arabizi", "what time is it"]) == "english"


def test_word_list_only_in_arabizi_chats():
    english = persona.build_system_prompt([{"role": "user", "content": "what time is it?"}])
    assert "2edros" not in english and "tari2a" not in english
    assert "Reply ONLY in English" in english
    arabizi = persona.build_system_prompt([{"role": "user", "content": "kifak 3am tefham 3laye"}])
    assert "2edros" in arabizi and "clear, simple English" in arabizi


def test_spoken_text():
    c = voice.clean
    assert c("03:00 AM, Thursday, 17th Dec 2026.") == "3 AM, Thursday, 17th December 2026."
    assert c("Thursday 17 December 2026, 03:00 (03:00 AM), time zone EET (UTC+0200)") == "Thursday 17 December 2026, 3 AM (3 AM)"
    assert c("DEC 17, MON") == "December 17, Monday"
    assert c("15:30 on Fri") == "3:30 PM on Fri"   # "Fri" alone (no comma or date after) stays
    assert c("72°F = 22.2°C.") == "72 degrees Fahrenheit equals 22.2 degrees Celsius."
    assert c("the sun is hot") == "the sun is hot"
    assert c("wake me at 3am") == "wake me at 3 AM"
    assert c("akid, 3am efham 3lek") == "akid, aam efham alek"
    assert c("shu a7san tari2a") == "shu ahsan tari'a"


def test_written_tool_call_is_caught():
    p = brain._parse_text_call
    assert p('calculate("((72 - 32) * 5/9)")  \n→ 22.2°C') == ("calculate", {"expression": "((72 - 32) * 5/9)"})
    assert p('convert_units(72, "F", "C")\n') == ("convert_units", {"value": "72", "from_unit": "F", "to_unit": "C"})
    assert p("get_time()") == ("get_time", {})
    assert p("Sure, 72 F is 22 C") is None
    assert brain._maybe_text_call("calcu") and not brain._maybe_text_call("The answer")


def test_spoken_version_needed():
    n = brain.needs_spoken_version
    assert n("72°F = 22.2°C.") and n("Steps:\n1. Open it\n2. Close it")
    assert not n("Hey fruk, what's up?") and not n("It's 3:00 AM on Thursday, the 17th of December 2026.", "what time is it", "clock")
    assert n("391", "what is 17 times 23?") and n("72 °F is about 22.2 °C.", "convert 72f to celcius")


def test_history_fits():
    hist = [{"role": "user", "content": "x" * 9000}, {"role": "assistant", "content": "ok"},
            {"role": "user", "content": "y" * 9000}]
    kept = brain._fit_history(hist, 4000)
    assert kept == hist[-2:]   # the oldest big one is dropped


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok ", name)
    print("all good")
```

### `tests/live_check.py`

```python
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
```

### `docs/v1-plan.md`

````markdown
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
````

### `PROGRESS_LOG.md`

```markdown
# Progress log

Newest entries at the top. One entry per step: what was done, and what comes next.

## 2026-12-17: Built-in tools (clock, calculator, units, save file) (no downloads)

- New `jarvis/tools.py`: 4 tools the brain can call (Ollama tool calling), each a plain function + a short description for the brain. `run_tool(name, args)` never crashes (problems come back as "Error: ...").
  - `get_time`: the laptop's own date, weekday and time.
  - `calculate`: safe math (reads the math with Python's `ast`, never runs text as code); + - * / // % **, brackets, "17.5%", sqrt/sin/cos/log/pi/e/round/abs...; huge powers are refused.
  - `convert_units`: length, mass, volume, speed, time, data sizes (KB/MB/GB/TB = 1000-based, KiB/MiB/GiB/TiB = 1024-based, and it says which), temperature C/F/K. Clear error for mismatched units.
  - `save_file`: writes text files ONLY into the new `outputs/` folder (in `.gitignore`). Cleans the name (no folders, no ".."), text types only, never overwrites (adds -2, -3), max 1 MB.
- `jarvis/brain.py`: sends the tools with every message and keeps streaming. If the brain asks for a tool, it is run and the answer goes back to the brain (max 3 rounds). Old "[used: ...]" notes are hidden from the brain.
- `jarvis/server.py`: tool use travels in the stream as a hidden marker; the chat saves only "[used: calculator]" (or the file path) before the reply. New `POST /api/open-outputs` opens the outputs folder (this laptop and Jarvis's own page only; a request from another website gets 403).
- Window (`web/chat.js`, `style.css`): small grey chips above the reply ("🛠 calculator", "🕒 clock", "📏 units", "💾 saved outputs\router-config.txt" + "Open folder"). Markers are taken out before the text reaches the voice. Old chats show their chips again.
- `jarvis/persona.py`: lists the tools and when to use them ("creating files" moved from "coming later" to "can do now").
- Speed of normal chats (no tool), "what is the capital of Japan?", first word: before 0.43-0.45 s, after 0.45-0.51 s (the very first message after the change: 2.8 s, once).
- Test round (through the server): "what time is it?" -> clock, "It's 02:53 AM on Thursday, 17th December 2026", 2.8 s; "17.5% of 2340 plus 19^3" -> calculator, "7268.5", 3.0 s; "72 F to C" -> units, "22.2°C", 3.1 s; "MB in 3.5 GB" -> units, "3,500 MB", 3.0 s; Cisco router config -> saved `outputs\router-config.txt`, 18 s (he writes the whole file before saying anything); capital of Japan -> no tool, "Tokyo", 0.8 s. All pass. Page loaded with no errors and showed the chips. Test chats and the test file were deleted; nothing left running.
- Weak spot: the router config itself was poor (switch commands on a router, no proper sub-interfaces). The tool works; the 4B brain's networking knowledge is the limit.
- **Next:** fruk tries the tools in the window (click "Open folder" once); then downloads on home Wi-Fi.

## 2026-12-17: Smarter instructions + learning notebook (no downloads)

- `jarvis/persona.py`: the true list of what he can do now and what comes later; never just "I can't" (do the best version now); never repeat the message back; keep a language the owner asks for; a Lebanese Arabizi word list; example for "fik t2elle shu ya3ne AI?".
- New `jarvis/memory.py` + `data/memory.json`: "lessons" (corrections) and "about_me" (facts). Added to his instructions every chat (max 60). Lessons are only shown when they fit the chat (an Arabizi lesson only in Arabizi chats), because the 4B brain copies any phrase it sees into every reply.
- Learning: after each reply the window calls `/api/learn`; if the message looks like a correction or a personal fact, the brain writes one short line and it is saved ("Learned: ..." pops up). Duplicates are skipped.
- Window (`web/memory.js`): a "Teach" link under each new reply (type what he should have said), and a "Memory" button at the bottom of the sidebar (see, add, delete lessons and facts). API: GET/POST/DELETE `/api/memory`.
- Tests (fresh chats): "what can you do?" -> true list; "how do I make 2ahwe?" -> knows it's coffee, gives steps; "make me a full packet tracer project" -> now actually writes a project instead of "I can't"; "my name is fruk and I study networking" -> saved 2 facts; new chat "what do you know about me?" -> "You're fruk, you study networking"; "no its akid kif fiye se3dak" -> lesson saved, used in a new Arabizi chat. Still weak: Arabizi questions ("fik t2elle shu ya3ne AI?", "kifak? 3am tefham 3laye?") get broken Arabizi; the 4B brain is the limit.
- Kept in memory: lesson about "akid, kif fiye se3dak?", facts "name is fruk", "studies networking".
- **Next:** downloads on home Wi-Fi (Whisper; a bigger/uncensored brain), online "ask GPT/Claude/Gemini" toggle idea.

## 2026-12-17: New input bar, attach files, faster replies, speaks while writing

- fruk asked: talk while writing, answer faster, a microphone option, and a "+" to add files (like Claude's input bar).
- **Speaks while writing again** (`web/voice.js`): each sentence is sent to the voice as soon as it is written (also long clauses ending in , ; :). The Chat/Talk switch is gone; a speaker on/off button sits top right of the sphere (remembered). Sphere stays calm.
- **Faster:** when Jarvis starts, the server loads the brain (Ollama) and the voice in the background (`brain.warm_up`, `voice.warm_up`), and `keep_alive = "30m"` (config.toml) keeps the brain loaded 30 min after the last message instead of Ollama's 5.
  - Brain, first word: 11.4 s when the model was unloaded (before) vs 0.5-1.9 s now (loaded at start).
  - Voice, first sentence: about 6 s when not loaded (before) vs 2.1-2.7 s now.
  - In the window: first word 1.8 s; first sentence's sound ready about 5.5 s after sending (the voice is slower while the brain is still writing, they share the computer).
- **New input bar** (`index.html`, `style.css`): "+" on the left; waveform (voice conversation), microphone (dictation) and round send button on the right. Mic and waveform only show "Coming next: needs the Whisper download" for now; they live in `web/mic.js`, ready for Whisper.
- **Attach files** (`web/files.js`, `jarvis/files.py`, `/api/extract`): "+" > "Add files or photos" or Ctrl+U. Text/code files and PDFs (via `pypdf` 7.4.0, installed) are read; their text goes to the brain with the next message (max 12,000 characters, cut with a note). Photos show a chip but need the vision brain later. Only "[attached: name]" is saved in the chat, not the file.
- Test: a note.txt "code word" was read back right ("PINEAPPLE-42"); a hand-made PDF's text was read; the window showed the menu, chips, toast and speaker toggle with no errors.
- **Next:** Whisper for the microphone; then the learning/memory steps.

## 2026-12-17: Speak after writing + Chat / Talk modes

- fruk's notes: the voice is nice, but he should finish writing first and then speak; and there should be two options, chatting and talking.
- `web/voice.js`: while he writes, the reply is only collected. When the writing is done, it is cut into sentences, all are sent to `/api/speak` at once, and played in order (speech starts about 1-2 s after the text is done).
- The 🔊 button is replaced by a **Chat / Talk** switch above the typing box (`index.html`, `style.css`). Chat = text only. Talk = writes, then speaks. Saved in the window, default Talk. Switching to Chat stops him at once. A new message or New chat also stops him. Named `mode = "chat" | "talk"` so the microphone can join Talk mode later.
- Calmer sphere (fruk: it moved way too fast while answering): `chat.js` no longer kicks the waves for every piece of text, and the "thinking" mood in `sphere.js` now uses the same gentle motion as "talking" (speed 0.6, spin 0.12 instead of 0.9 / 0.25). While he speaks, the extra movement comes only from his actual voice loudness. Chat mode writing looks calm too. Idle unchanged.
- Looser persona (`jarvis/persona.py`): talks casually like a close friend, may swear and use slang, no lecturing or unasked-for warnings, doesn't refuse over rude wording. Test: "yo jarvis, curse at me a bit, tell me my code is shit" -> "akid, bro, your code's not shit... you got potential, just need to stop overthinking... what's the code?" (5.4 s). Normal questions unchanged ("Tokyo.", 1.0 s).
- Test: `/api/speak` still returns a WAV (2.1 s). Page loaded in a browser with no errors; the switch works and is remembered; sentence cutting keeps "3.14" whole.
- **Next:** fruk tries Talk mode in the window; later, the microphone for Talk mode.

## 2026-12-17: Jarvis speaks (Kokoro voice "George")

- Installed `kokoro-onnx` 0.6.1 in `.venv` (with onnxruntime, numpy, phonemizer, espeakng-loader; about 41 MB). No torch, no GPU: the voice runs on the CPU, so the GPU stays free for the brain.
- Downloaded into `models/` (not in git): `kokoro-v1.0.int8.onnx` (92 MB) and `voices-v1.0.bin` (28 MB). About 162 MB downloaded in total.
- `config.toml`: new `[voice]` section (voice `bm_george`, British `en-gb`, speed 0.92, echo 0.15).
- New `jarvis/voice.py`: turns text into a WAV. Skips emojis, markdown symbols and links; stays silent for Arabic text (George only speaks English).
- `jarvis/server.py`: `GET /api/voice` (is the voice on, echo strength) and `POST /api/speak` (one sentence -> WAV).
- New `web/voice.js`: speaks the reply sentence by sentence while it streams in, with a small "AI" echo. The sphere's waves follow how loud he is (`setVoiceLevel` in `sphere.js`). New 🔊/🔇 button next to Send (remembered). Muting, sending a new message or New chat stops him at once.
- Test: "Good evening, sir. All systems are online and ready." -> 3.9 s of audio, made in 6.0 s the first time (model loading) and 1.3 s after that. Through the server: WAV back in 2.7 s (first call). Saved as `data/voice_test.wav`.
- **Turn the voice off:** in `config.toml` set `enabled = false` under `[voice]` (or just click 🔊 in the window). No echo: `echo = 0`.
- **Next:** fruk tries it in the window and says if the speed/echo feel right.

## 2026-12-17: Polish (no emojis, Start menu shortcut)

- `jarvis/brain.py`: removes emojis from every reply piece before it is sent (the model ignored "no emojis").
- `jarvis/persona.py`: "akid"/"tekram" only for Arabizi messages, and not every time.
- Start menu shortcut `Jarvis` (in `%APPDATA%\Microsoft\Windows\Start Menu\Programs\Jarvis.lnk`): runs `.venv\Scripts\pythonw.exe -m jarvis.main` in this folder, so no black console window. Default Python icon: Pillow is not installed, so no custom icon yet.
- README: updated "Folder layout" and added "How to start Jarvis".
- Test: "kifak? 3am tefham 3laye?" -> "Akid! Yes, I understand you well. What can I do for you?" (2.9 s); "what is the capital of Japan?" -> "Tokyo" (2.0 s, no "Akid" anymore). No emojis in either. The Start menu shortcut opened the Jarvis window.
- Custom dot-sphere icon added. `tools/make_icon.py` draws `jarvis.ico` in plain Python (64, 32 and 16 px). Used by the Start menu shortcut and the window (`webview.start(icon=...)` in `main.py`).
- **Next:** the next build step.

## 2026-12-16: Step 5 persona (language matching)

- New `SYSTEM_PROMPT` in `jarvis/persona.py`: no emojis, a strict "reply in the user's language/style" rule, and 3 Arabizi example replies.
- Test (qwen3:4b-instruct, each message in a fresh chat, 2-5 s per reply):
  - Language/style right: 7 of 8 (only "7ke ma3e shway, 2albe ma3e" failed: it just repeated the message). No Arabizi message got an English reply.
  - Useful and correct: 3 of 8 ("kifak?" greeting, Tokyo, 15% of 80 = 12). The other Arabizi answers copy lines from the examples or are gibberish. The Arabic-script answer is gibberish and still had an emoji.
- The "Reminder" line was not tried: it was only planned for replies coming back in English, which did not happen.
- Result: **style pass, content fail.** A 4B model can write in Arabizi but can't really think in it.
- Switched to option 1 (for now): Jarvis always replies in English, maybe with a word like "akid". The Arabizi prompt is kept unused as `ARABIZI_STYLE_PROMPT` in `persona.py`.
- Re-test, same 8 messages (2-5 s each): understood and answered well: 4 of 8 (kifak?, Tokyo, كيفك, 15% of 80 = 12). Not understood: the study question, the 2ahwe question, "7ke ma3e shway". Misread "shu ya3ne AI?" as "are you an AI?". Still adds emojis sometimes and puts "Akid!" on almost every reply, even English ones.
- Final result: **English replies are clean, but the model only understands simple Arabizi.**
- Full Arabizi replies (and better Arabizi understanding) wait for a bigger or fine-tuned model.
- **Next:** fruk decides in the morning: keep this, or try a bigger model on Wi-Fi.

## 2026-12-16: Switched to qwen3:4b-instruct

- Finished downloading qwen3:4b-instruct (2.5 GB) on the phone hotspot: about 1.42 GB of hotspot data used tonight in total (200 MB earlier + about 1.22 GB for this download). Stayed under the 2 GB cap.
- `config.toml`: model = "qwen3:4b-instruct" (think = false kept).
- Test through the server (same calls as `try_chat.py`), first word / total:
  - "hi, who are you?": 1.8 s / 3.4 s. Answers as Jarvis, offline assistant.
  - "kifak? 3am tefham 3laye?": 1.7 s / 3.3 s. Understood it, but repeated the question back and answered in English, not Arabizi.
  - "what is 17 times 23?": 1.9 s / 2.8 s. 391, correct.
- No thinking text in answers anymore. Replies went from 9-295 s (qwen3:4b) to about 3 s. Answers use emojis.
- **Next:** improve the Arabizi reply (persona prompt), decide on emojis, then icon + Start menu shortcut.

## 2026-12-16: Steps 3-4 built (app window + sphere)

- Added the Jarvis app window: `jarvis/main.py` now opens its own desktop window (pywebview), plus `web/` (index.html, style.css, chat.js, sphere.js) and Three.js 0.187.0 in `web/vendor/` (checked against its official checksum).
- Model in use: qwen3:4b (qwen3:4b-instruct still downloading, about 54% at 00:30).
- Test: the window opens with the animated dot sphere, no console errors; New chat and reopening a past chat work. Answers: "hi, who are you?" 18 s to first word / 34 s total; Arabizi 1 s / 295 s (weak answer); 17x23 1 s / 9 s (391, correct). qwen3:4b still shows its thinking in every answer.
- Screenshot: `docs/screenshots/v1-window.png`.
- **Next:** Arabizi persona test, icon + Start menu shortcut.

## 2026-12-16: Step 2 done (brain + server)

- Added `config.toml`, `run_jarvis.bat`, `try_chat.py` and the `jarvis/` code (config, persona, brain, chats, server, main).
- Test: server and saved chats work (first word ~1-3 s), but qwen3:4b ignores `think = false`, so its thinking shows inside every answer (17 s, 206 s, 15 s per reply; 17x23 = 391 correct; Arabizi answer weak).
- Needs a decision: set `think = true` (thinking hidden, cleaner) or switch to a non-thinking model.
- **Next:** fix the thinking issue, then step 3 (chat window).

## 2026-12-16: Phase 2 planned (v1 chat window + sphere)

- Python 3.12 and Ollama installed; qwen3:4b downloaded and tested.
- Wrote the v1 plan: `docs/v1-plan.md` (FastAPI server, pywebview window, Three.js dot sphere, qwen3:4b with thinking off).
- No code yet.

**Next:** fruk answers the 3 questions in the plan, then step 1 (make `.venv`, install fastapi, uvicorn, httpx, pywebview).

## 2026-12-15: Project set up

- Made the project folder on the Desktop: `jarvis project`.
- Added README.md, this log, and the build plan PDF in `docs/`.
- Turned the folder into a git repo (git keeps the history of every change).
- Backup: private GitHub repo `faroukberjawi/jarvis`.
- Nothing installed yet. No app code yet.

**Next:** Phase 1 setup. Install the basic tools (Python, Ollama) after OK, then the first offline typed chat with the sphere.
```
