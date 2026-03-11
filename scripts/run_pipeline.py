#!/usr/bin/env python3
"""
Pipeline principal : lecture vidéo → détection volant → suivi → trajectoire 2D → analyse de jeu.
Génère : JSON trajectoire + vidéo annotée + JSON analyse (rallyes, frappes, zones, types de coups, stats).
Usage: python scripts/run_pipeline.py <chemin_video> [--output DIR] [--no-video]
"""
import argparse
import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

import cv2
import yaml
from src.ingestion import VideoLoader
from src.detection.shuttle_detector import ShuttleDetector
from src.tracking.shuttle_tracker import ShuttleTracker
from src.export.trajectory_export import export_trajectory_json
from src.export.game_export import export_game_analysis_json
from src.visualization.draw_trajectory import draw_trajectory_on_frame
from src.events.strike_detector import StrikeDetector
from src.events.rally_segmenter import RallySegmenter
from src.analysis.zones import CourtZones
from src.analysis.shot_classifier import ShotClassifier
from src.analysis.game_stats import compute_stats


def load_config(config_path: Path | None) -> dict:
    """Charge la config YAML ou retourne des valeurs par défaut."""
    if config_path and config_path.exists():
        with open(config_path, encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    return {}


def main() -> None:
    parser = argparse.ArgumentParser(description="Badminton Vision - pipeline trajectoire volant")
    parser.add_argument("video", type=Path, help="Chemin vers la vidéo")
    parser.add_argument("--output", "-o", type=Path, default=None, help="Dossier de sortie (défaut: data/outputs)")
    parser.add_argument("--config", "-c", type=Path, default=None, help="Fichier config YAML")
    parser.add_argument("--no-video", action="store_true", help="Ne pas générer la vidéo annotée")
    parser.add_argument("--frame-skip", type=int, default=1, help="Traiter 1 frame sur N (défaut: 1)")
    args = parser.parse_args()

    if not args.video.exists():
        print(f"Fichier introuvable: {args.video}")
        sys.exit(1)

    config = load_config(args.config or project_root / "config" / "default.yaml")
    paths = config.get("paths", {})
    output_dir = Path(args.output or paths.get("output_dir", "data/outputs"))
    output_dir.mkdir(parents=True, exist_ok=True)

    video_cfg = config.get("video", {})
    frame_skip = args.frame_skip or video_cfg.get("frame_skip", 1)

    det_cfg = config.get("detection", {}).get("shuttlecock", {})
    detector = ShuttleDetector(
        hsv_lower=tuple(det_cfg.get("hsv_lower", [0, 0, 200])),
        hsv_upper=tuple(det_cfg.get("hsv_upper", [180, 50, 255])),
        min_radius=det_cfg.get("min_radius", 3),
        max_radius=det_cfg.get("max_radius", 25),
    )
    track_cfg = config.get("tracking", {})
    tracker = ShuttleTracker(
        max_association_distance=float(track_cfg.get("max_association_distance", 80)),
    )

    stem = args.video.stem
    trajectory_path = output_dir / f"{stem}_trajectory.json"
    video_out_path = output_dir / f"{stem}_annotated.mp4" if not args.no_video else None

    with VideoLoader(args.video, frame_skip=frame_skip) as loader:
        meta = loader.metadata
        writer = None
        if video_out_path and not args.no_video:
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            writer = cv2.VideoWriter(
                str(video_out_path),
                fourcc,
                meta.fps / frame_skip,
                (meta.width, meta.height),
            )
        trajectory_so_far = []
        for frame_index, t, frame in loader.frames():
            detections = detector.detect(frame)
            pt = tracker.update(t, detections)
            if pt:
                trajectory_so_far = tracker.trajectory
            frame_vis = draw_trajectory_on_frame(frame.copy(), trajectory_so_far)
            if writer is not None:
                writer.write(frame_vis)

        if writer is not None:
            writer.release()
            print(f"Vidéo annotée : {video_out_path}")

    trajectory = tracker.trajectory
    export_trajectory_json(
        trajectory,
        trajectory_path,
        video_path=args.video,
        fps=meta.fps,
    )
    print(f"Trajectoire JSON : {trajectory_path} ({len(trajectory)} points)")

    # Phase 2 : analyse de jeu (frappes, rallyes, zones, types de coups, stats)
    strike_det = StrikeDetector(min_angle_deg=90.0, min_speed=50.0)
    strikes = strike_det.detect(trajectory)
    segmenter = RallySegmenter(max_gap_seconds=0.5)
    rallies = segmenter.segment(trajectory, strikes)
    court_zones = CourtZones(width=meta.width, height=meta.height)
    shot_classifier = ShotClassifier(frame_height=meta.height)
    classified_strikes = shot_classifier.classify_strikes_with_trajectory(
        trajectory, strikes
    )
    stats = compute_stats(
        rallies, classified_strikes, court_zones, meta.width
    )
    game_analysis_path = output_dir / f"{stem}_game_analysis.json"
    export_game_analysis_json(
        game_analysis_path,
        rallies,
        classified_strikes,
        stats,
        video_path=args.video,
    )
    print(f"Analyse de jeu JSON : {game_analysis_path} ({stats.num_rallies} rallyes, {stats.total_strikes} frappes)")


if __name__ == "__main__":
    main()
