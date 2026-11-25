"""Export the Elo Validation chart from pre-bout Elo89 forecasts."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping
from functools import cache
from math import fsum
from pathlib import Path

from src.sumo_core.Chii import Chii

from .analysis import DIVISIONS, division_population, winner_selections


WINDOW = 12
SITE_CHART_PATH = Path("ratings-models/ratings/elo-validation/data/elo-validation.csv")


def export_chart_data(ledger: Path, output: Path) -> None:
    """Reproduce the chart from the retained matched-comparison ledger."""
    with ledger.open(newline="", encoding="utf-8") as stream:
        rows = (
            (row["date"], row["population"], int(row["paired_difference"]))
            for row in csv.DictReader(stream)
            if row["primary"] == "True"
        )
        _write_chart_data(rows, output)


def export_production_chart_data(
    forecasts: Iterable[Mapping[str, str]], output: Path
) -> None:
    """Build the site chart from the production replay's existing ledger."""
    _write_chart_data(_matched_results(forecasts), output)


def _matched_results(
    forecasts: Iterable[Mapping[str, str]],
) -> Iterator[tuple[str, str, int]]:
    parse_chii = cache(Chii.from_str)
    for row in forecasts:
        if not row["chii_a"] or not row["chii_b"]:
            continue
        chii_a, chii_b = parse_chii(row["chii_a"]), parse_chii(row["chii_b"])
        elo, chii = winner_selections(float(row["probability_a_wins"]), chii_a, chii_b)
        if elo is None or chii is None:
            continue
        a_won = row["a_won"] == "True"
        yield row["date"], division_population(chii_a, chii_b), int(elo == a_won) - int(chii == a_won)


def _write_chart_data(rows: Iterable[tuple[str, str, int]], output: Path) -> None:
    bouts: Counter[tuple[str, str]] = Counter()
    net_correct: Counter[tuple[str, str]] = Counter()
    for date, division, difference in rows:
        for group in (division, "ALL"):
            bouts[group, date] += 1
            net_correct[group, date] += difference

    dates = sorted(date for group, date in bouts if group == "ALL")
    if len(dates) < WINDOW:
        raise ValueError(f"Expected at least {WINDOW} basho with matched bouts")

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("division", "start", "end", "gap_pp", "bouts"))
        for group in ("ALL", *DIVISIONS):
            label = "All divisions" if group == "ALL" else group.title()
            for stop in range(WINDOW, len(dates) + 1):
                keys = [(group, date) for date in dates[stop - WINDOW:stop]]
                gap = (
                    fsum(100 * net_correct[key] / bouts[key] for key in keys) / WINDOW
                    if all(bouts[key] for key in keys)
                    else None
                )
                writer.writerow((
                    label,
                    keys[0][1],
                    keys[-1][1].replace("/", "-") + "-01",
                    gap,
                    sum(bouts[key] for key in keys),
                ))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    export_chart_data(args.ledger, args.output)


if __name__ == "__main__":
    main()
