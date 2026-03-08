import logging
import sys
from pathlib import Path

import click
from dotenv import load_dotenv

load_dotenv()

from extractors import extract
from scanner import find_documents
from summarizer import summarize
from writer import write_md

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

DEFAULT_MODEL = "claude-haiku-4-5-20251001"


@click.command()
@click.argument("source_dir", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.argument("output_dir", type=click.Path(file_okay=False, path_type=Path))
@click.option("--force", is_flag=True, default=False, help="Overwrite existing .md files.")
@click.option(
    "--model",
    default=DEFAULT_MODEL,
    show_default=True,
    help="Model to use. Prefix 'gemini-' uses Gemini (requires GEMINI_API_KEY), else Anthropic.",
)
def main(source_dir: Path, output_dir: Path, force: bool, model: str) -> None:
    """Scan SOURCE_DIR for documents and write .md summaries to OUTPUT_DIR."""
    source_dir = source_dir.resolve()
    output_dir = output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    docs = find_documents(source_dir)
    if not docs:
        logger.info("No supported documents found in %s", source_dir)
        sys.exit(0)

    logger.info("Found %d document(s) to process", len(docs))

    skipped = processed = errors = 0

    for doc_path in docs:
        relative = doc_path.relative_to(source_dir)
        out_path = output_dir / relative.with_suffix(".md")

        if out_path.exists() and not force:
            logger.info("SKIP    %s  (already exists; use --force to overwrite)", relative)
            skipped += 1
            continue

        logger.info("PROCESS %s", relative)

        try:
            content = extract(doc_path)
        except RuntimeError as exc:
            # Expected errors (e.g., LibreOffice not available)
            logger.warning("SKIP    %s  — %s", relative, exc)
            skipped += 1
            continue
        except Exception as exc:
            logger.error("ERROR   %s  extraction failed: %s", relative, exc)
            errors += 1
            continue

        try:
            summary, tags = summarize(content, model)
        except Exception as exc:
            logger.warning("WARN    %s  summarization failed: %s", relative, exc)
            summary, tags = "", []

        write_md(doc_path, output_dir, source_dir, summary, tags)
        logger.info("WROTE   %s", out_path.relative_to(output_dir))
        processed += 1
        if not summary:
            errors += 1

    logger.info(
        "Done — %d processed, %d skipped, %d errors",
        processed,
        skipped,
        errors,
    )


if __name__ == "__main__":
    main()
