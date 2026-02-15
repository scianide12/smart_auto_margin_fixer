from dataclasses import dataclass
from typing import Dict, Optional, Tuple

from auto_margin_app.analysis_engine import AnalysisSummary


@dataclass
class LayoutPlan:
    scale_factor: float
    x_offset: float
    y_offset: float
    target_width: float
    target_height: float
    applied_orientation: str


def _apply_orientation(
    summary: AnalysisSummary,
    target_width: float,
    target_height: float,
    feature_flags: Dict[str, bool],
) -> Tuple[float, float, str]:
    auto_orientation = feature_flags.get("auto_orientation_detection", True)
    orientation = summary.orientation

    if auto_orientation and summary.table_recommended_orientation:
        orientation = summary.table_recommended_orientation

    width = target_width
    height = target_height

    if auto_orientation:
        if orientation == "landscape" and target_width < target_height:
            width, height = target_height, target_width
        elif orientation == "portrait" and target_width > target_height:
            width, height = target_height, target_width

    return width, height, orientation


def compute_layout(
    summary: AnalysisSummary,
    target_width: float,
    target_height: float,
    feature_flags: Dict[str, bool],
    margin_offsets: Dict[str, float],
    calibration_offsets: Dict[str, float],
) -> LayoutPlan:
    adjusted_width, adjusted_height, applied_orientation = _apply_orientation(
        summary=summary,
        target_width=target_width,
        target_height=target_height,
        feature_flags=feature_flags,
    )

    padding = 12.0
    inner_width = max(adjusted_width - 2 * padding, 1.0)
    inner_height = max(adjusted_height - 2 * padding, 1.0)

    width_ratio = inner_width / max(summary.content_width, 1.0)
    height_ratio = inner_height / max(summary.content_height, 1.0)

    scale_factor = min(width_ratio, height_ratio, 1.0)

    scaled_width = summary.content_width * scale_factor
    scaled_height = summary.content_height * scale_factor

    base_x = (inner_width - scaled_width) / 2.0 + padding
    base_y = (inner_height - scaled_height) / 2.0 + padding

    left_offset = margin_offsets.get("left", 0.0)
    right_offset = margin_offsets.get("right", 0.0)
    vertical_offset = margin_offsets.get("vertical", 0.0)

    force_equal_margins = feature_flags.get("force_equal_margins_mode", False)
    if force_equal_margins:
        horizontal_shift = left_offset
    else:
        horizontal_shift = left_offset - right_offset

    calib_x = calibration_offsets.get("x", 0.0)
    calib_y = calibration_offsets.get("y", 0.0)

    x_offset = base_x + horizontal_shift + calib_x
    y_offset = base_y + vertical_offset + calib_y

    return LayoutPlan(
        scale_factor=scale_factor,
        x_offset=x_offset,
        y_offset=y_offset,
        target_width=adjusted_width,
        target_height=adjusted_height,
        applied_orientation=applied_orientation,
    )
