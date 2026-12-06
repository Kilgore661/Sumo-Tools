"""Publish Elo-89's frozen P89 prior as public rating landmarks."""

from __future__ import annotations

from pathlib import Path

from src.analysis.elo89.api import Elo89Artifacts
from src.analysis.elo_model_selection.model import rank_pair
from src.sumo_core.Chii import Chii

from .common import write_csv


INTRODUCTORY_RANKS = ("Y1e", "O1e", "S1e", "K1e", "M1e", "J1e", "Ms1e", "Sd1e", "Jd1e", "Jk1e")


def _check_introductory_ratings(prior: dict[str, float]) -> None:
    landmarks = []
    for rank in INTRODUCTORY_RANKS:
        pair = rank_pair(Chii.from_str(rank))
        if pair not in prior:
            raise ValueError(f"Elo-89 P89 prior has no public landmark for {rank} (key {pair})")
        landmarks.append((rank, prior[pair]))

    for (higher_rank, higher_rating), (lower_rank, lower_rating) in zip(landmarks, landmarks[1:]):
        if not higher_rating > lower_rating:
            raise ValueError(
                "Elo-89 P89 introductory ratings must be strictly descending: "
                f"{higher_rank} ({higher_rating}) must be greater than "
                f"{lower_rank} ({lower_rating})"
            )


def produce_typical_rating_values(*, ratings: Elo89Artifacts, output_root: Path) -> Path:
    _check_introductory_ratings(ratings.prior)
    groups = (
        ("Sanyaku", ((label, f"{label}1") for label in ("Y", "O", "S", "K"))),
        ("Maegashira", ((f"M{number}", f"M{number}") for number in range(1, 18))),
        ("Other", ((label, label) for label in ("J1", "Ms1", "Sd1", "Jd1", "Jd100"))),
    )
    rows = []
    for table_order, (table, labels) in enumerate(groups, start=1):
        for row_order, (label, pair) in enumerate(labels, start=1):
            if pair not in ratings.prior:
                raise ValueError(f"Elo-89 P89 prior has no public landmark for {pair}")
            rows.append(
                {
                    "table": table,
                    "table_order": table_order,
                    "row_order": row_order,
                    "label": label,
                    "rating": round(ratings.prior[pair]),
                    "support_count": 1,
                    "support_chii": pair,
                    "policy": "frozen P89 entrant rating",
                }
            )
    return write_csv(output_root / "typical_rating_values.csv", rows)
