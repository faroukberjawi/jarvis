"""Which language is the owner writing in? Jarvis answers in the same one.

English in -> English out. Arabic letters in -> Arabic out.
Arabizi (Lebanese Arabic in Latin letters, like "kifak 3am tefham 3laye") -> Arabizi out,
mixed with English the same way the owner mixed it.
If the owner asks for a language ("talk to me in arabizi"), that wins for the rest of the chat,
until he asks for another one.
"""
import re

ARABIC_LETTER = re.compile("[\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff\ufb50-\ufdff\ufe70-\ufeff]")
LATIN_WORD = re.compile(r"[A-Za-z0-9']+")
# A word with a number inside it, like 3am, t2elle, 7ke, mni7, se3dak (but not "3pm" or "mp3").
# Never two numbers in a row, so "72f", "16gb" and "rtx3050" don't count.
NUMBER_WORD = re.compile(r"^(?=.*[a-z])(?!.*\d\d)[a-z]*[235789][a-z0-9]*$", re.IGNORECASE)
TIME_OR_TECH = re.compile(r"^(\d+(st|nd|rd|th|k|m|g|gb|mb|kb|s|x|d|v|hz|px|p)|mp3|mp4|h264|i\d|rtx\d+|3d|2d)$",
                          re.IGNORECASE)
# Common Lebanese words written without numbers.
ARABIZI_WORDS = {
    "kifak", "kifik", "kif", "shu", "chou", "shou", "ya3ne", "yaane", "akid", "baddak", "badde", "baddi",
    "fik", "fiye", "fiyi", "halla", "hala", "mni7", "mnih", "eh", "la2", "yalla", "habibi", "habibti",
    "bas", "ana", "enta", "inta", "ente", "inte", "hayda", "hayde", "hek", "lesh", "leh", "wen", "wein",
    "ma", "mish", "msh", "kteer", "ktir", "shway", "shwaye", "tayeb", "tayyeb", "ahla", "marhaba",
    "sabah", "masa", "khalas", "walla", "wallah", "inshallah", "mashallah", "yislamo", "merci", "ktir",
    "bikoun", "baddo", "badda", "3am", "3ala", "ma3", "ma3e", "fiha", "fi", "w", "aw", "lal", "bel",
    "bi", "men", "min", "3an", "kamen", "kaman", "hon", "honik", "lyom", "bukra", "mbere7", "ya",
    "el", "l", "kelmten", "kelme", "3melle", "a3mel", "ta3mel", "zalame", "sahbe", "khaye", "kher", "shukran", "afwan", "tefham", "efham", "fhemt", "3laye",
}
# Words that are both English and Arabizi: they only count when other Arabizi is there too.
SHARED = {"3am", "2am", "5am", "7am", "8am", "9am", "3pm", "2pm", "5pm", "7pm", "8pm", "9pm", "ma", "fi", "w", "bi", "men", "min", "ya", "bas", "aw", "eh", "hon", "kif", "merci", "leh", "hala"}

ASK_LANGUAGE = re.compile(
    r"\b(talk|speak|reply|answer|respond|write|chat|explain|say|tell|7ke|e7ke)\b[^.?!\n]{0,30}?\b(?:in|bi|b)?\s*"
    r"(arabizi|arabic|3arabi|english|engliz[iy]?|inglizi)\b", re.IGNORECASE)
STOP_ASKING = re.compile(r"\b(stop|no more|don'?t|do not)\b[^.?!\n]{0,20}\b(arabizi|arabic)\b", re.IGNORECASE)

QUESTION = re.compile(r"\b(can|can'?t|cant|could|do|does|did|why|how|are|is|will|would)\b", re.IGNORECASE)

ENGLISH, ARABIC, ARABIZI, MIXED = "english", "arabic", "arabizi", "mixed"


def _arabizi_count(words: list[str]) -> tuple[int, int]:
    """(Arabizi words, all Latin words)."""
    strong = sum(1 for w in words if w.lower() not in SHARED and (
        (NUMBER_WORD.match(w) and not TIME_OR_TECH.match(w)) or w.lower() in ARABIZI_WORDS))
    shared = sum(1 for w in words if w.lower() in SHARED)
    return strong + (shared if strong else 0), len(words)


def detect(text: str) -> str | None:
    """The language of one message, or None if it is too short to tell ("ok", "?", "72f")."""
    text = re.sub(r"\n\n--- Attached file:.*", "", text, flags=re.DOTALL)   # files don't count
    arabic = len(ARABIC_LETTER.findall(text))
    words = LATIN_WORD.findall(text)
    latin = sum(len(w) for w in words)
    if arabic and arabic >= latin:
        return ARABIC
    arabizi, total = _arabizi_count(words)
    if arabizi == 0:
        return ENGLISH if sum(1 for w in words if w.isalpha()) >= 2 else None
    if arabizi / max(total, 1) >= 0.6:
        return ARABIZI
    return MIXED


def asked_for(text: str) -> str | None:
    """If the owner asked for a language in this message, which one."""
    if STOP_ASKING.search(text):
        return ENGLISH
    m = None
    for found in ASK_LANGUAGE.finditer(text):
        before = re.split(r"[.?!\n]", text[:found.start()])[-1]
        if QUESTION.search(before + found.group(0)) or text.rstrip().endswith("?"):
            continue          # "can't you speak arabic?" is a question, not a request
        m = found
    if not m:
        return None
    lang = m.group(2).lower()
    return ARABIZI if lang == "arabizi" else ARABIC if lang in ("arabic", "3arabi") else ENGLISH


def reply_language(user_messages: list[str]) -> str:
    """The language for Jarvis's next reply, from the owner's messages (oldest first)."""
    request = None
    for t in user_messages:          # the newest request wins
        request = asked_for(t) or request
    latest = user_messages[-1] if user_messages else ""
    if request and asked_for(latest) is None and detect(latest) in (ARABIC, ARABIZI, MIXED) and request == ENGLISH:
        request = None               # he said "english" earlier but now writes Arabic/Arabizi: mirror him
    if request:
        return request
    for t in reversed(user_messages):   # mirror his latest message; very short ones ("ok?") keep the last language
        lang = detect(t)
        if lang:
            return lang
    return ENGLISH


INSTRUCTION = {
    ENGLISH: "Reply ONLY in English. Do not use any Arabizi or Arabic words at all.",
    ARABIC: "Reply in Arabic script (Lebanese Arabic), the way your owner wrote. No Arabizi.",
    # The 4B brain writes broken Arabizi (tested 2026-12-17), so for now he answers in clear English with a
    # little Lebanese flavour. Full Arabizi replies come back with a bigger or trained brain.
    ARABIZI: "Your owner wrote in Lebanese Arabizi. Understand it, then reply in clear, simple English. "
             "You may start with ONE short Lebanese word like akid, yalla or eh if it fits. Never write long Arabizi sentences.",
    MIXED: "Your owner mixed English and Lebanese Arabizi. Reply in clear, simple English. "
           "You may use ONE short Lebanese word like akid, yalla or ya3ne if it fits. Never write long Arabizi sentences.",
}


def instruction(lang: str) -> str:
    return "Language for this reply: " + INSTRUCTION[lang]


def uses_arabizi(lang: str) -> bool:
    return lang in (ARABIZI, MIXED)
