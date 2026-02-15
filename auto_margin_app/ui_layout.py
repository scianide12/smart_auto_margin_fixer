from typing import Dict, Iterable, List, Tuple

import streamlit as st

from auto_margin_app.utils import PageAnalysis, ProcessingResult


def render_main_controls(paper_sizes: Dict[str, Tuple[int, int]]):
    st.sidebar.header("Paper And Scaling")

    paper_label = st.sidebar.selectbox(
        "Target Paper Size",
        options=list(paper_sizes.keys()),
        index=0,
    )
    target_width, target_height = paper_sizes[paper_label]

    st.sidebar.markdown("Fine-tune target dimensions if needed.")
    width_override = st.sidebar.number_input(
        "Width (points)",
        min_value=200,
        max_value=2000,
        value=target_width,
        step=10,
    )
    height_override = st.sidebar.number_input(
        "Height (points)",
        min_value=200,
        max_value=2000,
        value=target_height,
        step=10,
    )

    custom_size = (width_override, height_override)

    st.sidebar.header("Behavior Flags")
    auto_orientation_detection = st.sidebar.checkbox("Auto Orientation Detection", value=True)
    force_equal_margins_mode = st.sidebar.checkbox("Force Equal Margins Mode", value=False)
    enable_calibration_wizard = st.sidebar.checkbox("Enable Calibration Wizard", value=False)

    feature_flags = {
        "auto_orientation_detection": auto_orientation_detection,
        "force_equal_margins_mode": force_equal_margins_mode,
        "enable_calibration_wizard": enable_calibration_wizard,
    }

    st.sidebar.header("Margin Offsets")
    margin_left = st.sidebar.slider(
        "Left/Inner Offset (pts)",
        min_value=-50.0,
        max_value=50.0,
        value=0.0,
        step=1.0,
    )
    margin_right = st.sidebar.slider(
        "Right/Outer Offset (pts)",
        min_value=-50.0,
        max_value=50.0,
        value=0.0,
        step=1.0,
    )
    margin_vertical = st.sidebar.slider(
        "Vertical Offset (pts)",
        min_value=-50.0,
        max_value=50.0,
        value=0.0,
        step=1.0,
    )

    margin_offsets = {
        "left": margin_left,
        "right": margin_right,
        "vertical": margin_vertical,
    }

    st.header("Upload Documents")
    uploaded_files = st.file_uploader(
        "Drop multi-page PDFs, Word, or Excel files",
        type=["pdf", "docx", "doc", "xlsx", "xls"],
        accept_multiple_files=True,
    )

    return (
        paper_label,
        width_override,
        height_override,
        custom_size,
        feature_flags,
        margin_offsets,
        uploaded_files,
    )


def render_analysis_dashboard(result: ProcessingResult):
    if not result.pages:
        st.info("No pages were analyzed yet. Upload some documents to see insights.")
        return

    st.subheader("Analysis Dashboard")

    total_pages = len(result.pages)
    scanned_pages = sum(1 for page in result.pages if page.is_scanned)
    table_heavy_pages = sum(1 for page in result.pages if page.is_table_heavy)
    overflow_pages = sum(1 for page in result.pages if page.overflow_risk)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Pages", total_pages)
    col2.metric("Scanned Pages", scanned_pages)
    col3.metric("Table-heavy Pages", table_heavy_pages)
    col4.metric("Overflow Risk Pages", overflow_pages)

    st.markdown("Per-page details")
    rows: List[Dict[str, object]] = []
    for page in result.pages:
        rows.append(
            {
                "File": page.source_file_name,
                "Page": page.page_index + 1,
                "Orientation": page.orientation,
                "Scanned": page.is_scanned,
                "Table-heavy": page.is_table_heavy,
                "Overflow Risk": page.overflow_risk,
                "Scale": round(page.scale_factor, 3),
                "Target Width": int(page.target_width),
                "Target Height": int(page.target_height),
                "X Offset": int(page.x_offset),
                "Y Offset": int(page.y_offset),
            }
        )

    if rows:
        st.dataframe(rows, use_container_width=True)


def render_preview_section(
    result: ProcessingResult,
    paper_label: str,
    target_width: float,
    target_height: float,
    margin_offsets: Dict[str, float],
):
    st.subheader("Preview And Sanity Checks")

    st.markdown(
        f"Target paper: {paper_label} ({int(target_width)} × {int(target_height)} pts)"
    )
    st.markdown(
        f"Margin offsets: left={margin_offsets['left']} pts, right={margin_offsets['right']} pts, vertical={margin_offsets['vertical']} pts"
    )

    if result.output_pdf_bytes is None:
        st.info(
            "Preview is textual only because no normalized PDF was generated. "
            "Upload at least one supported document type so it can be converted "
            "and normalized into a preview PDF."
        )
        return

    st.markdown("First page preview as embedded PDF")
    st.download_button(
        label="Open Preview PDF",
        data=result.output_pdf_bytes,
        file_name="preview.pdf",
        mime="application/pdf",
    )
