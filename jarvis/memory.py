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
    qa, qb = re.findall(r"""["']([^"']+)["']""", a), re.findall(r"""["']([^"']+)["']""", b)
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
        out += ("\n\nWhat you know about your owner (only if he asks how you know one of THESE facts, say: "
                "\"from my notebook, you told me that\"):\n") + "\n".join(f"- {f}" for f in facts)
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
