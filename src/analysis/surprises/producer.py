"""Produce reusable Elo-89 surprise measurements and empirical thresholds."""

from __future__ import annotations

from bisect import bisect_left, bisect_right
import csv
from dataclasses import asdict, dataclass
import json
import math
from pathlib import Path

from src.analysis.elo89.api import Elo89Artifacts

from .explore import MAX_FIGHTS, division_from_chii, quantile, validate_epoch


MIN_RATED_FIGHTS = 5


THRESHOLD_FIELDS = (
    "division", "fight_number", "observation_count",
    "negative_astonishing", "negative_exceptional", "negative_notable",
    "positive_notable", "positive_exceptional", "positive_astonishing",
)
MEASUREMENT_FIELDS = (
    "date", "division", "rikishi_id", "chii", "fight_number", "calendar_day",
    "wins", "losses", "expected_wins", "surprise", "empirical_percentile",
    "level", "direction", "signed_tier", "label",
)


@dataclass(frozen=True)
class _Bout:
    day: int
    won: int
    expected: float


@dataclass(frozen=True)
class _Observation:
    date: str
    division: str
    rikishi_id: int
    chii: str
    fight_number: int
    calendar_day: int
    wins: int
    losses: int
    expected_wins: float
    surprise: float


@dataclass(frozen=True)
class SurpriseThresholds:
    division: str
    fight_number: int
    observation_count: int
    negative_astonishing: float
    negative_exceptional: float
    negative_notable: float
    positive_notable: float
    positive_exceptional: float
    positive_astonishing: float


@dataclass(frozen=True)
class SurpriseMeasurement:
    date: str
    division: str
    rikishi_id: int
    chii: str
    fight_number: int
    calendar_day: int
    wins: int
    losses: int
    expected_wins: float
    surprise: float
    empirical_percentile: float
    level: str
    direction: str
    signed_tier: int
    label: str

    def basho_results_fields(self) -> dict[str, object]:
        return {
            "surprise_label": self.label,
            "surprise_level": self.level,
            "surprise_direction": self.direction,
            "surprise_tier": self.signed_tier,
            "surprise_score": f"{self.surprise:.3f}",
            "surprise_percentile": f"{self.empirical_percentile:.6f}",
            "surprise_rated_fights": self.fight_number,
            "surprise_latest_day": self.calendar_day,
        }


@dataclass(frozen=True)
class SurpriseArtifacts:
    measurements: dict[tuple[str, int], SurpriseMeasurement]
    thresholds: dict[tuple[str, int], SurpriseThresholds]
    paths: tuple[Path, ...]

    def measurement(self, date, rikishi) -> SurpriseMeasurement | None:
        return self.measurements.get((str(date), int(rikishi)))


def produce_surprises(
    *, ratings: Elo89Artifacts, output_root: Path, epoch: str = "1989/01"
) -> SurpriseArtifacts:
    """Calculate, persist and return one surprise run from saved Elo-89 bouts."""
    epoch = validate_epoch(epoch)
    observations = build_observations(ratings.bout_ledger, epoch=epoch)
    thresholds = build_thresholds(observations)
    measurements = classify_latest_observations(observations, thresholds)
    output_root.mkdir(parents=True, exist_ok=True)
    threshold_path = output_root / "thresholds.csv"
    measurement_path = output_root / "measurements.csv"
    manifest_path = output_root / "manifest.json"
    _write_csv(threshold_path, (asdict(row) for row in thresholds.values()), THRESHOLD_FIELDS)
    _write_csv(measurement_path, (asdict(row) for row in measurements.values()), MEASUREMENT_FIELDS)
    manifest_path.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "analysis": "elo89-surprise-measurements",
                "model_id": ratings.manifest.get("model_id"),
                "epoch": epoch,
                "history": ratings.manifest.get("history"),
                "coordinate": "completed rated fights",
                "minimum_rated_fights": MIN_RATED_FIGHTS,
                "reference": "empirical division-and-fight-count distributions",
                "levels": {
                    "notable": "outside the central 90 percent",
                    "exceptional": "outside the central 95 percent",
                    "astonishing": "outside the central 99 percent",
                },
                "rated_results_only": True,
                "counts": {
                    "observations": len(observations),
                    "thresholds": len(thresholds),
                    "measurements": len(measurements),
                },
                "files": {
                    "thresholds": threshold_path.name,
                    "measurements": measurement_path.name,
                },
            },
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )
    return SurpriseArtifacts(
        measurements=measurements,
        thresholds=thresholds,
        paths=(manifest_path, threshold_path, measurement_path),
    )


def build_observations(
    ledger: tuple[dict[str, str], ...] | list[dict[str, str]], *, epoch: str
) -> tuple[_Observation, ...]:
    """Build cumulative observations after every eligible rated fight."""
    epoch = validate_epoch(epoch)
    contributions: dict[tuple[str, str, int], list[_Bout]] = {}
    metadata: dict[tuple[str, str, int], str] = {}
    represented_dates: set[str] = set()
    for row in ledger:
        date = row["date"]
        if date < epoch:
            continue
        day = int(row["day"])
        probability_a = float(row["probability_a_wins"])
        if not math.isfinite(probability_a) or not 0.0 <= probability_a <= 1.0:
            raise ValueError(f"Invalid Elo-89 probability at {date} Day {day}")
        a_won_text = row["a_won"].strip().lower()
        if a_won_text not in {"true", "false"}:
            raise ValueError(f"Invalid Elo-89 result at {date} Day {day}: {row['a_won']!r}")
        a_won = 1 if a_won_text == "true" else 0
        for side, won, expected in (
            ("a", a_won, probability_a),
            ("b", 1 - a_won, 1.0 - probability_a),
        ):
            chii = row[f"chii_{side}"]
            division = division_from_chii(chii)
            rikishi_id = int(row[f"rikishi_{side}"])
            key = date, division, rikishi_id
            previous = metadata.setdefault(key, chii)
            if previous != chii:
                raise ValueError(f"Chii changed within basho for {date}/{rikishi_id}")
            contributions.setdefault(key, []).append(_Bout(day, won, expected))
            represented_dates.add(date)
    if epoch not in represented_dates:
        raise ValueError(f"Surprise epoch {epoch} is absent from the Elo-89 ledger")

    observations: list[_Observation] = []
    for (date, division, rikishi_id), bouts in sorted(contributions.items()):
        bouts.sort(key=lambda bout: bout.day)
        if len({bout.day for bout in bouts}) != len(bouts):
            raise ValueError(f"Multiple rated fights on one day for {date}/{rikishi_id}")
        for fight_number, latest in enumerate(bouts[:MAX_FIGHTS[division]], 1):
            included = bouts[:fight_number]
            wins = sum(bout.won for bout in included)
            expected_wins = sum(bout.expected for bout in included)
            observations.append(
                _Observation(
                    date=date,
                    division=division,
                    rikishi_id=rikishi_id,
                    chii=metadata[(date, division, rikishi_id)],
                    fight_number=fight_number,
                    calendar_day=latest.day,
                    wins=wins,
                    losses=fight_number - wins,
                    expected_wins=expected_wins,
                    surprise=wins - expected_wins,
                )
            )
    return tuple(observations)


def build_thresholds(
    observations: tuple[_Observation, ...] | list[_Observation],
) -> dict[tuple[str, int], SurpriseThresholds]:
    grouped: dict[tuple[str, int], list[float]] = {}
    for row in observations:
        if row.fight_number < MIN_RATED_FIGHTS:
            continue
        grouped.setdefault((row.division, row.fight_number), []).append(row.surprise)
    result = {}
    for (division, fight_number), values in sorted(grouped.items()):
        result[(division, fight_number)] = SurpriseThresholds(
            division=division,
            fight_number=fight_number,
            observation_count=len(values),
            negative_astonishing=quantile(values, 0.005),
            negative_exceptional=quantile(values, 0.025),
            negative_notable=quantile(values, 0.05),
            positive_notable=quantile(values, 0.95),
            positive_exceptional=quantile(values, 0.975),
            positive_astonishing=quantile(values, 0.995),
        )
    return result


def classify_surprise(value: float, thresholds: SurpriseThresholds) -> tuple[str, str, int, str]:
    """Return level, direction, signed tier and display label."""
    if value <= thresholds.negative_astonishing:
        return "astonishing", "negative", -3, "Astonishingly disappointing"
    if value <= thresholds.negative_exceptional:
        return "exceptional", "negative", -2, "Exceptionally disappointing"
    if value <= thresholds.negative_notable:
        return "notable", "negative", -1, "Notably disappointing"
    if value >= thresholds.positive_astonishing:
        return "astonishing", "positive", 3, "Astonishingly good"
    if value >= thresholds.positive_exceptional:
        return "exceptional", "positive", 2, "Exceptionally good"
    if value >= thresholds.positive_notable:
        return "notable", "positive", 1, "Notably good"
    return "", "", 0, ""


def classify_latest_observations(
    observations: tuple[_Observation, ...] | list[_Observation],
    thresholds: dict[tuple[str, int], SurpriseThresholds],
) -> dict[tuple[str, int], SurpriseMeasurement]:
    grouped_values: dict[tuple[str, int], list[float]] = {}
    latest: dict[tuple[str, int], _Observation] = {}
    for row in observations:
        if row.fight_number >= MIN_RATED_FIGHTS:
            grouped_values.setdefault((row.division, row.fight_number), []).append(row.surprise)
        key = row.date, row.rikishi_id
        if key not in latest or row.fight_number > latest[key].fight_number:
            latest[key] = row
    for values in grouped_values.values():
        values.sort()

    result = {}
    for key, row in sorted(latest.items()):
        if row.fight_number < MIN_RATED_FIGHTS:
            continue
        threshold = thresholds[(row.division, row.fight_number)]
        values = grouped_values[(row.division, row.fight_number)]
        percentile = (
            bisect_left(values, row.surprise) + bisect_right(values, row.surprise)
        ) / (2 * len(values))
        level, direction, signed_tier, label = classify_surprise(row.surprise, threshold)
        result[key] = SurpriseMeasurement(
            **asdict(row),
            empirical_percentile=percentile,
            level=level,
            direction=direction,
            signed_tier=signed_tier,
            label=label,
        )
    return result


def _write_csv(path: Path, rows, fields: tuple[str, ...]) -> None:
    materialised = tuple(rows)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(materialised)
