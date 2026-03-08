from pathlib import Path


def extract(path: Path) -> dict:
    ext = path.suffix.lower()
    if ext == ".odt":
        return {"type": "text", "data": _extract_odt(path)}
    elif ext == ".ods":
        return {"type": "text", "data": _extract_ods(path)}
    elif ext == ".odp":
        return {"type": "text", "data": _extract_odp(path)}
    else:
        raise ValueError(f"Unsupported OpenDocument format: {ext}")


def _extract_odt(path: Path) -> str:
    from odf.opendocument import load
    from odf.text import P

    doc = load(str(path))
    parts = []
    for para in doc.text.getElementsByType(P):
        text = _get_text(para)
        if text.strip():
            parts.append(text)
    return "\n".join(parts)


def _extract_ods(path: Path) -> str:
    from odf.opendocument import load
    from odf.table import Table, TableRow, TableCell

    doc = load(str(path))
    parts = []
    for sheet in doc.spreadsheet.getElementsByType(Table):
        sheet_name = sheet.getAttribute("name") or "Sheet"
        parts.append(f"[Sheet: {sheet_name}]")
        row_count = 0
        for row in sheet.getElementsByType(TableRow):
            if row_count >= 21:
                break
            cells = []
            for cell in row.getElementsByType(TableCell):
                cells.append(_get_text(cell).strip())
            row_text = "\t".join(cells)
            if any(cells):
                parts.append(row_text)
            row_count += 1
    return "\n".join(parts)


def _extract_odp(path: Path) -> str:
    from odf.opendocument import load
    from odf.text import P
    from odf.draw import Page

    doc = load(str(path))
    parts = []
    for slide_num, page in enumerate(doc.presentation.getElementsByType(Page), 1):
        slide_texts = []
        for para in page.getElementsByType(P):
            text = _get_text(para).strip()
            if text:
                slide_texts.append(text)
        if slide_texts:
            parts.append(f"[Slide {slide_num}]\n" + "\n".join(slide_texts))
    return "\n\n".join(parts)


def _get_text(element) -> str:
    """Recursively extract all text from an ODF element."""
    result = []
    if hasattr(element, "data"):
        result.append(element.data)
    for child in element.childNodes:
        result.append(_get_text(child))
    return "".join(result)
