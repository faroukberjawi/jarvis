# Jarvis

## Your to-dos (only I can do these; Claude reads this first)
- [ ] Close and reopen Jarvis; check typing speed, voice timing and the still sphere.
- [x] Small fixes done 2026-12-17.
- [x] Test facts kept (fruk's decision 2026-12-17).
- [ ] Pick the next download on home Wi-Fi: uncensored brain (recommended) or mic.
- [ ] Commit + Push in GitHub Desktop.

**NEXT CHAT STARTS WITH (saved 2026-12-17, Claude Code chat; read this FIRST):** done: tools, the bug-fix batch and old chat notes are committed and pushed (`06dbaca`). The account-switch files were added after that and are not committed. Not done: the to-dos above. The Roblox account-switch method is set up (ACCOUNT_SWITCH_METHOD.md, HANDOFF.md, `tools\export_chats.ps1`). Next step: get my answers to the to-dos.

## How we work
1. Check usage with `mcp__ccd_session_mgmt__get_usage`: after big steps, before costly work, about every 10 tool calls, and after a summary. At 80% tell me the number. At 90% (5-hour or weekly) stop, save all of this, and tell me to switch accounts with the message to paste.
2. Settings gate: before each step say which model + effort it needs; if mine don't match, tell me to change them and don't proceed until I do. Tell me to open a new chat when this one is long, and to charge the laptop at 15% battery. No installs, downloads or code without my OK. All other working rules: HANDOFF.md section 2.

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


