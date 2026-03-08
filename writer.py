from pathlib import Path


def write_md(doc_path: Path, output_dir: Path, source_dir: Path, summary: str) -> Path:
    """Write a .md sidecar file mirroring the source directory structure.

    Args:
        doc_path: Absolute path to the source document.
        output_dir: Root of the output directory tree.
        source_dir: Root of the source directory tree.
        summary: Claude-generated summary text.

    Returns:
        Path to the written .md file.
    """
    relative = doc_path.relative_to(source_dir)
    out_path = output_dir / relative.with_suffix(".md")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fmt = doc_path.suffix.lstrip(".").lower()
    frontmatter = (
        "---\n"
        "type: reference\n"
        f"format: {fmt}\n"
        f"path: {relative.as_posix()}\n"
        "tags: []\n"
        "---\n\n"
    )

    out_path.write_text(frontmatter + summary + "\n")
    return out_path
