"""Jarvis's speaking voice: turns text into speech with Kokoro (fully offline, on the CPU).

The model files live in models/ (see config.toml [voice]). They are loaded once,
the first time Jarvis speaks, so starting Jarvis stays fast.
"""
import io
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


def clean(text: str) -> str:
    """Remove the things that should not be read aloud."""
    text = URL.sub(" ", text)
    text = EMOJI.sub("", text)
    text = LIST_MARK.sub("", text)
    text = SYMBOLS.sub("", text)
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
