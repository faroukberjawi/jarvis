# Progress log

Newest entries at the top. One entry per step: what was done, and what comes next.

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
