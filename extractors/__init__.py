from pathlib import Path
from typing import Union

from .pdf import extract as extract_pdf
from .office import extract as extract_office
from .text import extract as extract_text
from .opendoc import extract as extract_opendoc
from .keynote import extract as extract_keynote

# Returns either {"type": "bytes", "data": bytes} for PDFs
# or {"type": "text", "data": str} for everything else
Content = dict[str, Union[str, bytes]]

_DISPATCH: dict[str, callable] = {
    ".pdf": extract_pdf,
    ".docx": extract_office,
    ".doc": extract_office,
    ".pptx": extract_office,
    ".ppt": extract_office,
    ".xlsx": extract_office,
    ".xls": extract_office,
    ".csv": extract_text,
    ".txt": extract_text,
    ".rtf": extract_text,
    ".odt": extract_opendoc,
    ".ods": extract_opendoc,
    ".odp": extract_opendoc,
    ".key": extract_keynote,
}


def extract(path: Path) -> Content:
    """Dispatch to the appropriate extractor based on file extension."""
    ext = path.suffix.lower()
    handler = _DISPATCH.get(ext)
    if handler is None:
        raise ValueError(f"Unsupported extension: {ext}")
    return handler(path)
