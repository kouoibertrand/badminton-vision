"""
Dessin de la trajectoire du volant sur une frame ou une vidéo.
"""
from __future__ import annotations

from typing import List

import cv2
import numpy as np

from src.tracking.shuttle_tracker import TrajectoryPoint


def draw_trajectory_on_frame(
    frame: np.ndarray,
    trajectory: List[TrajectoryPoint],
    color: tuple[int, int, int] = (0, 255, 0),
    thickness: int = 2,
    radius: int = 4,
    max_points: int | None = 100,
) -> np.ndarray:
    """
    Dessine la trajectoire sur une frame (ligne + points récents).
    Modifie la frame en place et la retourne.
    """
    if not trajectory:
        return frame
    pts = trajectory[-max_points:] if max_points else trajectory
    pts_int = [(int(p.x), int(p.y)) for p in pts]
    for i in range(1, len(pts_int)):
        cv2.line(frame, pts_int[i - 1], pts_int[i], color, thickness)
    # Dernier point : cercle plus visible
    if pts_int:
        cv2.circle(frame, pts_int[-1], radius, color, -1)
    return frame
