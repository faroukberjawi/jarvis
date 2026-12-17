r"""Quick checks that need no brain and no internet. Run:  .venv\Scripts\python -m pytest tests  (or python tests\test_fixes.py)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from jarvis import brain, language, persona, voice  # noqa: E402


def test_language():
    d = language.detect
    assert d("what time is it ?") == "english"
    assert d("kifak 3am tefham 3laye") == "arabizi"
    assert d("fik t2elle shu ya3ne AI?") == "arabizi"
    assert d("can you explain el photosynthesis bi kelmten?") == "mixed"
    assert d("كيفك شو عم تعمل") == "arabic"
    assert d("convert 72f to celcius") == "english"
    assert d("wake me at 3am") == "english"
    assert d("I have an rtx3050 and 16gb ram") == "english"
    # requests
    assert language.asked_for("speak to me only arabizi") == "arabizi"
    assert language.asked_for("cant you speak arabic why didnt the voice come ?") is None
    assert language.asked_for("stop fucking speaking arabizi your speaking wrong") == "english"
    # whole chats
    r = language.reply_language
    assert r(["hii jarvis", "what ?"]) == "english"
    assert r(["kifak 3am tefham", "ok"]) == "arabizi"
    assert r(["speak to me only arabizi", "what is the token error about?"]) == "arabizi"
    assert r(["speak to me only arabizi", "stop speaking arabizi", "what time is it"]) == "english"


def test_word_list_only_in_arabizi_chats():
    english = persona.build_system_prompt([{"role": "user", "content": "what time is it?"}])
    assert "2edros" not in english and "tari2a" not in english
    assert "Reply ONLY in English" in english
    arabizi = persona.build_system_prompt([{"role": "user", "content": "kifak 3am tefham 3laye"}])
    assert "2edros" in arabizi and "clear, simple English" in arabizi


def test_spoken_text():
    c = voice.clean
    assert c("03:00 AM, Thursday, 17th Dec 2026.") == "3 AM, Thursday, 17th December 2026."
    assert c("Thursday 17 December 2026, 03:00 (03:00 AM), time zone EET (UTC+0200)") == "Thursday 17 December 2026, 3 AM (3 AM)"
    assert c("DEC 17, MON") == "December 17, Monday"
    assert c("15:30 on Fri") == "3:30 PM on Fri"   # "Fri" alone (no comma or date after) stays
    assert c("72°F = 22.2°C.") == "72 degrees Fahrenheit equals 22.2 degrees Celsius."
    assert c("the sun is hot") == "the sun is hot"
    assert c("wake me at 3am") == "wake me at 3 AM"
    assert c("akid, 3am efham 3lek") == "akid, aam efham alek"
    assert c("shu a7san tari2a") == "shu ahsan tari'a"


def test_written_tool_call_is_caught():
    p = brain._parse_text_call
    assert p('calculate("((72 - 32) * 5/9)")  \n→ 22.2°C') == ("calculate", {"expression": "((72 - 32) * 5/9)"})
    assert p('convert_units(72, "F", "C")\n') == ("convert_units", {"value": "72", "from_unit": "F", "to_unit": "C"})
    assert p("get_time()") == ("get_time", {})
    assert p("Sure, 72 F is 22 C") is None
    assert brain._maybe_text_call("calcu") and not brain._maybe_text_call("The answer")


def test_spoken_version_needed():
    n = brain.needs_spoken_version
    assert n("72°F = 22.2°C.") and n("Steps:\n1. Open it\n2. Close it")
    assert not n("Hey fruk, what's up?") and not n("It's 3:00 AM on Thursday, the 17th of December 2026.", "what time is it", "clock")
    assert n("391", "what is 17 times 23?") and n("72 °F is about 22.2 °C.", "convert 72f to celcius")


def test_history_fits():
    hist = [{"role": "user", "content": "x" * 9000}, {"role": "assistant", "content": "ok"},
            {"role": "user", "content": "y" * 9000}]
    kept = brain._fit_history(hist, 4000)
    assert kept == hist[-2:]   # the oldest big one is dropped


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok ", name)
    print("all good")
