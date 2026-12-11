"""Produce the makuuchi bout-probability surfaces for the Research page."""

from __future__ import annotations

import json
from pathlib import Path

from src.analysis.elo89.api import DayEndRatings
from src.analysis.probability.pairwise_matrix.model import (
    PairwiseSnapshot,
    RikishiRating,
    SortOrder,
    build_snapshot,
    win_probability,
)
from src.analysis.probability.pairwise_matrix.render import (
    EVEN_COLOR,
    LOSS_COLOR,
    WIN_COLOR,
    color_strength,
)
from src.sumo_core.BasicEnums import Division
from src.sumo_core.History import Date, History


SURFACE_ARTIFACT_ID = "divisional_comparison_surface"
SURFACE_PATH = "research/divisional-comparison-surface/data/surfaces.json"
SURFACE_PRODUCER = __name__


def produce_divisional_comparison(
    *, history: History, day_end_ratings: DayEndRatings, q: float, output_path: Path,
) -> Path:
    nominal = PairwiseSnapshot(
        basho="", latest_day=0, division="makuuchi", q=q,
        rikishi=tuple(
            RikishiRating(i + 1, f"Rikishi {i + 1}", "", i + 1, 2600 - 400 * i / 41)
            for i in range(42)
        ),
    )
    surfaces = [_surface(nominal, key="nominal", label="Evenly spaced ratings", order="rating")]
    examples = (
        (Date.from_ints(1990, 5), 15, "may-1990", "rating"),
        (Date.from_ints(2026, 11), 2, "november-2026", "chii"),
    )
    included = set()
    for date, day, key, order in examples:
        if date in history and str(day) in day_end_ratings.get(str(date), {}):
            snapshot = _snapshot(history, day_end_ratings, date, day, q=q)
            surfaces.append(_surface(snapshot, key=key, label=f"{date} · Day {day}", order=order))
            included.add((date, day))

    for date in sorted(history, reverse=True):
        days = day_end_ratings.get(str(date), {})
        if not days:
            continue
        day = max(map(int, days))
        if (date, day) not in included:
            snapshot = _snapshot(history, day_end_ratings, date, day, q=q)
            surfaces.append(_surface(snapshot, key="latest", label=f"{date} · Day {day} (latest)", order="rating"))
        break

    output_path.parent.mkdir(parents=True, exist_ok=True)
    colorscale = [[0, _palette_endpoint(LOSS_COLOR)], [0.5, EVEN_COLOR], [1, _palette_endpoint(WIN_COLOR)]]
    output_path.write_text(json.dumps({"colorscale": colorscale, "surfaces": surfaces}, allow_nan=False), encoding="utf-8")
    return output_path


def _snapshot(history: History, ratings: DayEndRatings, date: Date, day: int, *, q: float) -> PairwiseSnapshot:
    return build_snapshot(
        basho=date, latest_day=day, banzuke=history[date].banzuke,
        ratings=ratings[str(date)][str(day)], division=Division.MAKUUCHI, q=q,
    )


def _surface(snapshot: PairwiseSnapshot, *, key: str, label: str, order: SortOrder) -> dict:
    rows = snapshot.ordered("chii")
    index = {row.rikishi_id: i for i, row in enumerate(rows)}
    return {
        "id": key,
        "label": label,
        "default_order": order,
        "rikishi": [{"shikona": row.shikona, "chii": row.chii, "rating": row.rating} for row in rows],
        "rating_order": [index[row.rikishi_id] for row in snapshot.ordered("rating")],
        "probabilities": [
            [round(win_probability(row.rating, column.rating, q=snapshot.q), 8) for column in rows]
            for row in rows
        ],
    }


def _palette_endpoint(color: str) -> str:
    strength = color_strength(1)
    values = [
        round(int(EVEN_COLOR[i:i + 2], 16) * (1 - strength) + int(color[i:i + 2], 16) * strength)
        for i in (1, 3, 5)
    ]
    return "#" + "".join(f"{value:02x}" for value in values)
