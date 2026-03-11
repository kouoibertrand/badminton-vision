#!/usr/bin/env python3
"""
Affiche les informations d'une vidéo (FPS, nombre de frames, résolution, durée).
Usage: python scripts/video_info.py <chemin_video>
"""
import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from src.ingestion import VideoLoader


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python scripts/video_info.py <chemin_video>")
        sys.exit(1)
    path = Path(sys.argv[1])
    if not path.exists():
        print(f"Fichier introuvable: {path}")
        sys.exit(1)
    with VideoLoader(path) as loader:
        m = loader.metadata
        print(f"Vidéo: {m.path}")
        print(f"  Résolution: {m.width} x {m.height}")
        print(f"  FPS: {m.fps}")
        print(f"  Nombre de frames: {m.frame_count}")
        print(f"  Durée: {m.duration_seconds:.2f} s")


if __name__ == "__main__":
    main()
