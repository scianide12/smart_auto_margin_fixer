from dataclasses import dataclass
from io import BytesIO
from typing import Any, Dict, List, Optional

from pypdf import PdfReader


@dataclass
class PageAnalysis:
    source_file_name: str
    page_index: int
    original_width: float
    original_height: float
    orientation: str
    is_scanned: bool
    is_table_heavy: bool
    table_recommended_orientation: Optional[str]
    overflow_risk: bool
    scale_factor: float
    target_width: float
    target_height: float
    x_offset: float
    y_offset: float


@dataclass
class ProcessingResult:
    pages: List[PageAnalysis]
    output_pdf_bytes: Optional[bytes]


def get_file_extension(name: str) -> str:
    lower = name.lower()
    if "." in lower:
        return lower.rsplit(".", 1)[-1]
    return ""


def pdf_bytes_from_upload(upload) -> bytes:
    if hasattr(upload, "getvalue"):
        return upload.getvalue()
    if hasattr(upload, "read"):
        return upload.read()
    raise TypeError("Unsupported uploaded object type for PDF conversion")


def iterate_pdf_pages(pdf_bytes: bytes):
    reader = PdfReader(BytesIO(pdf_bytes))
    for index, page in enumerate(reader.pages):
        yield index, page
