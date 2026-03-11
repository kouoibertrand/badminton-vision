"""
Suivi du volant : association frame à frame des détections (plus filtre de Kalman 2D).
Produit une trajectoire 2D (t, x, y).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

import numpy as np

from src.detection.shuttle_detector import ShuttleDetection


@dataclass
class TrajectoryPoint:
    """Un point de la trajectoire (temps en secondes, position en pixels)."""

    t: float
    x: float
    y: float


@dataclass
class ShuttleTrackerState:
    """État interne du tracker (position prédite, vitesse, etc.)."""

    x: float
    y: float
    vx: float
    vy: float
    last_t: float
    lost_frames: int = 0


class ShuttleTracker:
    """
    Associe les détections frame à frame (plus proche voisin dans un rayon max)
    et maintient une estimation de vitesse pour prédire la position suivante.
    """

    def __init__(self, max_association_distance: float = 80.0):
        self.max_association_distance = max_association_distance
        self._state: Optional[ShuttleTrackerState] = None
        self._trajectory: List[TrajectoryPoint] = []
        self._max_lost_frames = 5  # après N frames sans détection, on reset

    def update(self, t: float, detections: List[ShuttleDetection]) -> Optional[TrajectoryPoint]:
        """
        Met à jour le tracker avec les détections de la frame courante.
        Retourne le point ajouté à la trajectoire (ou None si pas de mise à jour).
        """
        if not detections:
            if self._state is not None:
                self._state.lost_frames += 1
                if self._state.lost_frames >= self._max_lost_frames:
                    self._state = None
            return None

        if self._state is None:
            # Première détection : prendre la meilleure (première après tri par confiance)
            d = detections[0]
            self._state = ShuttleTrackerState(
                x=d.x, y=d.y, vx=0.0, vy=0.0, last_t=t, lost_frames=0
            )
            pt = TrajectoryPoint(t=t, x=d.x, y=d.y)
            self._trajectory.append(pt)
            return pt

        # Prédiction simple : position + vitesse * dt
        dt = t - self._state.last_t
        if dt <= 0:
            dt = 1e-6
        pred_x = self._state.x + self._state.vx * dt
        pred_y = self._state.y + self._state.vy * dt

        # Associer la détection la plus proche de la prédiction
        best_d: Optional[ShuttleDetection] = None
        best_dist = self.max_association_distance**2
        for d in detections:
            dist_sq = (d.x - pred_x) ** 2 + (d.y - pred_y) ** 2
            if dist_sq < best_dist:
                best_dist = dist_sq
                best_d = d

        if best_d is None:
            self._state.lost_frames += 1
            if self._state.lost_frames >= self._max_lost_frames:
                self._state = None
            return None

        # Mise à jour état : nouvelle position et vitesse estimée
        new_vx = (best_d.x - self._state.x) / dt if dt > 0 else self._state.vx
        new_vy = (best_d.y - self._state.y) / dt if dt > 0 else self._state.vy
        self._state = ShuttleTrackerState(
            x=best_d.x,
            y=best_d.y,
            vx=new_vx,
            vy=new_vy,
            last_t=t,
            lost_frames=0,
        )
        pt = TrajectoryPoint(t=t, x=best_d.x, y=best_d.y)
        self._trajectory.append(pt)
        return pt

    @property
    def trajectory(self) -> List[TrajectoryPoint]:
        """Liste des points de la trajectoire (t, x, y)."""
        return self._trajectory.copy()

    def reset(self) -> None:
        """Réinitialise le tracker (nouvelle séquence)."""
        self._state = None
        self._trajectory = []
