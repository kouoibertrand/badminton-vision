"""
Représentation et utilitaires pour les trajectoires 2D du volant.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

from src.tracking.shuttle_tracker import TrajectoryPoint


@dataclass
class Trajectory2D:
    """Trajectoire 2D : liste de points (t en secondes, x, y en pixels)."""

    points: List[TrajectoryPoint]

    def to_dict_list(self) -> List[dict]:
        """Pour export JSON : [{"t": ..., "x": ..., "y": ...}, ...]."""
        return [{"t": p.t, "x": p.x, "y": p.y} for p in self.points]

    @classmethod
    def from_tracker_trajectory(cls, points: List[TrajectoryPoint]) -> "Trajectory2D":
        return cls(points=points)
