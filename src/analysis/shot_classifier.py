"""
Classification simplifiée des types de coups à partir d'un segment de trajectoire.
Heuristiques : clear (haut et long), drop (court, descendant), smash (rapide descendant), drive (plat).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

from src.tracking.shuttle_tracker import TrajectoryPoint
from src.events.strike_detector import Strike

# Types de coups
SHOT_CLEAR = "clear"
SHOT_DROP = "drop"
SHOT_SMASH = "smash"
SHOT_DRIVE = "drive"
SHOT_UNKNOWN = "unknown"


@dataclass
class ClassifiedStrike:
    """Frappe avec un type de coup estimé."""

    t: float
    x: float
    y: float
    shot_type: str


def _segment_stats(points: List[TrajectoryPoint]) -> dict:
    """Calcule hauteur max, distance, durée, pente moyenne (dy/dt)."""
    if len(points) < 2:
        return {"height_range": 0, "dist": 0, "duration": 0, "dy_avg": 0, "speed": 0}
    ys = [p.y for p in points]
    xs = [p.x for p in points]
    duration = points[-1].t - points[0].t
    dist = ((xs[-1] - xs[0]) ** 2 + (ys[-1] - ys[0]) ** 2) ** 0.5
    height_range = max(ys) - min(ys)
    dy_avg = (points[-1].y - points[0].y) / duration if duration > 0 else 0
    speed = dist / duration if duration > 0 else 0
    return {
        "height_range": height_range,
        "dist": dist,
        "duration": duration,
        "dy_avg": dy_avg,
        "speed": speed,
    }


class ShotClassifier:
    """
    Classifie le type de coup après une frappe en regardant le segment de trajectoire
    qui suit (ou précède) la frappe. En image, y croît vers le bas : "drop" = dy > 0 (vers le bas).
    """

    def __init__(self, frame_height: int = 720):
        self.frame_height = frame_height
        # Seuils en pixels/frame ou pixels/s (à adapter selon FPS et résolution)
        self.min_clear_height = frame_height * 0.15
        self.min_clear_dist = frame_height * 0.3
        self.smash_speed_threshold = 200  # px/s
        self.drop_dy_threshold = 50  # px/s vers le bas

    def classify_segment(self, points_after: List[TrajectoryPoint]) -> str:
        """
        Classifie le coup à partir du segment de trajectoire après la frappe.
        """
        if len(points_after) < 2:
            return SHOT_UNKNOWN
        s = _segment_stats(points_after)
        duration = s["duration"]
        if duration <= 0:
            return SHOT_UNKNOWN
        # Smash : très rapide et trajectoire descendante (dy > 0 en image)
        if s["speed"] >= self.smash_speed_threshold and s["dy_avg"] > self.drop_dy_threshold:
            return SHOT_SMASH
        # Clear : grande hauteur et longue distance
        if s["height_range"] >= self.min_clear_height and s["dist"] >= self.min_clear_dist:
            return SHOT_CLEAR
        # Drop : courte distance, descendant
        if s["dist"] < self.frame_height * 0.25 and s["dy_avg"] > self.drop_dy_threshold:
            return SHOT_DROP
        # Drive : plutôt plat (faible hauteur) et vitesse moyenne
        if s["height_range"] < self.frame_height * 0.1 and s["speed"] > 30:
            return SHOT_DRIVE
        return SHOT_UNKNOWN

    def classify_strikes_with_trajectory(
        self,
        trajectory: List[TrajectoryPoint],
        strikes: List[Strike],
    ) -> List[ClassifiedStrike]:
        """
        Pour chaque frappe, trouve le point de trajectoire le plus proche en temps,
        extrait le segment après et classifie le coup.
        """
        traj_by_t = sorted(trajectory, key=lambda p: p.t)
        if not traj_by_t:
            return []
        result: List[ClassifiedStrike] = []
        for strike in strikes:
            # Point de trajectoire avec t le plus proche de strike.t
            idx = min(
                range(len(traj_by_t)),
                key=lambda i: abs(traj_by_t[i].t - strike.t),
            )
            points_after = traj_by_t[idx : min(idx + 15, len(traj_by_t))]
            shot_type = self.classify_segment(points_after)
            result.append(
                ClassifiedStrike(
                    t=strike.t, x=strike.x, y=strike.y, shot_type=shot_type
                )
            )
        return result
