from typing import Dict

import streamlit as st


def render_wizard() -> Dict[str, float]:
    st.sidebar.header("Calibration Wizard")
    st.sidebar.markdown(
        "Print a one-page test PDF, measure where content lands, and adjust offsets."
    )

    calib_x = st.sidebar.slider(
        "Printer Horizontal Nudge (pts)",
        min_value=-50.0,
        max_value=50.0,
        value=0.0,
        step=0.5,
    )
    calib_y = st.sidebar.slider(
        "Printer Vertical Nudge (pts)",
        min_value=-50.0,
        max_value=50.0,
        value=0.0,
        step=0.5,
    )

    return {"x": calib_x, "y": calib_y}

