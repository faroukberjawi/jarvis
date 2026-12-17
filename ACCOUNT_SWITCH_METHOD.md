# How to handle switching Claude accounts

For Claude in another project. Method only.

## 1. The rule

- Check usage with `mcp__ccd_session_mgmt__get_usage`. It is usually deferred: load it first with ToolSearch, `select:mcp__ccd_session_mgmt__get_usage`. It exists in the desktop app's Code tab, not in a normal claude.ai chat.
- When: after each big step, before anything costly (long test runs, big builds), about every 10 tool calls in long stretches, and first thing after a context summary.
- At 80% (5-hour or weekly): tell me the number.
- At 90% (5-hour OR weekly): stop. Finish only the step needed to leave nothing half done, save everything without being asked, then tell me.
- If a task would cross 90%, say so before starting it.
- What to say (in substance, no fixed wording): the number, that everything is saved, where you stopped, "switch to your second account", and the message to paste (section 4).

## 2. What to save

All in the project folder, except memory.

**README.md** (source of truth). Top box, then the rules:

```markdown
## Your to-dos (only I can do these; Claude reads this first)
- [ ] ...
**NEXT CHAT STARTS WITH (saved DATE, which chat; read this FIRST):** what is done, what is not, the exact next step.
## How we work
1. numbered standing rules
```

**HANDOFF.md** (written for Claude on the other account):

```markdown
# HANDOFF: read this first
Updated DATE
## 0. What to do in your very first reply
## 1. Who the user is
## 2. How the user thinks and talks
## 3. Non-negotiable working rules
## 4. Tools and setup
## 5. What has been built
## 6. Where we stopped and what's next   (newest block on top)
## 7. Files in this folder
## 8. The feel to keep
# Appendix A: every memory file, word for word
```

**PROGRESS_LOG.md**: dated entries: what was done, how, what's next, exactly where it stopped.

**Memory** (`C:\Users\<you>\.claude\projects\<folder-path-with-dashes>\memory\`): one file per fact with `name`, `description`, `type` at the top, plus a one-line index in `MEMORY.md`.

**Chat exports**: a script, `tools\export_chats.ps1`, reads the chat `.jsonl` files in `C:\Users\<you>\.claude\projects\<project>\` and writes `HANDOFF_CHATS_FULL.md` (my messages and your replies) and `HANDOFF_CHATS_YOUR_MESSAGES.md` (only mine). Its paths are hard-coded, so a copy needs them changed.

This project also saves its own extras (keeps code files matching the running app, updates an ideas document). Use your project's equivalent, such as a git commit, if I have allowed it.

## 3. When to update

- As you go: README to-dos, PROGRESS_LOG after finished work, memory as soon as I give a rule or preference.
- At 90% or when I say I'm switching: refresh all of it, including HANDOFF.md and the chat exports. Don't leave HANDOFF.md to be written from nothing at 90%.
- When the first account resets, the second saves the same way and work moves back.

## 4. The message for the second account

I found no fixed saved wording. Use this:

> Read HANDOFF.md first, then README.md (the top box and "How we work"). Check memory, then tell me where we stopped and continue from there.

Read order: whole HANDOFF.md, README top box and rules, memory (same PC and Windows user: the folder is already there, because it is stored on disk, not in the account; if empty, rebuild it from Appendix A). Don't read PROGRESS_LOG or the chat exports whole; search them when needed. If HANDOFF and README disagree, README wins.

## 5. What it depends on

Global `C:\Users\farou\.claude\CLAUDE.md` (applies to every project on this PC):

> "You CAN see my usage in the desktop app: the tool is `mcp__ccd_session_mgmt__get_usage`. It is often deferred [...] Never say you can't see usage before trying that."
> "When the 5-hour OR weekly limit reaches 90%, stop (finish only what is needed to leave nothing broken), save everything without being asked (files, progress notes, exactly where you stopped), then tell me to switch to my second account and give me the message to paste to continue."

This project's memory `weekly-90-account-switch`:

> "I stop and log everything from all chats into the project folder myself, without waiting to be asked [...] then tell the user to switch to their second Claude account, which continues from the files alone."

Also memory `stop-at-98-usage` (the name is old; the number is 90) and README rules 35 and 50. No skills or special settings are needed.

## 6. What went wrong before

- 2026-12-05: usage wasn't checked during a long build and test run, nor after a context summary. It hit 100% with no stop. Fix: the check times in section 1.
- The stop level changed over time (98, 97, then 90). Old names still say 98; 90 is current.
- 2026-12-17: another chat said it had no usage tool. It had not loaded the deferred tool, or it was a claude.ai Project, which can't have it. Fix: the line in global CLAUDE.md, and use the Code tab.

**Not sure about:** whether every step above was followed at every past switch, and whether the chat-export script works unchanged for another project (it needs its paths edited).
