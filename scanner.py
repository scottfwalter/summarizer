from pathlib import Path

SUPPORTED_EXTENSIONS = {
    ".pdf", ".docx", ".doc", ".pptx", ".ppt",
    ".xlsx", ".xls", ".csv", ".txt", ".rtf",
    ".odt", ".ods", ".odp", ".key",
}


def find_documents(root_dir: Path) -> list[Path]:
    """Recursively find all supported documents under root_dir."""
    found = []
    for path in sorted(root_dir.rglob("*")):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            found.append(path)
    return found
