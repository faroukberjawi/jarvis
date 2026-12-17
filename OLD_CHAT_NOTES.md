# Notes from the old Jarvis chat (only what HANDOFF.md may not cover)

Condensed on 2026-12-17 from the old chat's reply, pasted by fruk.

## Decisions and preferences
- Jarvis is a general "ask anything" assistant; study and apps are examples.
- Typing speed is 30 chars/sec; ask fruk if it feels off.
- Keep qwen3:4b-instruct installed when swapping brains (rollback).
- Online toggle (Claude for code, GPT for reasoning, Gemini for images): off by default, unprioritized. fruk accepts that local hardware can't match cloud models.
- Raised, not prioritized: cross-chat memory, a sandbox for small scripts, Arabic voice ar_JO Kareem.
- Tapping a decision-card button does not play a voice preview (fruk expected it to).
- At 90% usage: stop, save, switch to the second account. (The old chat said usage can't be checked; in Claude Code it can, with get_usage.)

## Open
- Keep or delete the test facts "name is fruk" / "studies networking"; clean the 3 duplicate "kif fiye se3dak" lessons.
- Next download: uncensored brain or mic (not chosen; HANDOFF recommends the brain).
- Jarvis should admit when unsure where a fact came from (not implemented).

## Don't repeat
- Piper voices: fruk disliked them (too robotic). Kokoro George is the choice.
- Never put the Arabizi word list in every prompt (the "2edros" bug).
- Prompting alone doesn't stop the refusals; swap the model.
- Context: 4096 default, 8192 only for big files.

## Machine and network
- "App Control for Business: Enforced" seen in System Info; check it if an install fails oddly.
- Pi 4 boots from an M.2 SSD in a USB case; needs the 3 A supply and a powered hub.
- Frequent power cuts (UPS): design for auto-restart. Stop tests at 20% battery.
- Phone hotspot only with fruk's one-time OK.

## After HANDOFF.md
- Commit b55ce61 "Fix language, voice and sphere bugs; add typing effect and handoff doc" (14 files) was pushed, per the old chat. Not verified here.

## Only in the old chat
- chat-review-fixes.md (review of all 26 saved Jarvis chats): NOT in the project folder. Download it before deleting that chat.

## Download menu (approve one at a time)
1 uncensored brain 2.5GB, 2 Whisper 1.6GB, 3 vision 3GB, 4 custom tools (none), 5 browser control 150MB, 6 web search 100MB, 7 file search 300MB, 8 offline Wikipedia 5-50GB, 9 bigger brain 9GB, 10 train on corrections (none).
