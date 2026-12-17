# Jarvis chat review: things to fix

Reviewed all 26 saved chats (16 Dec 07:20 to 17 Dec 02:00). Nothing was changed.

## Already fixed
1. Thinking text showing in replies (old qwen3:4b), fixed by qwen3:4b-instruct.
2. Emojis in replies, now filtered out.
3. "Akid!" stuck on every reply, fixed in his instructions.
4. "Can you curse?" got "No, I never curse", fixed with the new casual personality.

## Still to fix
| # | Problem | Example | Fix |
|---|---|---|---|
| 5 | Ignores your corrections | "no its akid kif fiye se3dak" → "akid! How can I help you?" (3 times) | If you ask for a language he keeps it for the chat; saved "learned" list added to every chat |
| 6 | Claims abilities he doesn't have | Says he does reminders, files, emails, search | Give him the real list of what he can do; say "not yet" for the rest |
| 7 | Doesn't know common Lebanese words | "how do I make 2ahwe?" → "what does 2ahwe mean?" | Short word list in his instructions, plus learned list, bigger model later |
| 8 | Misreads questions | "fik t2elle shu ya3ne AI?" → "Yes, I'm an AI." | Same as 7, plus an example in his instructions |
| 9 | Bad Arabizi / Arabic when writing it | "2ahwe 2a7 3ala 2a7…", nonsense Arabic for كيفك | Bigger model or training on your Arabizi examples |
| 10 | Repeats your question back | "kifak? 3am tefham 3laye?" echoed back | Instruction: never repeat the user's message |
| 11 | Can't make files | "make me a packet tracer project" → "I can't create files" | "Save file" tool for configs and guides (not real .pkt files) |
| 12 | Knows nothing about you | "what do you know about me?" → nothing | Memory file about you (name, studies, preferences), with point 5 |
| 13 | Answers English when you write Arabizi | Mixed Arabizi question → English answer | Covered by 5a and 9 |

## Suggested order
1. Points 6, 7, 8, 10: instruction changes only, quick (Sonnet, medium effort).
2. Points 5 + 12: learning notebook and memory about you (Opus, high effort).
3. Point 11: save-file tool (Opus, high effort).
4. Bigger or trained model for real Arabizi.
