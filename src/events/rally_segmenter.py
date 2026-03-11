"""
Segmentation des rallyes : à partir des frappes et de la trajectoire,
définir les intervalles de temps (ou frames) correspondant à chaque rallye.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from src.tracking.shuttle_tracker import TrajectoryPoint
from src.events.strike_detector import Strike, StrikeDetector


@dataclass
class Rally:
    """Un rallye : début, fin, liste des frappes, durée."""

    start_t: float
    end_t: float
    strikes: List[Strike] = field(default_factory=list)
    num_strikes: int = 0

    @property
    def duration_seconds(self) -> float:
        return self.end_t - self.start_t


class RallySegmenter:
    """
    Segmente la trajectoire en rallyes.
    Règle simple : on perd le volant (trou dans la trajectoire) = fin de rallye.
    Sinon un rallye = du premier point au dernier, ou entre deux "trous".
    """

    def __init__(self, max_gap_seconds: float = 0.5):
        """
        Args:
            max_gap_seconds: Si l'écart entre deux points consécutifs dépasse ce seuil,
                on considère une coupure (fin de rallye / début suivant).
        """
        self.max_gap_seconds = max_gap_seconds

    def segment(
        self,
        trajectory: List[TrajectoryPoint],
        strikes: List[Strike],
    ) -> List[Rally]:
        """
        Découpe la trajectoire en rallyes selon les trous (perte du volant).
        Puis associe les frappes à chaque rallye.
        """
        if not trajectory:
            return []
        trajectory_sorted = sorted(trajectory, key=lambda p: p.t)
        rallies: List[Rally] = []
        segment_start_t = trajectory_sorted[0].t
        segment_strikes: List[Strike] = []
        for i in range(1, len(trajectory_sorted)):
            dt = trajectory_sorted[i].t - trajectory_sorted[i - 1].t
            if dt > self.max_gap_seconds:
                # Fin du rallye courant
                end_t = trajectory_sorted[i - 1].t
                segment_strikes = [s for s in strikes if segment_start_t <= s.t <= end_t]
                rallies.append(
                    Rally(
                        start_t=segment_start_t,
                        end_t=end_t,
                        strikes=segment_strikes,
                        num_strikes=len(segment_strikes),
                    )
                )
                segment_start_t = trajectory_sorted[i].t
        # Dernier segment
        end_t = trajectory_sorted[-1].t
        segment_strikes = [s for s in strikes if segment_start_t <= s.t <= end_t]
        rallies.append(
            Rally(
                start_t=segment_start_t,
                end_t=end_t,
                strikes=segment_strikes,
                num_strikes=len(segment_strikes),
            )
        )
        return rallies
