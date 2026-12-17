from __future__ import annotations

import csv
from pathlib import Path

import pytest

from src.analysis.surprises.explore import (
    distribution_rows,
    division_from_chii,
    candidate_label,
    load_observations,
    quantile,
    review_rows,
    validate_epoch,
)


LEDGER_COLUMNS = [
    "date", "day", "rikishi_a", "rikishi_b", "chii_a", "chii_b",
    "probability_a_wins", "a_won", "k_a", "k_b", "delta_a", "delta_b",
]


def _write_ledger(path: Path) -> None:
    rows = [
        ["2020/01", 1, 1, 2, "M1e", "M1w", 0.6, "True", 15, 15, 6, -6],
        ["2020/01", 2, 1, 3, "M1e", "K1e", 0.4, "False", 15, 10, -6, 4],
        ["2020/01", 2, 2, 4, "M1w", "M2e", 0.7, "True", 15, 15, 4.5, -4.5],
    ]
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(LEDGER_COLUMNS)
        writer.writerows(rows)


@pytest.mark.parametrize(
    ("chii", "division"),
    [("Y1e", "makuuchi"), ("M17w", "makuuchi"), ("J1e", "juryo"),
     ("Ms1e", "makushita"), ("Sd1e", "sandanme"),
     ("Jd1e", "jonidan"), ("Jk1e", "jonokuchi")],
)
def test_division_from_chii(chii, division):
    assert division_from_chii(chii) == division


def test_quantile_uses_linear_interpolation():
    assert quantile([0.0, 10.0], 0.25) == pytest.approx(2.5)


@pytest.mark.parametrize(
    ("percentile", "label"),
    [(0.025, "exceptional_negative"), (0.026, "notable_negative"),
     (0.05, "notable_negative"), (0.5, ""),
     (0.95, "notable_positive"), (0.974, "notable_positive"),
     (0.975, "exceptional_positive")],
)
def test_candidate_label_uses_nested_combined_tail_bands(percentile, label):
    assert candidate_label(percentile) == label


def test_epoch_validation():
    assert validate_epoch("1989/01") == "1989/01"
    with pytest.raises(ValueError, match="YYYY/MM"):
        validate_epoch("1989-01")


def test_load_observations_sums_actual_minus_expected_after_each_rated_fight(tmp_path):
    ledger = tmp_path / "ledger.csv"
    _write_ledger(ledger)
    rows = load_observations(
        ledger,
        division="makuuchi",
        epoch="2020/01",
        names={("2020/01", 1): "One"},
    )
    target = next(row for row in rows if row.rikishi_id == 1 and row.fight_number == 2)
    assert target.shikona == "One"
    assert target.wins == 1
    assert target.losses == 1
    assert target.expected_wins == pytest.approx(1.0)
    assert target.surprise == pytest.approx(0.0)
    assert target.rating_delta_audit == pytest.approx(0.0)
    assert target.calendar_day == 2

    second = next(row for row in rows if row.rikishi_id == 2 and row.fight_number == 2)
    assert second.rated_bouts == 2
    assert second.calendar_day == 2

    only_day_two = next(row for row in rows if row.rikishi_id == 4)
    assert only_day_two.fight_number == 1
    assert only_day_two.calendar_day == 2


def test_distributions_compare_equal_rated_fight_counts(tmp_path):
    ledger = tmp_path / "ledger.csv"
    _write_ledger(ledger)
    observations = load_observations(ledger, division="makuuchi", epoch="2020/01")
    rows = distribution_rows(observations, division="makuuchi", start_fight=2)
    counts = {row["cohort"]: row["observation_count"] for row in rows}
    assert counts == {"rated_fight_count": 2}
    assert rows[0]["fight_number"] == 2
    assert rows[0]["per_fight_q0.5"] == pytest.approx(rows[0]["q0.5"] / 2)


def test_review_sheet_contains_independent_record_candidates(tmp_path):
    ledger = tmp_path / "ledger.csv"
    _write_ledger(ledger)
    observations = load_observations(ledger, division="makuuchi", epoch="2020/01")
    rows = review_rows(observations, division="makuuchi", start_fight=2, count=1)
    assert rows
    assert any("most_wins" in row["review_reasons"] for row in rows)


def test_lower_division_endpoints_stop_at_ordinary_seven_fights(tmp_path):
    ledger = tmp_path / "ledger.csv"
    with ledger.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(LEDGER_COLUMNS)
        for day in range(1, 9):
            writer.writerow(
                ["2020/01", day, 1, 100 + day, "Ms1e", f"Ms{day + 1}e",
                 0.5, "True", 35, 35, 17.5, -17.5]
            )
    rows = load_observations(ledger, division="makushita", epoch="2020/01")
    rikishi_rows = [row for row in rows if row.rikishi_id == 1]
    assert max(row.fight_number for row in rikishi_rows) == 7
