import csv
import shutil
import subprocess
import tempfile
from pathlib import Path


def extract(path: Path) -> dict:
    ext = path.suffix.lower()
    if ext == ".docx":
        return {"type": "text", "data": _extract_docx(path)}
    elif ext == ".pptx":
        return {"type": "text", "data": _extract_pptx(path)}
    elif ext == ".xlsx":
        return {"type": "text", "data": _extract_xlsx(path)}
    elif ext == ".xls":
        return {"type": "text", "data": _extract_xls(path)}
    elif ext in (".doc", ".ppt"):
        return {"type": "text", "data": _extract_via_libreoffice(path)}
    else:
        raise ValueError(f"Unsupported office format: {ext}")


def _extract_docx(path: Path) -> str:
    from docx import Document

    doc = Document(str(path))
    parts = []
    for para in doc.paragraphs:
        if para.text.strip():
            parts.append(para.text)
    for table in doc.tables:
        for row in table.rows:
            row_text = "\t".join(cell.text.strip() for cell in row.cells)
            if row_text.strip():
                parts.append(row_text)
    return "\n".join(parts)


def _extract_pptx(path: Path) -> str:
    from pptx import Presentation

    prs = Presentation(str(path))
    parts = []
    for slide_num, slide in enumerate(prs.slides, 1):
        slide_texts = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    text = "".join(run.text for run in para.runs).strip()
                    if text:
                        slide_texts.append(text)
        if slide_texts:
            parts.append(f"[Slide {slide_num}]\n" + "\n".join(slide_texts))
    return "\n\n".join(parts)


def _extract_xlsx(path: Path) -> str:
    import openpyxl

    wb = openpyxl.load_workbook(str(path), read_only=True, data_only=True)
    parts = []
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            continue
        parts.append(f"[Sheet: {sheet_name}]")
        # Headers
        headers = [str(c) if c is not None else "" for c in rows[0]]
        parts.append("\t".join(headers))
        # Sample rows (up to 20)
        for row in rows[1:21]:
            row_text = "\t".join(str(c) if c is not None else "" for c in row)
            parts.append(row_text)
        if len(rows) > 21:
            parts.append(f"... ({len(rows) - 1} total data rows)")
    wb.close()
    return "\n".join(parts)


def _extract_xls(path: Path) -> str:
    import xlrd

    wb = xlrd.open_workbook(str(path))
    parts = []
    for sheet_name in wb.sheet_names():
        ws = wb.sheet_by_name(sheet_name)
        if ws.nrows == 0:
            continue
        parts.append(f"[Sheet: {sheet_name}]")
        for row_idx in range(min(ws.nrows, 21)):
            row = [str(ws.cell_value(row_idx, col)) for col in range(ws.ncols)]
            parts.append("\t".join(row))
        if ws.nrows > 21:
            parts.append(f"... ({ws.nrows - 1} total data rows)")
    return "\n".join(parts)


def _extract_via_libreoffice(path: Path) -> str:
    if not shutil.which("libreoffice"):
        raise RuntimeError(
            "LibreOffice is not installed or not on PATH. "
            f"Cannot extract text from {path.name}. "
            "Install LibreOffice to enable .doc/.ppt support."
        )
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            [
                "libreoffice",
                "--headless",
                "--convert-to",
                "txt:Text",
                "--outdir",
                tmpdir,
                str(path),
            ],
            check=True,
            capture_output=True,
            timeout=60,
        )
        out_file = Path(tmpdir) / (path.stem + ".txt")
        if not out_file.exists():
            raise RuntimeError(f"LibreOffice conversion produced no output for {path.name}")
        return out_file.read_text(errors="replace")
