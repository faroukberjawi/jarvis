"""Jarvis's speaking voice: turns text into speech with Kokoro (fully offline, on the CPU).

The model files live in models/ (see config.toml [voice]). They are loaded once,
the first time Jarvis speaks, so starting Jarvis stays fast.
"""
import io
import json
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


def _load_pronunciations() -> dict:
    """pronunciations.json: how to SPELL a word so the voice says it right (router -> rowter)."""
    try:
        data = json.loads((ROOT / "pronunciations.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return {k.lower(): v for k, v in data.items() if not k.startswith("_") and isinstance(v, str)}


PRON_FILE = ROOT / "pronunciations.json"
PRONUNCIATIONS: dict = {}
_PRON = None
_pron_mtime = None


def _reload_pronunciations() -> None:
    """(Re)read pronunciations.json, but only when the file changed (so edits and new lessons apply at once)."""
    global PRONUNCIATIONS, _PRON, _pron_mtime
    try:
        mtime = PRON_FILE.stat().st_mtime
    except OSError:
        mtime = None
    if mtime == _pron_mtime and _PRON is not None:
        return
    _pron_mtime = mtime
    PRONUNCIATIONS = _load_pronunciations()
    _PRON = (re.compile(r"(?<![A-Za-z0-9'])(" + "|".join(re.escape(w) for w in sorted(PRONUNCIATIONS, key=len, reverse=True))
                        + r")(?![A-Za-z0-9'])", re.IGNORECASE) if PRONUNCIATIONS else False)


def fix_pronunciation(text: str) -> str:
    _reload_pronunciations()
    return _PRON.sub(lambda m: PRONUNCIATIONS[m.group(1).lower()], text) if _PRON else text


def add_pronunciation(word: str, spelled: str) -> str:
    """Teach the voice: say `word` like `spelled` (e.g. router -> rowter). Saved in pronunciations.json."""
    word, spelled = " ".join(str(word).lower().split()), " ".join(str(spelled).lower().split())
    if not re.fullmatch(r"[a-z0-9'’-]{1,30}", word):
        return "Error: give one word to fix (letters and numbers only)"
    if not re.fullmatch(r"[a-z' -]{1,40}", spelled):
        return "Error: write how it sounds using plain letters, like 'rowter'"
    try:
        data = json.loads(PRON_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        data = {}
    data[word] = spelled
    PRON_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    _reload_pronunciations()
    return f"Saved: I will say '{word}' like '{spelled}' from now on."


def say_nicely(text: str) -> str:
    """Make text sound like a person said it: full month and day names, simple times, words for symbols."""
    text = fix_pronunciation(text)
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
