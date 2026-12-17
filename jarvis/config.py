"""Reads config.toml so every other file uses the same settings."""
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # the "jarvis project" folder

with open(ROOT / "config.toml", "rb") as f:
    _cfg = tomllib.load(f)

BRAIN = _cfg["brain"]
SERVER = _cfg["server"]
VOICE = _cfg.get("voice", {"enabled": False})
SEARCH = _cfg.get("search", {"folders": ["~/Documents", "~/Desktop", "~/Downloads"]})
DATA_DIR = ROOT / "data"
WEB_DIR = ROOT / "web"
