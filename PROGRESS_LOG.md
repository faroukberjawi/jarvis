# Progress log

Newest entries at the top. One entry per step: what was done, and what comes next.

## 2026-12-17: Account-switch setup (docs only)

- Added the to-do box and "How we work" to README.md, section 0 to HANDOFF.md, and saved the rule to memory. Old chat notes committed and pushed (`06dbaca`). Stopped at 92% of the 5-hour limit.
- **Next:** fruk answers the README to-dos; commit + push these doc changes.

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

## 2026-12-17: Small offline fixes (no downloads)
- persona.py: says 'from my notebook' when asked how he knows a fact; better answers for 'talk Arabizi better' and 'generate an image' (image prompt + SVG offer).
- memory.py: duplicate check now also catches lessons with single quotes.
- data/memory.json: 3 duplicate/junk lessons removed (backup: data/memory.backup-2026-12-17.json). The two test facts were kept until fruk decides.
- test_fixes.py all good; live check of the 3 new answers looked right.

## 2026-12-17: Stop button, copy text, pronunciations
- Stop button (send arrow becomes a square; Esc too) stops writing and voice. Confirmed working by fruk.
- Text can be selected and copied (typing effect no longer rewrites the message). Confirmed working.
- pronunciations.json: how the voice says words (fruk -> frook, router -> rowter, networking terms). Confirmed by fruk: sounds right.
- Server sends no-cache for window files.


## 2026-12-17: Copy button, file search, pronunciation teaching, new brain
- Copy button on every message (shows on hover).
- New tool find_files: searches file names and text inside files in the folders in config.toml [search]. Read-only.
- New tool teach_pronunciation: 'say X like Y' is saved in pronunciations.json and applies at once.
- X button closes Jarvis fully (confirmed).
- Brain switched to huihui_ai/qwen3-abliterated:4b-instruct-2507-q4_K_M (old brain qwen3:4b-instruct still installed; change 'model' in config.toml to switch back). Cleaner on networking questions (subnets), speaks Arabic fine.
- Swearing is off by default; when fruk asks for it, brain.py adds a push so he really does it (both brains).
- Notebook source line only for owner facts; general questions answered without 'no real-time data'.
- Still imperfect: odd 'coming soon' wording on future-fact questions; long answers take 5-25 s.
