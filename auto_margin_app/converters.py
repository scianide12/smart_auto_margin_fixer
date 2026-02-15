from io import BytesIO
from typing import List

from docx import Document
from openpyxl import load_workbook
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas


def _new_canvas(buffer: BytesIO):
    return canvas.Canvas(buffer, pagesize=letter)


def docx_to_pdf_bytes(docx_bytes: bytes) -> bytes:
    document = Document(BytesIO(docx_bytes))
    buffer = BytesIO()
    c = _new_canvas(buffer)
    width, height = letter
    margin = 50
    y = height - margin
    font_name = "Helvetica"
    font_size = 10
    line_height = 14
    c.setFont(font_name, font_size)

    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if not text:
            y -= line_height
            if y < margin:
                c.showPage()
                c.setFont(font_name, font_size)
                y = height - margin
            continue

        lines = simpleSplit(text, font_name, font_size, width - 2 * margin)
        for line in lines:
            if y < margin:
                c.showPage()
                c.setFont(font_name, font_size)
                y = height - margin
            c.drawString(margin, y, line)
            y -= line_height

    c.showPage()
    c.save()
    return buffer.getvalue()


def xlsx_to_pdf_bytes(xlsx_bytes: bytes) -> bytes:
    workbook = load_workbook(filename=BytesIO(xlsx_bytes), data_only=True, read_only=True)
    sheet = workbook.active
    buffer = BytesIO()
    c = _new_canvas(buffer)
    width, height = letter
    margin = 40
    y = height - margin
    font_name = "Helvetica"
    font_size = 8
    line_height = 12
    c.setFont(font_name, font_size)

    for row in sheet.iter_rows():
        values: List[str] = []
        for cell in row:
            value = cell.value
            if value is None:
                values.append("")
            else:
                values.append(str(value))
        joined = " | ".join(values).rstrip()
        if not joined:
            y -= line_height
            if y < margin:
                c.showPage()
                c.setFont(font_name, font_size)
                y = height - margin
            continue

        lines = simpleSplit(joined, font_name, font_size, width - 2 * margin)
        for line in lines:
            if y < margin:
                c.showPage()
                c.setFont(font_name, font_size)
                y = height - margin
            c.drawString(margin, y, line)
            y -= line_height

    c.showPage()
    c.save()
    return buffer.getvalue()

