"""
Détection des frappes à partir de la trajectoire du volant.
Heuristique : changement de direction net (inversion de la vitesse) = frappe.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

from src.tracking.shuttle_tracker import TrajectoryPoint


@dataclass
class Strike:
    """Une frappe : instant et position du volant."""

    t: float
    x: float
    y: float
    frame_index: int | None = None  # optionnel si on a le mapping t -> frame


def _velocity(p_prev: TrajectoryPoint, p_next: TrajectoryPoint) -> tuple[float, float]:
    dt = p_next.t - p_prev.t
    if dt <= 0:
        return (0.0, 0.0)
    return ((p_next.x - p_prev.x) / dt, (p_next.y - p_prev.y) / dt)


class StrikeDetector:
    """
    Détecte les frappes par changement de direction (angle entre vitesses avant/après).
    """

    def __init__(self, min_angle_deg: float = 90.0, min_speed: float = 50.0):
        """
        Args:
            min_angle_deg: Angle minimal (degrés) entre vitesse avant et après pour compter une frappe.
            min_speed: Vitesse minimale (px/s) pour éviter les faux positifs (bruit).
        """
        self.min_angle_deg = min_angle_deg
        self.min_speed = min_speed

    def detect(self, trajectory: List[TrajectoryPoint]) -> List[Strike]:
        """
        Retourne la liste des frappes détectées sur la trajectoire.
        Utilise une fenêtre glissante : vitesse avant vs après chaque point.
        """
        import math

        if len(trajectory) < 5:
            return []
        strikes: List[Strike] = []
        window = 3  # points avant/après pour estimer la vitesse
        min_angle_rad = math.radians(self.min_angle_deg)
        for i in range(window, len(trajectory) - window):
            p = trajectory[i]
            v_before = _velocity(trajectory[i - window], trajectory[i])
            v_after = _velocity(trajectory[i], trajectory[i + window])
            speed_before = math.hypot(v_before[0], v_before[1])
            speed_after = math.hypot(v_after[0], v_after[1])
            if speed_before < self.min_speed or speed_after < self.min_speed:
                continue
            # Angle entre v_before et -v_after (inversion = frappe)
            dot = v_before[0] * (-v_after[0]) + v_before[1] * (-v_after[1])
            norm = speed_before * speed_after
            if norm <= 0:
                continue
            cos_angle = max(-1.0, min(1.0, dot / norm))
            angle = math.acos(cos_angle)
            if angle >= min_angle_rad:
                strikes.append(Strike(t=p.t, x=p.x, y=p.y))
        return strikes
