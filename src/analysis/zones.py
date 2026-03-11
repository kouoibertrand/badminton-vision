"""
Découpage du terrain en zones (grille) et attribution (x, y) -> zone.
Coordonnées en pixels image ; la grille est définie en proportion (0–1) puis projetée.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

# Grille classique badminton : 6 zones (2 colonnes x 3 lignes)
# zone_id: 0=arrière gauche, 1=arrière droit, 2=centre gauche, 3=centre droit, 4=avant gauche, 5=avant droit
NUM_ZONES = 6
ZONE_NAMES = [
    "arrière gauche",
    "arrière droit",
    "centre gauche",
    "centre droit",
    "avant gauche",
    "avant droit",
]


@dataclass
class CourtZones:
    """
    Définit une grille de zones sur l'image (rectangle).
    (x, y) en pixels ; x_normalized, y_normalized dans [0, 1] (0 = gauche/haut, 1 = droite/bas).
    """

    width: int
    height: int
    # Optionnel : offset/marge si le terrain ne remplit pas toute l'image
    margin_left: float = 0.0
    margin_top: float = 0.0
    margin_right: float = 0.0
    margin_bottom: float = 0.0

    def pixel_to_normalized(self, x: float, y: float) -> Tuple[float, float]:
        """Convertit (x, y) pixels en (x_norm, y_norm) dans [0, 1]."""
        w = self.width - self.margin_left - self.margin_right
        h = self.height - self.margin_top - self.margin_bottom
        if w <= 0 or h <= 0:
            return (0.5, 0.5)
        xn = (x - self.margin_left) / w
        yn = (y - self.margin_top) / h
        return (max(0.0, min(1.0, xn)), max(0.0, min(1.0, yn)))

    def zone_id(self, x: float, y: float) -> int:
        """
        Retourne l'identifiant de zone (0..5) pour un point (x, y) en pixels.
        Grille 2 colonnes x 3 lignes : colonne par x (gauche/droite), ligne par y (arrière / centre / avant).
        """
        xn, yn = self.pixel_to_normalized(x, y)
        col = 0 if xn < 0.5 else 1
        row = 0 if yn < 1.0 / 3 else (1 if yn < 2.0 / 3 else 2)
        return row * 2 + col

    def zone_name(self, zone_id: int) -> str:
        return ZONE_NAMES[zone_id] if 0 <= zone_id < NUM_ZONES else "inconnu"
