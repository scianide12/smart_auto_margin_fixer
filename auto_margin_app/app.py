import os
import sys

import streamlit as st

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

from auto_margin_app import ui_layout
from auto_margin_app import processor
from auto_margin_app import paper_sizes
from auto_margin_app import calibration_wizard


def main() -> None:
    st.set_page_config(
        page_title="Smart Auto Margin Fixer — GOD-TIER Architect v4",
        layout="wide",
    )

    st.title("Smart Auto Margin Fixer — GOD-TIER Architect v4")

    (
        paper_label,
        target_width,
        target_height,
        custom_size,
        feature_flags,
        margin_offsets,
        uploaded_files,
    ) = ui_layout.render_main_controls(paper_sizes.PAPER_SIZES)

    calibration_offsets = {"x": 0.0, "y": 0.0}
    if feature_flags.get("enable_calibration_wizard"):
        calibration_offsets = calibration_wizard.render_wizard()

    if uploaded_files:
        process_clicked = st.button("Run Smart Auto Margin Fixer", type="primary")
    else:
        process_clicked = False

    if process_clicked and uploaded_files:
        with st.spinner("Analyzing and normalizing documents..."):
            result = processor.process_documents(
                uploaded_files=uploaded_files,
                paper_label=paper_label,
                target_width=target_width,
                target_height=target_height,
                feature_flags=feature_flags,
                margin_offsets=margin_offsets,
                calibration_offsets=calibration_offsets,
            )

        ui_layout.render_analysis_dashboard(result)
        ui_layout.render_preview_section(
            result=result,
            paper_label=paper_label,
            target_width=target_width,
            target_height=target_height,
            margin_offsets=margin_offsets,
        )

        st.subheader("Export Section")
        if result.output_pdf_bytes is not None:
            st.download_button(
                label="Download print_ready_output.pdf",
                data=result.output_pdf_bytes,
                file_name="print_ready_output.pdf",
                mime="application/pdf",
            )

            st.subheader("Print Settings Panel")
            st.markdown(
                "\n".join(
                    [
                        "Recommended Print Settings:",
                        f"✔ Paper Size = {paper_label}",
                        "✔ Scale = 100%",
                        "✔ Disable 'Fit to Page'",
                        "✔ Enable Printer Centering if available",
                    ]
                )
            )
        else:
            st.warning(
                "No output PDF was generated. Check that at least one supported "
                "file (.pdf, .doc, .docx, .xls, .xlsx) was uploaded and could "
                "be processed."
            )


if __name__ == "__main__":
    main()

