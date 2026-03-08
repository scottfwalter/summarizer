import re
import zipfile
from pathlib import Path


def extract(path: Path) -> dict:
    """Best-effort text extraction from Keynote .key files (ZIP + XML)."""
    text = _try_zip_extraction(path)
    if text:
        return {"type": "text", "data": text}
    return {
        "type": "text",
        "data": f"[Keynote file: {path.name}. Text extraction was limited — file may be binary-only or use unsupported format.]",
    }


def _try_zip_extraction(path: Path) -> str:
    try:
        with zipfile.ZipFile(str(path), "r") as zf:
            xml_files = [n for n in zf.namelist() if n.endswith(".xml") or n.endswith(".apxl")]
            parts = []
            for xml_name in xml_files:
                try:
                    content = zf.read(xml_name).decode("utf-8", errors="replace")
                    # Strip XML tags and extract readable text
                    text = re.sub(r"<[^>]+>", " ", content)
                    text = re.sub(r"\s+", " ", text).strip()
                    # Filter out likely binary/attribute noise (short tokens)
                    words = [w for w in text.split() if len(w) > 1]
                    if words:
                        parts.append(" ".join(words))
                except Exception:
                    continue
            return "\n\n".join(parts) if parts else ""
    except (zipfile.BadZipFile, Exception):
        return ""
