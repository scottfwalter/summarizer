from pathlib import Path


def extract(path: Path) -> dict:
    """Return raw PDF bytes for direct Claude API document block."""
    return {"type": "bytes", "data": path.read_bytes()}
