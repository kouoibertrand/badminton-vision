"""
Export de l'analyse de jeu : rallyes, frappes, zones, types de coups, statistiques (JSON).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import List

from src.events.rally_segmenter import Rally
from src.events.strike_detector import Strike
from src.analysis.shot_classifier import ClassifiedStrike
from src.analysis.game_stats import GameStats


def _strike_to_dict(s: Strike) -> dict:
    return {"t": s.t, "x": s.x, "y": s.y}


def _rally_to_dict(r: Rally) -> dict:
    return {
        "start_t": r.start_t,
        "end_t": r.end_t,
        "duration_seconds": r.duration_seconds,
        "num_strikes": r.num_strikes,
        "strikes": [_strike_to_dict(s) for s in r.strikes],
    }


def _classified_to_dict(c: ClassifiedStrike) -> dict:
    return {"t": c.t, "x": c.x, "y": c.y, "shot_type": c.shot_type}


def export_game_analysis_json(
    output_path: str | Path,
    rallies: List[Rally],
    classified_strikes: List[ClassifiedStrike],
    stats: GameStats,
    *,
    video_path: str | Path | None = None,
) -> None:
    """
    Écrit l'analyse de jeu en JSON.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "video": str(video_path) if video_path else None,
        "rallies": [_rally_to_dict(r) for r in rallies],
        "classified_strikes": [_classified_to_dict(c) for c in classified_strikes],
        "stats": stats.to_dict(),
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

