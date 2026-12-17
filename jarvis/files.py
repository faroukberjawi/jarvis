"""Reads files you attach with the "+" button, so Jarvis can read their text.

Text files and PDFs: their text goes to the brain with your next message.
Photos: not yet (they need a "vision" brain, a later download).
"""
import io
from pathlib import Path

MAX_CHARS = 12_000   # longer files are cut, so the brain doesn't get overloaded

TEXT_TYPES = {
    ".txt", ".md", ".py", ".js", ".ts", ".css", ".html", ".htm", ".json", ".csv", ".xml",
    ".yaml", ".yml", ".toml", ".ini", ".cfg", ".log", ".java", ".c", ".cpp", ".h", ".cs",
    ".bat", ".ps1", ".sh", ".sql", ".lua", ".rtf",
}
IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"}


def _pdf_text(data: bytes) -> str:
    from pypdf import PdfReader   # loaded only when a PDF is attached
    reader = PdfReader(io.BytesIO(data))
    return "\n".join((page.extract_text() or "") for page in reader.pages)


def read_file(name: str, data: bytes) -> dict:
    """Return {name, kind, text, cut, note}. kind is "text", "image" or "unsupported"."""
    ext = Path(name).suffix.lower()
    result = {"name": name, "kind": "unsupported", "text": "", "cut": False, "note": ""}

    if ext in IMAGE_TYPES:
        result["kind"] = "image"
        result["note"] = "Photos need the vision brain download (coming later)."
        return result

    try:
        if ext == ".pdf":
            text = _pdf_text(data)
        elif ext in TEXT_TYPES:
            text = data.decode("utf-8", errors="replace")
        else:
            result["note"] = f"Jarvis can't read {ext or 'this kind of'} files yet."
            return result
    except Exception as e:   # a broken or locked file: say so instead of crashing
        result["note"] = f"Could not read this file: {e}"
        return result

    text = text.strip()
    if not text:
        result["note"] = "No text found in this file (a scanned PDF needs the vision brain later)."
        return result
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS]
        result["cut"] = True
        result["note"] = f"Only the first {MAX_CHARS:,} characters are used."
    result["kind"] = "text"
    result["text"] = text
    return result
