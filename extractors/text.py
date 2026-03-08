import csv
import io
from pathlib import Path


def extract(path: Path) -> dict:
    ext = path.suffix.lower()
    if ext == ".txt":
        return {"type": "text", "data": _extract_txt(path)}
    elif ext == ".rtf":
        return {"type": "text", "data": _extract_rtf(path)}
    elif ext == ".csv":
        return {"type": "text", "data": _extract_csv(path)}
    else:
        raise ValueError(f"Unsupported text format: {ext}")


def _extract_txt(path: Path) -> str:
    return path.read_text(errors="replace")


def _extract_rtf(path: Path) -> str:
    from striprtf.striprtf import rtf_to_text

    raw = path.read_text(errors="replace")
    return rtf_to_text(raw)


def _extract_csv(path: Path) -> str:
    raw = path.read_text(errors="replace")
    reader = csv.reader(io.StringIO(raw))
    rows = list(reader)
    if not rows:
        return ""
    parts = []
    parts.append("Headers: " + ", ".join(rows[0]))
    parts.append(f"Total rows: {len(rows) - 1}")
    parts.append("")
    # Sample up to 20 data rows
    for row in rows[1:21]:
        parts.append(", ".join(row))
    if len(rows) > 21:
        parts.append(f"... ({len(rows) - 1} total rows)")
    return "\n".join(parts)
