from io import BytesIO
from typing import Dict, Iterable, List

from pypdf import PdfReader, PdfWriter, Transformation

from auto_margin_app import analysis_engine
from auto_margin_app import layout_engine
from auto_margin_app import converters
from auto_margin_app.utils import (
    PageAnalysis,
    ProcessingResult,
    get_file_extension,
    pdf_bytes_from_upload,
)


def process_documents(
    uploaded_files: Iterable,
    paper_label: str,
    target_width: float,
    target_height: float,
    feature_flags: Dict[str, bool],
    margin_offsets: Dict[str, float],
    calibration_offsets: Dict[str, float],
) -> ProcessingResult:
    all_pages: List[PageAnalysis] = []
    writer = PdfWriter()
    has_pdf_pages = False

    for upload in uploaded_files:
        ext = get_file_extension(getattr(upload, "name", ""))
        data = pdf_bytes_from_upload(upload)

        pdf_data: bytes
        if ext == "pdf":
            pdf_data = data
        elif ext in ("doc", "docx"):
            pdf_data = converters.docx_to_pdf_bytes(data)
        elif ext in ("xls", "xlsx"):
            pdf_data = converters.xlsx_to_pdf_bytes(data)
        else:
            continue

        reader = PdfReader(BytesIO(pdf_data))
        for index, page in enumerate(reader.pages):
            summary = analysis_engine.analyze_pdf_page(pdf_bytes=pdf_data, page_index=index)
            layout_plan = layout_engine.compute_layout(
                summary=summary,
                target_width=target_width,
                target_height=target_height,
                feature_flags=feature_flags,
                margin_offsets=margin_offsets,
                calibration_offsets=calibration_offsets,
            )

            page.mediabox.lower_left = (0, 0)
            page.mediabox.upper_right = (layout_plan.target_width, layout_plan.target_height)

            transform = Transformation().scale(layout_plan.scale_factor).translate(
                layout_plan.x_offset,
                layout_plan.y_offset,
            )
            page.add_transformation(transform)

            writer.add_page(page)
            has_pdf_pages = True

            analysis = PageAnalysis(
                source_file_name=getattr(upload, "name", "uploaded"),
                page_index=index,
                original_width=summary.original_width,
                original_height=summary.original_height,
                orientation=summary.orientation,
                is_scanned=summary.is_scanned,
                is_table_heavy=summary.is_table_heavy,
                table_recommended_orientation=summary.table_recommended_orientation,
                overflow_risk=summary.overflow_risk,
                scale_factor=layout_plan.scale_factor,
                target_width=layout_plan.target_width,
                target_height=layout_plan.target_height,
                x_offset=layout_plan.x_offset,
                y_offset=layout_plan.y_offset,
            )
            all_pages.append(analysis)

    output_pdf_bytes = None
    if has_pdf_pages:
        buffer = BytesIO()
        writer.write(buffer)
        output_pdf_bytes = buffer.getvalue()

    return ProcessingResult(pages=all_pages, output_pdf_bytes=output_pdf_bytes)
