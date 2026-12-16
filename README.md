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
