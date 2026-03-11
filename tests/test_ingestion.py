"""Tests du module d'ingestion."""
import tempfile
from pathlib import Path

import cv2
import numpy as np
import pytest


def test_video_loader_metadata(tmp_path: Path) -> None:
    """Vérifie que VideoLoader ouvre une vidéo et expose les métadonnées."""
    from src.ingestion import VideoLoader

    # Créer une courte vidéo factice (quelques frames)
    video_path = tmp_path / "test.avi"
    fourcc = cv2.VideoWriter_fourcc(*"XVID")
    w, h, fps = 320, 240, 25.0
    out = cv2.VideoWriter(str(video_path), fourcc, fps, (w, h))
    for _ in range(10):
        out.write(np.zeros((h, w, 3), dtype=np.uint8))
    out.release()

    with VideoLoader(video_path) as loader:
        m = loader.metadata
        assert m.width == w
        assert m.height == h
        assert m.fps == fps
        assert m.frame_count == 10
        assert m.duration_seconds == 10.0 / fps


def test_video_loader_frames(tmp_path: Path) -> None:
    """Vérifie que l'itération sur les frames fonctionne."""
    from src.ingestion import VideoLoader

    video_path = tmp_path / "test.avi"
    fourcc = cv2.VideoWriter_fourcc(*"XVID")
    out = cv2.VideoWriter(str(video_path), fourcc, 25.0, (100, 100))
    for _ in range(5):
        out.write(np.zeros((100, 100, 3), dtype=np.uint8))
    out.release()

    with VideoLoader(video_path) as loader:
        frames = list(loader.frames())
    assert len(frames) == 5
    for idx, t, frame in frames:
        assert frame.shape == (100, 100, 3)
        assert 0 <= idx < 5
