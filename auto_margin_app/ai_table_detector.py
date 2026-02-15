from io import BytesIO
from typing import Dict

from openpyxl import load_workbook


def detect_table_properties(xlsx_bytes: bytes) -> Dict[str, object]:
    workbook = load_workbook(
        filename=BytesIO(xlsx_bytes),
        data_only=True,
        read_only=True,
    )
    sheet = workbook.active

    non_empty_cells = 0
    max_row = 0
    max_col = 0

    for row in sheet.iter_rows():
        row_non_empty = 0
        last_col_index = 0
        for cell in row:
            if cell.value not in (None, ""):
                row_non_empty += 1
                last_col_index = cell.column
        if row_non_empty > 0:
            non_empty_cells += row_non_empty
            if cell.row > max_row:
                max_row = cell.row
            if last_col_index > max_col:
                max_col = last_col_index

    approx_density = 0.0
    if max_row > 0 and max_col > 0:
        approx_density = non_empty_cells / float(max_row * max_col)

    table_heavy = approx_density > 0.15 or max_col >= 8
    recommended_orientation = "landscape" if max_col >= 8 else "portrait"
    estimated_table_width_pts = max_col * 36.0

    return {
        "table_heavy": table_heavy,
        "recommended_orientation": recommended_orientation,
        "estimated_table_width_pts": estimated_table_width_pts,
        "approx_density": approx_density,
        "max_rows": max_row,
        "max_cols": max_col,
    }
