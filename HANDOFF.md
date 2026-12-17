# HANDOFF: read this first
Updated 2026-12-17. (The older handoff with a full code copy is in git commit 06dbaca.)

## 0. What to do in your very first reply
Read this file, then README.md (top box and "How we work") and memory. Don't read PROGRESS_LOG.md or the chat exports whole; search them. If this and README disagree, README wins. Check usage. Say where we stopped and what is waiting on fruk.

## 1. Who the user is
fruk (GitHub faroukberjawi, private repo faroukberjawi/jarvis). Studies networking (saved during a test; still to be confirmed). Lives in Lebanon. Knows no git; uses GitHub Desktop.

## 2. How the user thinks and talks
English, Arabic and Lebanese Arabizi, short casual messages. Wants plain words and short click-by-click steps, and wants to understand what each part is made of.

## 3. Non-negotiable working rules
1. Ask before writing code, installing, downloading or changing files on the laptop or Pi; one step at a time.
2. Big downloads only on home Wi-Fi; stop at once on the iPhone hotspot and say how much data was used.
3. SETTINGS GATE: before each step say which model and effort it needs. If the current settings don't match (too weak or stronger than needed), say 'the settings aren't right, this step needs X, please change it' and do NOT start the step until fruk changes it.
4. Jarvis never flatly says "I can't"; he does the best version possible now.
5. Test what you can yourself; bring fruk only what needs his/her eyes, ears or judgment.
6. Offline upgrades first, then downloads one at a time.
7. For GPU rental, give which GPU, why, signup steps and cost unasked.
8. When a chat gets long (context past about 60%), save progress and tell fruk to open a new chat, with the exact message to paste.
9. Jarvis asks before anything that sends, buys or deletes; fruk does logins.
10. Remind fruk about uncommitted work. Check the laptop battery often (Get-CimInstance Win32_Battery). At 15% or lower on battery: stop, save, tell fruk to charge it, and wait.
11. Usage: see memory usage-limit-rule.

## 4. Tools and setup
HP Victus 15, Windows 11, i5-12450H, 16 GB RAM, RTX 3050 4 GB; Python 3.12, Ollama, .venv. Home internet 300-600 KB/s, power cuts. git is not on PATH: use the one inside %LOCALAPPDATA%\GitHubDesktop\app-*\resources\app\git\cmd. Pushing needs GitHub Desktop. Tests: tests\test_fixes.py, tests\live_check.py. Run: run_jarvis.bat.

## 5. What has been built
Window with chat and dot sphere; qwen3:4b-instruct brain; Kokoro voice "George"; input bar with file attach (mic is a stub); learning notebook; tools (clock, calculator, units, save file). Bug-fix batch: Arabizi understood but answered in English, voice explains, context 4096/8192, text typed out, sphere still unless speaking.

## 6. Where we stopped and what's next
**2026-12-17:** account switching set up. Waiting on fruk: test typing speed, voice and still sphere; yes/no to small fixes (better answers for "talk Arabizi better" and "generate an image"; say a fact came from the notebook; delete junk and duplicate lessons); keep or delete the two test facts; next download (uncensored brain huihui_ai/qwen3-abliterated:4b-instruct-2507-q4_K_M recommended, or Whisper).
Roadmap after that: vision brain, browser control, web search, offline Wikipedia, file search, bigger brain, agent loop, fine-tuning, wake word, Arabic voice, Pi body, optional online toggle.

## 7. Files in this folder
README.md, HANDOFF.md, PROGRESS_LOG.md, OLD_CHAT_NOTES.md, chat-review-fixes.md, ACCOUNT_SWITCH_METHOD.md, tools\export_chats.ps1, config.toml, jarvis\ (Python), web\ (window), tests\, docs\ (plans), data\ (private).

## 8. The feel to keep
Jarvis: casual like a close friend, swearing allowed, no unasked lectures, answers straight. Sphere: black background, blue to purple to pink.

# Appendix A: every memory file, word for word

## handoff-pointer.md
---
name: handoff-pointer
description: HANDOFF.md Part 1 has the fullest status and rules; newer than PROGRESS_LOG.md as of 2026-12-17
metadata:
  node_type: memory
  type: reference
  originSessionId: 29f86b48-d8c7-47cf-a9fb-316374ee5f1a
  modified: 2026-12-17T02:03:46.423Z
---

Read `HANDOFF.md` lines 1-118 (Part 1) as well as PROGRESS_LOG.md: it has fruk's full rules, the uncommitted bug-fix batch, pending small fixes and the roadmap. The rest of the file is a code copy; don't read it, read the real files.

## jarvis-project-rules.md
---
name: jarvis-project-rules
description: "Jarvis rules - private, no installs or code without fruk's OK, laptop first then Pi"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 29f86b48-d8c7-47cf-a9fb-316374ee5f1a
  modified: 2026-12-17T02:01:27.685Z
---

- Private project; secrets never go into the repo.
- Nothing gets installed and no code gets written without the user's OK first.
- Build on the laptop first, then move always-on parts to the Raspberry Pi.

**Why:** stated in README.md "Rules for this project"; the user asked to have their rules saved.
**How to apply:** propose, wait for the OK, then act. See [[usage-limit-rule]].

## MEMORY.md
- [Usage limit rule](usage-limit-rule.md) — tell at 80%, stop and save at 90%, switch accounts
- [Jarvis project rules](jarvis-project-rules.md) — private; OK before installs or code; laptop first
- [Handoff doc](handoff-pointer.md) — read HANDOFF.md Part 1 for true status

## usage-limit-rule.md
---
name: usage-limit-rule
description: "Check usage; tell at 80%, at 90% save all project files and switch accounts"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 29f86b48-d8c7-47cf-a9fb-316374ee5f1a
  modified: 2026-12-17T02:21:33.470Z
---

Check `mcp__ccd_session_mgmt__get_usage` (load via ToolSearch) after big steps, before costly work, every ~10 tool calls, and after a context summary. At 80% say the number. At 90% (5-hour or weekly) stop, refresh README.md (to-do box and "NEXT CHAT STARTS WITH"), HANDOFF.md section 0, PROGRESS_LOG.md and memory, then give the message: "Read HANDOFF.md first, then README.md (the top box and "How we work"). Check memory, then tell me where we stopped and continue from there." Warn before a task that would cross 90%.

**Why:** the user's global rule, using the method in ACCOUNT_SWITCH_METHOD.md from their Roblox project.
**How to apply:** update the files as you go, not only at 90%.

