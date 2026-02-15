PAPER_SIZES = {
    "Legal (Default)": (612, 936),
    "Letter": (612, 792),
    "A4": (595, 842),
}


def inches_to_points(width_in: float, height_in: float) -> tuple[int, int]:
    width_pts = int(round(width_in * 72.0))
    height_pts = int(round(height_in * 72.0))
    return width_pts, height_pts

