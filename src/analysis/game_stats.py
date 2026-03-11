"""
Statistiques de jeu agrégées : par "joueur" (côté terrain), zones, types de coups, longueur des rallyes.
En Phase 2 on n'a pas la détection joueurs : on utilise la position x (gauche/droite) comme proxy.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List

from src.events.strike_detector import Strike
from src.events.rally_segmenter import Rally
from src.analysis.zones import CourtZones, ZONE_NAMES, NUM_ZONES
from src.analysis.shot_classifier import ClassifiedStrike


@dataclass
class GameStats:
    """Statistiques agrégées d'un match (ou d'une vidéo)."""

    num_rallies: int = 0
    total_strikes: int = 0
    rally_durations_seconds: List[float] = field(default_factory=list)
    strikes_per_rally: List[int] = field(default_factory=list)
    # Par zone (id 0..5) : nombre de frappes
    zone_counts: Dict[int, int] = field(default_factory=lambda: defaultdict(int))
    # Par type de coup : nombre
    shot_type_counts: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    # Par "côté" (left=0, right=1) : nombre de frappes (proxy joueur)
    side_counts: Dict[int, int] = field(default_factory=lambda: defaultdict(int))

    @property
    def avg_rally_duration(self) -> float:
        if not self.rally_durations_seconds:
            return 0.0
        return sum(self.rally_durations_seconds) / len(self.rally_durations_seconds)

    @property
    def avg_strikes_per_rally(self) -> float:
        if not self.strikes_per_rally:
            return 0.0
        return sum(self.strikes_per_rally) / len(self.strikes_per_rally)

    def to_dict(self) -> dict:
        return {
            "num_rallies": self.num_rallies,
            "total_strikes": self.total_strikes,
            "avg_rally_duration_seconds": round(self.avg_rally_duration, 2),
            "avg_strikes_per_rally": round(self.avg_strikes_per_rally, 2),
            "zone_counts": dict(self.zone_counts),
            "zone_names": {
                str(k): ZONE_NAMES[k] for k in range(NUM_ZONES) if k in self.zone_counts
            },
            "shot_type_counts": dict(self.shot_type_counts),
            "side_counts": {"left": self.side_counts.get(0, 0), "right": self.side_counts.get(1, 0)},
        }


def compute_stats(
    rallies: List[Rally],
    classified_strikes: List[ClassifiedStrike],
    court_zones: CourtZones,
    frame_width: int,
) -> GameStats:
    """
    Calcule les statistiques à partir des rallyes, des frappes classifiées et des zones.
    Côté gauche/droite : x < frame_width/2 -> left (0), sinon right (1).
    """
    stats = GameStats()
    stats.num_rallies = len(rallies)
    for r in rallies:
        stats.rally_durations_seconds.append(r.duration_seconds)
        stats.strikes_per_rally.append(r.num_strikes)
        stats.total_strikes += r.num_strikes
    for cs in classified_strikes:
        zone_id = court_zones.zone_id(cs.x, cs.y)
        stats.zone_counts[zone_id] += 1
        stats.shot_type_counts[cs.shot_type] += 1
        side = 0 if cs.x < frame_width / 2 else 1
        stats.side_counts[side] += 1
    return stats
