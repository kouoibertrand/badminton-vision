"""
Chargeur vidéo : lecture de vidéos via OpenCV, métadonnées et itération sur les frames.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

import cv2
import numpy as np


@dataclass
class VideoMetadata:
    """Métadonnées d'une vidéo."""

    path: Path
    width: int
    height: int
    fps: float
    frame_count: int
    duration_seconds: float

    @property
    def shape(self) -> tuple[int, int, int]:
        """(height, width, channels)."""
        return (self.height, self.width, 3)


class VideoLoader:
    """
    Charge une vidéo et permet d'itérer sur les frames (éventuellement sous-échantillonnées).
    """

    def __init__(self, path: str | Path, frame_skip: int = 1):
        """
        Args:
            path: Chemin vers le fichier vidéo.
            frame_skip: Ne traiter qu'une frame sur frame_skip (1 = toutes).
        """
        self.path = Path(path)
        self.frame_skip = max(1, frame_skip)
        self._cap: cv2.VideoCapture | None = None
        self._metadata: VideoMetadata | None = None

    def open(self) -> VideoMetadata:
        """Ouvre la vidéo et retourne les métadonnées."""
        self._cap = cv2.VideoCapture(str(self.path))
        if not self._cap.isOpened():
            raise IOError(f"Impossible d'ouvrir la vidéo: {self.path}")
        width = int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = self._cap.get(cv2.CAP_PROP_FPS) or 25.0
        frame_count = int(self._cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration_seconds = frame_count / fps if fps > 0 else 0.0
        self._metadata = VideoMetadata(
            path=self.path,
            width=width,
            height=height,
            fps=fps,
            frame_count=frame_count,
            duration_seconds=duration_seconds,
        )
        return self._metadata

    @property
    def metadata(self) -> VideoMetadata:
        """Métadonnées (ouvre la vidéo si nécessaire)."""
        if self._metadata is None:
            self.open()
        assert self._metadata is not None
        return self._metadata

    def close(self) -> None:
        """Ferme le flux vidéo."""
        if self._cap is not None:
            self._cap.release()
            self._cap = None

    def __enter__(self) -> "VideoLoader":
        self.open()
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def frames(self) -> Iterator[tuple[int, float, np.ndarray]]:
        """
        Itère sur les frames (avec sous-échantillonnage).

        Yields:
            (frame_index, timestamp_seconds, frame_bgr)
        """
        if self._cap is None or not self._cap.isOpened():
            self.open()
        cap = self._cap
        meta = self.metadata
        frame_index = 0
        while True:
            ret, frame = cap.read()
            if not ret or frame is None:
                break
            if (frame_index % self.frame_skip) == 0:
                t = frame_index / meta.fps
                yield frame_index, t, frame
            frame_index += 1

    def get_frame(self, frame_index: int) -> np.ndarray | None:
        """Retourne une frame par son index, ou None si hors limites."""
        if self._cap is None:
            self.open()
        self._cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
        ret, frame = self._cap.read()
        return frame if ret else None
