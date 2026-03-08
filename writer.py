from pathlib import Path


def write_md(doc_path: Path, output_dir: Path, source_dir: Path, summary: str, tags: list = None) -> Path:
    """Write a .md sidecar file mirroring the source directory structure.

    Args:
        doc_path: Absolute path to the source document.
        output_dir: Root of the output directory tree.
        source_dir: Root of the source directory tree.
        summary: AI-generated summary text.
        tags: List of tag strings (max 5).

    Returns:
        Path to the written .md file.
    """
    if tags is None:
        tags = []

    relative = doc_path.relative_to(source_dir)
    out_path = output_dir / relative.with_suffix(".md")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fmt = doc_path.suffix.lstrip(".").lower()
    tags_yaml = "[" + ", ".join(tags) + "]"
    frontmatter = (
        "---\n"
        "type: reference\n"
        f"format: {fmt}\n"
        f"path: {relative.as_posix()}\n"
        f"tags: {tags_yaml}\n"
        "---\n\n"
    )

    out_path.write_text(frontmatter + summary + "\n")
    return out_path
