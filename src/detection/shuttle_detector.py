"""
Détection du volant : version simple par couleur (HSV) et forme (contours/cercles).
Interface prête pour remplacer par un modèle (ex. YOLO) plus tard.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

import cv2
import numpy as np


@dataclass
class ShuttleDetection:
    """Une détection de volant : centre (x, y) et rayon estimé."""

    x: float
    y: float
    radius: float
    confidence: float = 1.0


class ShuttleDetector:
    """
    Détecte le volant par seuillage HSV (blanc/jaune) et recherche de cercles/contours.
    """

    def __init__(
        self,
        hsv_lower: tuple[int, int, int] = (0, 0, 200),
        hsv_upper: tuple[int, int, int] = (180, 50, 255),
        min_radius: int = 3,
        max_radius: int = 25,
    ):
        self.hsv_lower = np.array(hsv_lower, dtype=np.uint8)
        self.hsv_upper = np.array(hsv_upper, dtype=np.uint8)
        self.min_radius = min_radius
        self.max_radius = max_radius

    def detect(self, frame_bgr: np.ndarray) -> List[ShuttleDetection]:
        """
        Retourne les détections du volant dans l'image (souvent 0 ou 1, parfois plusieurs).
        """
        hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, self.hsv_lower, self.hsv_upper)
        # Réduire le bruit
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

        contours, _ = cv2.findContours(
            mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        detections: List[ShuttleDetection] = []
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area < 10:
                continue
            (x, y), radius = cv2.minEnclosingCircle(cnt)
            radius = float(radius)
            if self.min_radius <= radius <= self.max_radius:
                # Confiance basée sur circularité
                perimeter = cv2.arcLength(cnt, True)
                if perimeter > 0:
                    circularity = 4 * np.pi * area / (perimeter * perimeter)
                    confidence = min(1.0, circularity)
                else:
                    confidence = 0.5
                detections.append(
                    ShuttleDetection(x=x, y=y, radius=radius, confidence=confidence)
                )
        # Trier par confiance décroissante
        detections.sort(key=lambda d: d.confidence, reverse=True)
        return detections
