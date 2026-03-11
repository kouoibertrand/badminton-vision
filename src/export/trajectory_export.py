"""
Export de la trajectoire 2D en JSON.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import List

from src.tracking.shuttle_tracker import TrajectoryPoint


def export_trajectory_json(
    trajectory: List[TrajectoryPoint],
    output_path: str | Path,
    *,
    video_path: str | Path | None = None,
    fps: float | None = None,
) -> None:
    """
    Écrit la trajectoire en JSON.
    Format : {"video": path?, "fps": fps?, "points": [{"t", "x", "y"}, ...]}
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "video": str(video_path) if video_path else None,
        "fps": fps,
        "points": [{"t": p.t, "x": p.x, "y": p.y} for p in trajectory],
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
