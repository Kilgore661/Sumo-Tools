from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from src.analysis.elo89.api import Elo89Artifacts
from src.analysis.surprises.producer import (
    SurpriseThresholds,
    build_observations,
    classify_surprise,
    produce_surprises,
)


def ledger_row(
    *, date: str, day: int, a: int, b: int, probability: float, a_won: bool
) -> dict[str, str]:
    residual = float(a_won) - probability
    return {
        "date": date,
        "day": str(day),
        "rikishi_a": str(a),
        "rikishi_b": str(b),
        "chii_a": "M1e",
        "chii_b": "M1w",
        "probability_a_wins": str(probability),
        "a_won": str(a_won),
        "k_a": "15",
        "k_b": "15",
        "delta_a": str(15 * residual),
        "delta_b": str(-15 * residual),
    }


def thresholds() -> SurpriseThresholds:
    return SurpriseThresholds(
        division="makuuchi",
        fight_number=5,
        observation_count=100,
        negative_astonishing=-3.0,
        negative_exceptional=-2.0,
        negative_notable=-1.0,
        positive_notable=1.0,
        positive_exceptional=2.0,
        positive_astonishing=3.0,
    )


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (-3.0, ("astonishing", "negative", -3, "Astonishingly disappointing")),
        (-2.5, ("exceptional", "negative", -2, "Exceptionally disappointing")),
        (-1.5, ("notable", "negative", -1, "Notably disappointing")),
        (0.0, ("", "", 0, "")),
        (1.5, ("notable", "positive", 1, "Notably good")),
        (2.5, ("exceptional", "positive", 2, "Exceptionally good")),
        (3.0, ("astonishing", "positive", 3, "Astonishingly good")),
    ],
)
def test_classify_surprise_returns_strongest_signed_level(value, expected):
    assert classify_surprise(value, thresholds()) == expected


def test_build_observations_uses_rated_fight_count_not_calendar_day():
    ledger = [
        ledger_row(date="1989/01", day=1, a=1, b=2, probability=0.5, a_won=True),
        ledger_row(date="1989/01", day=3, a=1, b=3, probability=0.4, a_won=False),
    ]
    rows = build_observations(ledger, epoch="1989/01")
    target = next(row for row in rows if row.rikishi_id == 1 and row.fight_number == 2)
    assert target.calendar_day == 3
    assert target.wins == 1
    assert target.expected_wins == pytest.approx(0.9)
    assert target.surprise == pytest.approx(0.1)


def test_producer_does_not_publish_a_classification_before_five_rated_fights(
    tmp_path: Path,
):
    ledger = tuple(
        ledger_row(
            date="1989/01",
            day=day,
            a=1,
            b=100 + day,
            probability=0.5,
            a_won=True,
        )
        for day in range(1, 5)
    )
    ratings = Elo89Artifacts(
        root=tmp_path / "elo89",
        manifest={"model_id": "elo-89", "history": {}},
        prior={},
        basho_start_ratings={},
        day_end_ratings={},
        basho_end_ratings={},
        bout_ledger=ledger,
    )

    run = produce_surprises(ratings=ratings, output_root=tmp_path / "surprises")

    assert run.measurement("1989/01", 1) is None
    assert run.thresholds == {}


def test_producer_writes_thresholds_measurements_and_manifest(tmp_path: Path):
    ledger = tuple(
        ledger_row(
            date="1989/01",
            day=day,
            a=1,
            b=100 + day,
            probability=0.25 + day / 100,
            a_won=day % 2 == 1,
        )
        for day in range(1, 6)
    )
    ratings = Elo89Artifacts(
        root=tmp_path / "elo89",
        manifest={"model_id": "elo-89", "history": {"start": "1989/01", "end": "1989/01"}},
        prior={},
        basho_start_ratings={},
        day_end_ratings={},
        basho_end_ratings={},
        bout_ledger=ledger,
    )
    output = tmp_path / "surprises"
    run = produce_surprises(ratings=ratings, output_root=output)

    assert run.measurement("1989/01", 1).fight_number == 5
    assert (output / "thresholds.csv").is_file()
    assert (output / "measurements.csv").is_file()
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["levels"]["astonishing"] == "outside the central 99 percent"
    with (output / "measurements.csv").open(newline="", encoding="utf-8") as stream:
        fields = csv.DictReader(stream).fieldnames
    assert fields is not None and {"surprise", "level", "signed_tier", "label"} <= set(fields)
