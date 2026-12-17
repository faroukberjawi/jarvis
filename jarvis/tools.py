"""Jarvis's built-in tools: small, safe helpers the brain can call (Ollama tool calling).

Each tool is a plain Python function plus a short description (schema) the brain reads.
run_tool(name, args) runs one and never crashes: problems come back as an "Error: ..." string.
"""
import ast
import math
import operator
import os
import re
from datetime import datetime
from pathlib import Path

from .config import ROOT, SEARCH

OUTPUTS_DIR = ROOT / "outputs"   # the only folder save_file may write to


# ---------- 1. Clock ----------

def get_time() -> str:
    now = datetime.now().astimezone()   # the laptop's own clock and time zone
    return now.strftime("%A %d %B %Y, %H:%M (%I:%M %p), time zone %Z (UTC%z)")


# ---------- 2. Calculator (safe: reads the math, never runs it as code) ----------

_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod,
    ast.Pow: operator.pow, ast.USub: operator.neg, ast.UAdd: operator.pos,
}
_FUNCS = {
    "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "asin": math.asin, "acos": math.acos, "atan": math.atan,
    "log": math.log, "log10": math.log10, "log2": math.log2, "exp": math.exp,
    "ln": math.log, "abs": abs, "round": round, "floor": math.floor, "ceil": math.ceil,
    "factorial": math.factorial, "radians": math.radians, "degrees": math.degrees,
    "min": min, "max": max,
}
_CONSTS = {"pi": math.pi, "e": math.e, "tau": math.tau}


def _eval(node):
    if isinstance(node, ast.Expression):
        return _eval(node.body)
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.Name) and node.id in _CONSTS:
        return _CONSTS[node.id]
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        left, right = _eval(node.left), _eval(node.right)
        if isinstance(node.op, ast.Pow):   # stop huge powers from freezing the laptop
            if abs(right) > 10000 or (abs(left) > 1 and abs(right) * math.log10(abs(left)) > 1000):
                raise ValueError("number too big")
        return _OPS[type(node.op)](left, right)
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _FUNCS
            and not node.keywords):
        args = [_eval(a) for a in node.args]
        if node.func.id == "factorial" and args and args[0] > 1000:
            raise ValueError("number too big")
        return _FUNCS[node.func.id](*args)
    raise ValueError("only numbers, + - * / // % **, brackets and math functions are allowed")


def calculate(expression: str) -> str:
    text = str(expression).strip()
    if len(text) > 300:
        return "Error: expression too long"
    text = text.replace("^", "**").replace("×", "*").replace("÷", "/")
    # "17.5%" -> (17.5/100); "10 % 3" (a number right after) stays "remainder of"
    text = re.sub(r"(\d+(?:\.\d+)?)\s*%(?!\s*[\d(.])", r"(\1/100)", text)
    try:
        result = _eval(ast.parse(text, mode="eval"))
    except ZeroDivisionError:
        return "Error: division by zero"
    except (SyntaxError, ValueError, TypeError, OverflowError) as e:
        return f"Error: {e}"
    if isinstance(result, float):
        if result.is_integer() and abs(result) < 1e15:
            result = int(result)
        else:
            result = round(result, 10)
    return f"{expression} = {result}"


# ---------- 3. Unit converter ----------

# name -> (kind, how many base units in one of it). Base: metre, kilogram, litre, m/s, second, byte.
_UNITS = {}


def _add(kind, factor, *names):
    for n in names:
        _UNITS[n.lower()] = (kind, factor)


# length (metre)
_add("length", 1e-9, "nm", "nanometer", "nanometre", "nanometers", "nanometres")
_add("length", 1e-6, "um", "µm", "micrometer", "micrometre", "micron", "microns")
_add("length", 1e-3, "mm", "millimeter", "millimetre", "millimeters", "millimetres")
_add("length", 1e-2, "cm", "centimeter", "centimetre", "centimeters", "centimetres")
_add("length", 1.0, "m", "meter", "metre", "meters", "metres")
_add("length", 1000.0, "km", "kilometer", "kilometre", "kilometers", "kilometres")
_add("length", 0.0254, "in", "inch", "inches", '"')
_add("length", 0.3048, "ft", "foot", "feet", "'")
_add("length", 0.9144, "yd", "yard", "yards")
_add("length", 1609.344, "mi", "mile", "miles")
_add("length", 1852.0, "nmi", "nautical mile", "nautical miles")
# mass (kilogram)
_add("mass", 1e-6, "mg", "milligram", "milligrams")
_add("mass", 1e-3, "g", "gram", "grams")
_add("mass", 1.0, "kg", "kilogram", "kilograms", "kilo", "kilos")
_add("mass", 1000.0, "t", "tonne", "tonnes", "metric ton", "metric tons")
_add("mass", 0.028349523125, "oz", "ounce", "ounces")
_add("mass", 0.45359237, "lb", "lbs", "pound", "pounds")
_add("mass", 6.35029318, "st", "stone", "stones")
# volume (litre)
_add("volume", 1e-3, "ml", "milliliter", "millilitre", "milliliters", "millilitres", "cc", "cm3")
_add("volume", 1e-2, "cl", "centiliter", "centilitre")
_add("volume", 1.0, "l", "liter", "litre", "liters", "litres")
_add("volume", 1000.0, "m3", "cubic meter", "cubic metre", "cubic meters", "cubic metres")
_add("volume", 3.785411784, "gal", "gallon", "gallons", "us gallon", "us gallons")
_add("volume", 4.54609, "uk gallon", "uk gallons", "imperial gallon", "imperial gallons")
_add("volume", 0.946352946, "qt", "quart", "quarts")
_add("volume", 0.473176473, "pt", "pint", "pints")
_add("volume", 0.2365882365, "cup", "cups")
_add("volume", 0.0295735295625, "fl oz", "floz", "fluid ounce", "fluid ounces")
_add("volume", 0.01478676478125, "tbsp", "tablespoon", "tablespoons")
_add("volume", 0.00492892159375, "tsp", "teaspoon", "teaspoons")
# speed (metre per second)
_add("speed", 1.0, "m/s", "mps", "meters per second", "metres per second")
_add("speed", 1 / 3.6, "km/h", "kmh", "kph", "kmph", "kilometers per hour", "kilometres per hour")
_add("speed", 0.44704, "mph", "mi/h", "miles per hour")
_add("speed", 0.514444444, "kn", "knot", "knots")
_add("speed", 0.3048, "ft/s", "fps", "feet per second")
# time (second)
_add("time", 1e-3, "ms", "millisecond", "milliseconds")
_add("time", 1.0, "s", "sec", "secs", "second", "seconds")
_add("time", 60.0, "min", "mins", "minute", "minutes")
_add("time", 3600.0, "h", "hr", "hrs", "hour", "hours")
_add("time", 86400.0, "d", "day", "days")
_add("time", 604800.0, "wk", "week", "weeks")
_add("time", 2629746.0, "month", "months")        # average month
_add("time", 31556952.0, "yr", "year", "years")   # average year
# data (byte). KB/MB/GB/TB = 1000-based (what disk makers use); KiB/MiB/GiB/TiB = 1024-based (what Windows shows).
_add("data", 1 / 8, "bit", "bits", "b")
_add("data", 1.0, "byte", "bytes", "B")
for _i, (_p, _name) in enumerate([("k", "kilo"), ("m", "mega"), ("g", "giga"), ("t", "tera"), ("p", "peta")], start=1):
    _add("data", 1000.0 ** _i, f"{_p}b", f"{_name}byte", f"{_name}bytes")
    _add("data", 1024.0 ** _i, f"{_p}ib", f"{_name[:2]}bibyte", f"{_name[:2]}bibytes")
    _add("data", 1000.0 ** _i / 8, f"{_p}bit", f"{_p}bits", f"{_name}bit", f"{_name}bits", f"{_p}bps")
_UNITS["b"] = ("data", 1.0)   # "B" (byte) is far more common than "b" (bit) in questions

_TEMPS = {"c": "C", "°c": "C", "celsius": "C", "centigrade": "C",
          "f": "F", "°f": "F", "fahrenheit": "F",
          "k": "K", "kelvin": "K"}


def _temp(value, frm, to):
    kelvin = {"C": value + 273.15, "F": (value - 32) * 5 / 9 + 273.15, "K": value}[frm]
    return {"C": kelvin - 273.15, "F": (kelvin - 273.15) * 9 / 5 + 32, "K": kelvin}[to]


def _nice(x: float) -> str:
    return f"{x:,.6g}" if abs(x) < 1e15 else f"{x:.6g}"


def convert_units(value, from_unit: str, to_unit: str) -> str:
    try:
        value = float(value)
    except (TypeError, ValueError):
        return f"Error: '{value}' is not a number"
    a, b = str(from_unit).strip(), str(to_unit).strip()
    al, bl = a.lower(), b.lower()
    if al.replace("degrees ", "") in _TEMPS or bl.replace("degrees ", "") in _TEMPS:
        fa, fb = _TEMPS.get(al.replace("degrees ", "")), _TEMPS.get(bl.replace("degrees ", ""))
        if not fa or not fb:
            return f"Error: can't convert between '{a}' and '{b}' (temperature only converts to C, F or K)"
        return f"{_nice(value)} °{fa} = {_nice(_temp(value, fa, fb))} °{fb}".replace("°K", "K")
    ua, ub = _UNITS.get(al), _UNITS.get(bl)
    if ua is None or ub is None:
        bad = a if ua is None else b
        return f"Error: unknown unit '{bad}'"
    if ua[0] != ub[0]:
        return f"Error: can't convert {ua[0]} ('{a}') to {ub[0]} ('{b}')"
    result = value * ua[1] / ub[1]
    note = ""
    if ua[0] == "data" and "ib" in al + bl:
        note = " (KiB/MiB/GiB/TiB are 1024-based, the sizes Windows shows)"
    elif ua[0] == "data":
        note = (" (KB/MB/GB/TB here are 1000-based, as on disk labels; "
                "the 1024-based sizes Windows shows are KiB/MiB/GiB/TiB)")
    return f"{_nice(value)} {a} = {_nice(result)} {b}{note}"


# ---------- 4. Save a text file (only inside the outputs folder) ----------

ALLOWED = {".txt", ".md", ".py", ".js", ".html", ".css", ".json", ".csv", ".cfg", ".conf",
           ".ini", ".yaml", ".yml", ".xml", ".sql", ".log"}
MAX_BYTES = 1024 * 1024   # 1 MB


def _clean_name(filename: str) -> str:
    name = re.split(r"[\\/]", str(filename).strip())[-1]          # drop any folder part
    name = re.sub(r'[<>:"|?*\x00-\x1f]', "", name).strip(" .")    # characters Windows forbids
    name = re.sub(r"\.{2,}", ".", name)                           # no ".."
    name = re.sub(r"\s+", "-", name)
    stem = Path(name).stem
    if stem.upper() in {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {f"LPT{i}" for i in range(1, 10)}:
        name = "file-" + name
    return name[:100]


def save_file(filename: str, content: str) -> str:
    name = _clean_name(filename)
    if not name or not Path(name).stem:
        return "Error: give the file a name, like notes.txt"
    ext = Path(name).suffix.lower()
    if not ext:
        name, ext = name + ".txt", ".txt"
    if ext not in ALLOWED:
        return f"Error: only text files can be saved ({', '.join(sorted(ALLOWED))})"
    data = str(content).encode("utf-8")
    if len(data) > MAX_BYTES:
        return "Error: file too big (max 1 MB)"
    OUTPUTS_DIR.mkdir(exist_ok=True)
    stem, path, n = Path(name).stem, OUTPUTS_DIR / name, 2
    while path.exists():                    # never overwrite: router.txt -> router-2.txt
        path = OUTPUTS_DIR / f"{stem}-{n}{ext}"
        n += 1
    with open(path, "xb") as f:             # "x" also refuses to overwrite
        f.write(data)
    return f"Saved {len(data):,} bytes to {path}"


# ---------- 5. Find files on this laptop (read-only, only in the folders from config.toml) ----------

SEARCH_TEXT = {".txt", ".md", ".py", ".js", ".html", ".json", ".csv", ".cfg", ".conf", ".ini", ".yaml", ".yml",
               ".xml", ".sql", ".log", ".toml", ".bat", ".ps1", ".c", ".cpp", ".java"}
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", "models", "site-packages", "AppData", "$RECYCLE.BIN"}
MAX_VISIT, MAX_SEARCH_BYTES, MAX_SHOWN = 20000, 500_000, 8


def _search_roots() -> list[Path]:
    roots = []
    for f in SEARCH.get("folders", []):
        p = Path(str(f)).expanduser()
        if p.is_dir():
            roots.append(p)
    return roots


def find_files(query: str) -> str:
    words = [w for w in re.findall(r"\w+", str(query).lower()) if len(w) > 1][:6]
    if not words:
        return "Error: say what to look for, like 'subnetting notes'"
    roots = _search_roots()
    if not roots:
        return "Error: no search folders are set in config.toml"
    hits, visited = [], 0
    for root in roots:
        for dirpath, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
            for name in files:
                visited += 1
                if visited > MAX_VISIT:
                    break
                path = Path(dirpath) / name
                low = str(path.relative_to(root)).lower()
                name_hits = sum(w in low for w in words)
                snippet, content_hits = "", 0
                if path.suffix.lower() in SEARCH_TEXT:
                    try:
                        if path.stat().st_size <= MAX_SEARCH_BYTES:
                            text = path.read_text(encoding="utf-8", errors="ignore")
                            tl = text.lower()
                            content_hits = sum(w in tl for w in words)
                            if content_hits:
                                i = tl.find(next(w for w in words if w in tl))
                                snippet = " ".join(text[max(0, i - 50):i + 110].split())
                    except OSError:
                        pass
                score = name_hits * 2 + content_hits
                if score and (name_hits + content_hits >= max(1, len(words) // 2)):
                    hits.append((score, path, snippet))
            if visited > MAX_VISIT:
                break
    if not hits:
        return f"No files found for '{query}' (looked in {', '.join(r.name for r in roots)})."
    hits.sort(key=lambda h: -h[0])
    lines = [f"- {p}" + (f'  ...{s}...' if s else "") for _, p, s in hits[:MAX_SHOWN]]
    more = f"\n({len(hits) - MAX_SHOWN} more not shown)" if len(hits) > MAX_SHOWN else ""
    return f"Found {len(hits)} file(s) for '{query}':\n" + "\n".join(lines) + more


def _teach_pronunciation(word: str, spelled: str) -> str:
    from . import voice   # imported here so the tools stay light to load
    return voice.add_pronunciation(word, spelled)


# ---------- What the brain sees ----------

def _schema(name, description, props=None, required=None):
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object", "properties": props or {}, "required": required or []}}}


SCHEMAS = [
    _schema("get_time", "Get the current local date, weekday and time. Use for any question about the time, date or day."),
    _schema("calculate", "Work out a math expression exactly. Use for ANY arithmetic instead of guessing. "
            "Supports + - * / // % ** brackets, 17.5% (percent), sqrt, sin, cos, tan, log, log10, exp, pi, e, round, abs.",
            {"expression": {"type": "string", "description": "e.g. 0.175*2340 + 19**3"}}, ["expression"]),
    _schema("convert_units", "Convert a value between units: length, mass, volume, speed, time, data sizes "
            "(bit, byte, KB/MB/GB/TB = 1000-based, KiB/MiB/GiB/TiB = 1024-based) and temperature (C, F, K).",
            {"value": {"type": "number"}, "from_unit": {"type": "string", "description": "e.g. F, km, GB, lb"},
             "to_unit": {"type": "string", "description": "e.g. C, mi, MB, kg"}},
            ["value", "from_unit", "to_unit"]),
    _schema("save_file", "Save text as a file in the owner's outputs folder (configs, notes, code, lists). "
            "Use when asked to make, write, create or save a file. Put the WHOLE file text in content.",
            {"filename": {"type": "string", "description": "short name with extension, e.g. router-config.txt"},
             "content": {"type": "string", "description": "the full text of the file"}},
            ["filename", "content"]),
    _schema("find_files", "Search the owner's own files on this laptop (Documents, Desktop, Downloads) by file name "
            "and by the text inside them. Use when asked to find, locate or look for a file or notes.",
            {"query": {"type": "string", "description": "a few keywords, e.g. subnetting notes"}}, ["query"]),
    _schema("teach_pronunciation", "Fix how his voice says one word. Use when the owner says you pronounce a word wrong "
            "or says 'say X like Y'. spelled = the word respelled so it sounds right, e.g. word router, spelled rowter.",
            {"word": {"type": "string", "description": "the word as written, e.g. router"},
             "spelled": {"type": "string", "description": "how to spell it so it sounds right, e.g. rowter"}},
            ["word", "spelled"]),
]

_FUNCTIONS = {"get_time": get_time, "calculate": calculate, "convert_units": convert_units, "save_file": save_file,
              "find_files": find_files, "teach_pronunciation": _teach_pronunciation}

# Shown in the window above the reply (and saved in the chat as "[used: ...]").
LABELS = {"get_time": "clock", "calculate": "calculator", "convert_units": "units", "save_file": "saved file",
          "find_files": "file search", "teach_pronunciation": "pronunciation"}


def run_tool(name: str, args) -> str:
    """Run one tool by name. Never raises: any problem comes back as 'Error: ...'."""
    fn = _FUNCTIONS.get(name)
    if fn is None:
        return f"Error: there is no tool called '{name}'"
    if not isinstance(args, dict):
        return "Error: the tool's inputs were not understood"
    try:
        return str(fn(**args))
    except TypeError as e:
        return f"Error: wrong inputs for {name} ({e})"
    except Exception as e:   # noqa: BLE001 - a tool must never crash the chat
        return f"Error: {name} failed ({e})"
