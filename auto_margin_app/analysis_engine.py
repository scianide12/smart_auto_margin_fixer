from dataclasses import dataclass
from io import BytesIO
from typing import Optional

from pypdf import PdfReader
from docx import Document

from auto_margin_app import ai_table_detector


@dataclass
class AnalysisSummary:
    original_width: float
    original_height: float
    orientation: str
    is_scanned: bool
    is_table_heavy: bool
    table_recommended_orientation: Optional[str]
    overflow_risk: bool
    content_width: float
    content_height: float


def _orientation_for_dims(width: float, height: float) -> str:
    if width >= height:
        return "landscape"
    return "portrait"


def analyze_pdf_page(pdf_bytes: bytes, page_index: int) -> AnalysisSummary:
    reader = PdfReader(BytesIO(pdf_bytes))
    page = reader.pages[page_index]
    width = float(page.mediabox.width)
    height = float(page.mediabox.height)

    try:
        text = page.extract_text() or ""
    except Exception:
        text = ""

    is_scanned = len(text.strip()) < 20
    orientation = _orientation_for_dims(width, height)
    overflow_risk = width > 612 or height > 936

    return AnalysisSummary(
        original_width=width,
        original_height=height,
        orientation=orientation,
        is_scanned=is_scanned,
        is_table_heavy=False,
        table_recommended_orientation=None,
        overflow_risk=overflow_risk,
        content_width=width,
        content_height=height,
    )


def analyze_docx(docx_bytes: bytes) -> AnalysisSummary:
    Document(BytesIO(docx_bytes))
    width = 612.0
    height = 792.0
    orientation = _orientation_for_dims(width, height)

    return AnalysisSummary(
        original_width=width,
        original_height=height,
        orientation=orientation,
        is_scanned=False,
        is_table_heavy=False,
        table_recommended_orientation=None,
        overflow_risk=False,
        content_width=width,
        content_height=height,
    )


def analyze_xlsx(xlsx_bytes: bytes) -> AnalysisSummary:
    table_info = ai_table_detector.detect_table_properties(xlsx_bytes)

    width = 612.0
    height = 792.0
    orientation = table_info.get("recommended_orientation", "portrait")
    if orientation == "landscape":
        width, height = height, width

    is_table_heavy = bool(table_info.get("table_heavy", False))
    recommended_orientation = orientation

    return AnalysisSummary(
        original_width=width,
        original_height=height,
        orientation=orientation,
        is_scanned=False,
        is_table_heavy=is_table_heavy,
        table_recommended_orientation=recommended_orientation,
        overflow_risk=False,
        content_width=float(table_info.get("estimated_table_width_pts", width)),
        content_height=height,
    )
