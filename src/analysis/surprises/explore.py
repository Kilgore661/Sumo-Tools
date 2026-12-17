"""Compile surprise distributions after each rated fight from an Elo-89 ledger."""

from __future__ import annotations

from collections import defaultdict
import csv
from dataclasses import asdict, dataclass
import hashlib
import json
import math
from pathlib import Path
import re
from statistics import fmean, pstdev
from typing import Iterable, Sequence


DIVISIONS = (
    "makuuchi",
    "juryo",
    "makushita",
    "sandanme",
    "jonidan",
    "jonokuchi",
)
MAX_FIGHTS = {
    "makuuchi": 15,
    "juryo": 15,
    "makushita": 7,
    "sandanme": 7,
    "jonidan": 7,
    "jonokuchi": 7,
}
QUANTILES = (0.005, 0.01, 0.025, 0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95, 0.975, 0.99, 0.995)
THRESHOLD_QUANTILES = (0.90, 0.95, 0.975, 0.99)
PLOTLY_CDN = "https://cdn.plot.ly/plotly-2.35.2.min.js"


@dataclass
class BoutContribution:
    day: int
    won: int
    expected: float


@dataclass
class Observation:
    date: str
    fight_number: int
    calendar_day: int
    division: str
    rikishi_id: int
    shikona: str
    chii: str
    k: float
    rated_bouts: int
    wins: int
    losses: int
    expected_wins: float
    surprise: float
    rating_delta_audit: float
    underdog_wins: int
    strong_underdog_wins: int
    favourite_losses: int
    strong_favourite_losses: int
    least_likely_win_probability: float | str
    most_likely_loss_probability: float | str
    longest_win_streak: int
    longest_loss_streak: int


def _sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def division_from_chii(chii: str) -> str:
    if chii.startswith("Ms"):
        return "makushita"
    if chii.startswith("Sd"):
        return "sandanme"
    if chii.startswith("Jd"):
        return "jonidan"
    if chii.startswith("Jk"):
        return "jonokuchi"
    if chii.startswith(("Y", "O", "S", "K", "M")):
        return "makuuchi"
    if chii.startswith("J"):
        return "juryo"
    raise ValueError(f"Unrecognised chii: {chii!r}")


def validate_epoch(epoch: str) -> str:
    match = re.fullmatch(r"(\d{4})/(\d{2})", epoch)
    if match is None or not 1 <= int(match.group(2)) <= 12:
        raise ValueError(f"Invalid epoch {epoch!r}; expected YYYY/MM")
    return epoch


def quantile(values: Sequence[float], probability: float) -> float:
    if not values:
        raise ValueError("Cannot calculate a quantile of no values")
    if not 0.0 <= probability <= 1.0:
        raise ValueError("Quantile probability must be between zero and one")
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    weight = position - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def shape_statistics(values: Sequence[float]) -> dict[str, float]:
    if not values:
        raise ValueError("Cannot describe no values")
    mean = fmean(values)
    standard_deviation = pstdev(values)
    if standard_deviation == 0.0:
        skewness = 0.0
        excess_kurtosis = 0.0
    else:
        scaled = [(value - mean) / standard_deviation for value in values]
        skewness = fmean(value**3 for value in scaled)
        excess_kurtosis = fmean(value**4 for value in scaled) - 3.0
    return {
        "mean": mean,
        "standard_deviation": standard_deviation,
        "skewness": skewness,
        "excess_kurtosis": excess_kurtosis,
        "minimum": min(values),
        "maximum": max(values),
    }


def _bool(value: str) -> bool:
    lowered = value.strip().lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    raise ValueError(f"Expected True or False, received {value!r}")


def _safe_output(output_root: Path, input_paths: Iterable[Path]) -> None:
    output = output_root.resolve()
    for path in input_paths:
        source = path.resolve()
        if output == source or output in source.parents or source in output.parents:
            raise ValueError(f"Output overlaps input: {output} and {source}")


def _load_names(names_root: Path | None) -> tuple[dict[tuple[str, int], str], list[Path]]:
    names: dict[tuple[str, int], str] = {}
    used: list[Path] = []
    if names_root is None:
        return names, used
    for path in sorted(names_root.glob("*.csv")):
        with path.open(newline="", encoding="utf-8") as stream:
            reader = csv.DictReader(stream)
            if not reader.fieldnames or not {"basho", "rikishi_id", "shikona"} <= set(reader.fieldnames):
                continue
            used.append(path)
            for row in reader:
                names[(row["basho"], int(row["rikishi_id"]))] = row["shikona"]
    return names, used


def _streaks(results: Sequence[int]) -> tuple[int, int]:
    longest_win = longest_loss = current_win = current_loss = 0
    for won in results:
        if won:
            current_win += 1
            current_loss = 0
            longest_win = max(longest_win, current_win)
        else:
            current_loss += 1
            current_win = 0
            longest_loss = max(longest_loss, current_loss)
    return longest_win, longest_loss


def load_observations(
    ledger_path: Path,
    *,
    division: str,
    epoch: str = "1989/01",
    names: dict[tuple[str, int], str] | None = None,
) -> list[Observation]:
    """Read one division and produce an endpoint after every rated fight."""
    if division not in DIVISIONS:
        raise ValueError(f"Unsupported division: {division}")
    epoch = validate_epoch(epoch)
    names = names or {}
    contributions: dict[tuple[str, int], list[BoutContribution]] = defaultdict(list)
    metadata: dict[tuple[str, int], tuple[str, float]] = {}
    represented_dates: set[str] = set()
    required = {
        "date", "day", "rikishi_a", "rikishi_b", "chii_a", "chii_b",
        "probability_a_wins", "a_won", "k_a", "k_b", "delta_a", "delta_b",
    }
    with ledger_path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or not required <= set(reader.fieldnames):
            missing = sorted(required - set(reader.fieldnames or ()))
            raise ValueError(f"Ledger is missing columns: {missing}")
        for row in reader:
            date = row["date"]
            if date < epoch:
                continue
            day = int(row["day"])
            probability_a = float(row["probability_a_wins"])
            a_won = int(_bool(row["a_won"]))
            if not 0.0 <= probability_a <= 1.0:
                raise ValueError(f"Invalid probability at {date} Day {day}")
            for side, won, expected in (
                ("a", a_won, probability_a),
                ("b", 1 - a_won, 1.0 - probability_a),
            ):
                chii = row[f"chii_{side}"]
                if division_from_chii(chii) != division:
                    continue
                rikishi_id = int(row[f"rikishi_{side}"])
                k = float(row[f"k_{side}"])
                delta = float(row[f"delta_{side}"])
                residual = won - expected
                if not math.isfinite(k) or k <= 0.0:
                    raise ValueError(f"Invalid K at {date} Day {day}")
                if not math.isclose(delta / k, residual, abs_tol=1e-10):
                    raise ValueError(f"Ledger residual does not reconcile at {date} Day {day}")
                key = (date, rikishi_id)
                previous = metadata.setdefault(key, (chii, k))
                if previous != (chii, k):
                    raise ValueError(f"Chii or K changed within basho for {date}/{rikishi_id}")
                contributions[key].append(BoutContribution(day, won, expected))
                represented_dates.add(date)

    if epoch not in represented_dates:
        raise ValueError(f"Epoch {epoch} is not represented for {division} in the ledger")

    observations: list[Observation] = []
    for (date, rikishi_id), bouts in sorted(contributions.items()):
        bouts.sort(key=lambda bout: bout.day)
        if len({bout.day for bout in bouts}) != len(bouts):
            raise ValueError(f"Multiple rated fights on one day for {date}/{rikishi_id}")
        chii, k = metadata[(date, rikishi_id)]
        for fight_number, latest in enumerate(bouts[:MAX_FIGHTS[division]], 1):
            included = bouts[:fight_number]
            wins = sum(bout.won for bout in included)
            expected = sum(bout.expected for bout in included)
            surprise = wins - expected
            probabilities_won = [bout.expected for bout in included if bout.won]
            probabilities_lost = [bout.expected for bout in included if not bout.won]
            longest_win, longest_loss = _streaks([bout.won for bout in included])
            observations.append(
                Observation(
                    date=date,
                    fight_number=fight_number,
                    calendar_day=latest.day,
                    division=division,
                    rikishi_id=rikishi_id,
                    shikona=names.get((date, rikishi_id), f"Rikishi {rikishi_id}"),
                    chii=chii,
                    k=k,
                    rated_bouts=len(included),
                    wins=wins,
                    losses=len(included) - wins,
                    expected_wins=expected,
                    surprise=surprise,
                    rating_delta_audit=k * surprise,
                    underdog_wins=sum(bout.won and bout.expected < 0.5 for bout in included),
                    strong_underdog_wins=sum(bout.won and bout.expected < 0.35 for bout in included),
                    favourite_losses=sum((not bout.won) and bout.expected > 0.5 for bout in included),
                    strong_favourite_losses=sum((not bout.won) and bout.expected > 0.65 for bout in included),
                    least_likely_win_probability=(
                        min(probabilities_won) if probabilities_won else ""
                    ),
                    most_likely_loss_probability=(
                        max(probabilities_lost) if probabilities_lost else ""
                    ),
                    longest_win_streak=longest_win,
                    longest_loss_streak=longest_loss,
                )
            )
    return observations


def _cohorts(observations: Sequence[Observation]) -> dict[str, list[Observation]]:
    return {"rated_fight_count": list(observations)}


def distribution_rows(
    observations: Sequence[Observation], *, division: str, start_fight: int
) -> list[dict]:
    rows: list[dict] = []
    for cohort, selected in _cohorts(observations).items():
        by_fight: dict[int, list[Observation]] = defaultdict(list)
        for row in selected:
            if row.fight_number >= start_fight:
                by_fight[row.fight_number].append(row)
        for fight_number, fight_rows in sorted(by_fight.items()):
            values = [row.surprise for row in fight_rows]
            per_fight_values = [row.surprise / row.rated_bouts for row in fight_rows]
            shape = shape_statistics(values)
            per_fight_shape = shape_statistics(per_fight_values)
            row = {
                "division": division,
                "cohort": cohort,
                "fight_number": fight_number,
                "observation_count": len(values),
                "basho_count": len({item.date for item in fight_rows}),
                **shape,
                **{f"per_fight_{key}": value for key, value in per_fight_shape.items()},
            }
            for probability in QUANTILES:
                row[f"q{probability:g}"] = quantile(values, probability)
                row[f"per_fight_q{probability:g}"] = quantile(per_fight_values, probability)
            rows.append(row)
    return rows


def histogram_rows(
    observations: Sequence[Observation], *, division: str, start_fight: int, width: float
) -> list[dict]:
    if not math.isfinite(width) or width <= 0.0:
        raise ValueError("Histogram width must be positive")
    rows: list[dict] = []
    for cohort, selected in _cohorts(observations).items():
        grouped: dict[tuple[int, int], int] = defaultdict(int)
        fight_counts: dict[int, int] = defaultdict(int)
        for row in selected:
            if row.fight_number < start_fight:
                continue
            index = math.floor(row.surprise / width)
            grouped[(row.fight_number, index)] += 1
            fight_counts[row.fight_number] += 1
        for (fight_number, index), count in sorted(grouped.items()):
            lower = index * width
            rows.append(
                {
                    "division": division,
                    "cohort": cohort,
                    "fight_number": fight_number,
                    "bin_lower": lower,
                    "bin_upper": lower + width,
                    "bin_midpoint": lower + width / 2.0,
                    "count": count,
                    "share": count / fight_counts[fight_number],
                }
            )
    return rows


def _empirical_percentiles(rows: Sequence[Observation]) -> dict[tuple[str, int], float]:
    ordered = sorted(rows, key=lambda row: (row.surprise, row.date, row.rikishi_id))
    count = len(ordered)
    return {
        (row.date, row.rikishi_id): (index + 0.5) / count
        for index, row in enumerate(ordered)
    }


def candidate_label(percentile: float) -> str:
    """Return the proposed nested label for one empirical percentile."""
    if not 0.0 <= percentile <= 1.0:
        raise ValueError("Percentile must be between zero and one")
    if percentile <= 0.025:
        return "exceptional_negative"
    if percentile <= 0.05:
        return "notable_negative"
    if percentile >= 0.975:
        return "exceptional_positive"
    if percentile >= 0.95:
        return "notable_positive"
    return ""


def notable_nonexceptional_rows(
    observations: Sequence[Observation], *, start_fight: int
) -> list[dict]:
    """Select the proposed notable bands after removing exceptional tails."""
    by_fight: dict[int, list[Observation]] = defaultdict(list)
    for row in observations:
        if row.fight_number >= start_fight:
            by_fight[row.fight_number].append(row)
    result: list[dict] = []
    for _fight_number, rows in sorted(by_fight.items()):
        percentiles = _empirical_percentiles(rows)
        for row in rows:
            percentile = percentiles[(row.date, row.rikishi_id)]
            label = candidate_label(percentile)
            if label not in {"notable_negative", "notable_positive"}:
                continue
            result.append(
                {
                    "candidate_label": label,
                    "empirical_percentile": percentile,
                    **asdict(row),
                }
            )
    return result


def tail_rows(
    observations: Sequence[Observation], *, division: str, start_fight: int, count: int
) -> list[dict]:
    if count <= 0:
        raise ValueError("Tail count must be positive")
    selected = list(observations)
    by_fight: dict[int, list[Observation]] = defaultdict(list)
    for row in selected:
        if row.fight_number >= start_fight:
            by_fight[row.fight_number].append(row)
    result: list[dict] = []
    for _fight_number, rows in sorted(by_fight.items()):
        percentiles = _empirical_percentiles(rows)
        for tail, ordered in (
            ("negative", sorted(rows, key=lambda row: (row.surprise, row.date, row.rikishi_id))),
            ("positive", sorted(rows, key=lambda row: (-row.surprise, row.date, row.rikishi_id))),
        ):
            for rank, row in enumerate(ordered[:count], 1):
                result.append(
                    {
                        "tail": tail,
                        "tail_rank": rank,
                        "empirical_percentile": percentiles[(row.date, row.rikishi_id)],
                        **asdict(row),
                    }
                )
    return result


def threshold_effect_rows(
    observations: Sequence[Observation], *, division: str, start_fight: int
) -> list[dict]:
    selected = list(observations)
    by_fight: dict[int, list[Observation]] = defaultdict(list)
    for row in selected:
        if row.fight_number >= start_fight:
            by_fight[row.fight_number].append(row)
    result: list[dict] = []
    for fight_number, rows in sorted(by_fight.items()):
        values = [row.surprise for row in rows]
        basho_count = len({row.date for row in rows})
        for upper_probability in THRESHOLD_QUANTILES:
            for tail, probability, predicate in (
                ("negative", 1.0 - upper_probability, lambda value, threshold: value <= threshold),
                ("positive", upper_probability, lambda value, threshold: value >= threshold),
            ):
                threshold = quantile(values, probability)
                labels = [row for row in rows if predicate(row.surprise, threshold)]
                by_basho: dict[str, int] = defaultdict(int)
                for row in labels:
                    by_basho[row.date] += 1
                result.append(
                    {
                        "division": division,
                        "fight_number": fight_number,
                        "tail": tail,
                        "quantile": probability,
                        "threshold": threshold,
                        "observation_count": len(rows),
                        "labelled_count": len(labels),
                        "labelled_share": len(labels) / len(rows),
                        "basho_count": basho_count,
                        "mean_labels_per_basho": len(labels) / basho_count,
                        "basho_with_any_count": len(by_basho),
                        "basho_with_any_share": len(by_basho) / basho_count,
                        "maximum_labels_in_one_basho": max(by_basho.values(), default=0),
                    }
                )
    return result


def review_rows(
    observations: Sequence[Observation], *, division: str, start_fight: int, count: int
) -> list[dict]:
    """Union score tails with record/upset candidates selected independently of score."""
    selected = list(observations)
    by_fight: dict[int, list[Observation]] = defaultdict(list)
    for row in selected:
        if row.fight_number >= start_fight:
            by_fight[row.fight_number].append(row)
    result: list[dict] = []
    independent_count = max(3, count // 2)
    for _fight_number, rows in sorted(by_fight.items()):
        values = [row.surprise for row in rows]
        lower = quantile(values, 0.025)
        upper = quantile(values, 0.975)
        percentiles = _empirical_percentiles(rows)
        reasons: dict[tuple[str, int], set[str]] = defaultdict(set)

        rankings = (
            ("score_positive_tail", sorted(rows, key=lambda row: (-row.surprise, row.date, row.rikishi_id)), count),
            ("score_negative_tail", sorted(rows, key=lambda row: (row.surprise, row.date, row.rikishi_id)), count),
            ("most_wins", sorted(rows, key=lambda row: (-row.wins, row.losses, row.date, row.rikishi_id)), independent_count),
            ("most_losses", sorted(rows, key=lambda row: (-row.losses, row.wins, row.date, row.rikishi_id)), independent_count),
            ("most_underdog_wins", sorted(rows, key=lambda row: (-row.underdog_wins, -row.strong_underdog_wins, row.date, row.rikishi_id)), independent_count),
            ("most_favourite_losses", sorted(rows, key=lambda row: (-row.favourite_losses, -row.strong_favourite_losses, row.date, row.rikishi_id)), independent_count),
        )
        lookup = {(row.date, row.rikishi_id): row for row in rows}
        for reason, ordered, limit in rankings:
            for row in ordered[:limit]:
                reasons[(row.date, row.rikishi_id)].add(reason)

        for key, selected_reasons in sorted(
            reasons.items(), key=lambda item: (-abs(lookup[item[0]].surprise), item[0])
        ):
            row = lookup[key]
            independent = any(not reason.startswith("score_") for reason in selected_reasons)
            result.append(
                {
                    "review_reasons": ";".join(sorted(selected_reasons)),
                    "empirical_percentile": percentiles[key],
                    "inside_empirical_2_5_percent_tail": row.surprise <= lower or row.surprise >= upper,
                    "independent_candidate_outside_2_5_percent_tail": (
                        independent and lower < row.surprise < upper
                    ),
                    "lower_2_5_percent_threshold": lower,
                    "upper_2_5_percent_threshold": upper,
                    **asdict(row),
                }
            )
    return result


def _write_csv(path: Path, rows: Sequence[dict]) -> None:
    if not rows:
        raise ValueError(f"Refusing to write empty output: {path}")
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _format(value: float) -> str:
    return f"{value:.3f}"


def _report(
    *,
    division: str,
    distributions: Sequence[dict],
    tails: Sequence[dict],
    reviews: Sequence[dict],
    start_fight: int,
    epoch: str,
) -> str:
    preferred = "rated_fight_count"
    summaries = [row for row in distributions if row["cohort"] == preferred]
    lines = [
        f"# Elo-89 surprise exploration: {division.title()}",
        "",
        "Surprise is actual rated wins minus wins expected from the recorded pre-bout Elo-89 probabilities. ",
        "This report describes empirical distributions; it does not adopt notable or exceptional thresholds.",
        "",
        f"Epoch: `{epoch}`. Comparison coordinate: completed rated fights. Summary begins after fight {start_fight}.",
        "",
        "## Distribution shape",
        "",
        "| Fights | Observations | Mean | SD | 2.5% | 10% | Median | 90% | 97.5% | Skew | Excess kurtosis |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in summaries:
        lines.append(
            "| {day} | {n:,} | {mean} | {sd} | {q025} | {q10} | {median} | {q90} | {q975} | {skew} | {kurtosis} |".format(
                day=row["fight_number"],
                n=row["observation_count"],
                mean=_format(row["mean"]),
                sd=_format(row["standard_deviation"]),
                q025=_format(row["q0.025"]),
                q10=_format(row["q0.1"]),
                median=_format(row["q0.5"]),
                q90=_format(row["q0.9"]),
                q975=_format(row["q0.975"]),
                skew=_format(row["skewness"]),
                kurtosis=_format(row["excess_kurtosis"]),
            )
        )

    final_fight = max((row["fight_number"] for row in summaries), default=None)
    final_tails = [row for row in tails if row["fight_number"] == final_fight]
    lines.extend(["", f"## After {final_fight} rated fights: tail examples", ""])
    for tail in ("positive", "negative"):
        lines.extend([
            f"### {tail.title()}",
            "",
            "| Rank | Basho | Rikishi | Chii | Record | Expected | Surprise | Percentile |",
            "|---:|---|---|---|---:|---:|---:|---:|",
        ])
        for row in [item for item in final_tails if item["tail"] == tail][:10]:
            lines.append(
                f"| {row['tail_rank']} | {row['date']} | {row['shikona']} | {row['chii']} | "
                f"{row['wins']}-{row['losses']} | {_format(row['expected_wins'])} | "
                f"{_format(row['surprise'])} | {100 * row['empirical_percentile']:.2f}% |"
            )

    missed = [row for row in reviews if row["independent_candidate_outside_2_5_percent_tail"]]
    lines.extend([
        "",
        "## Review candidates outside the empirical 2.5% tails",
        "",
        "These are not counterexamples by definition. They were selected independently by extreme record or upset/favourite-loss counts and provide a review sheet for possible cases the surprise tails miss.",
        "",
        f"Candidate rows after {start_fight}–{final_fight} rated fights: **{len(missed):,}**.",
        "See `review_candidates.csv` for the cases and their selection reasons.",
        "",
        "## Files to inspect",
        "",
        "- `fight_observations.csv`: every cumulative rated-fight observation and its components.",
        "- `distributions.csv`: quantiles and shape statistics by completed rated fights.",
        "- `histogram.csv`: unsmoothed empirical histogram bins.",
        "- `tail_examples.csv`: the largest positive and negative surprise scores.",
        "- `threshold_effects.csv`: how often candidate percentile rules would label rikishi.",
        "- `review_candidates.csv`: score tails plus independently selected record/upset cases.",
        "- `notable_nonexceptional.csv`: cases in the proposed notable-but-not-exceptional percentile bands.",
        "- `charts.html`: responsive Plotly-CDN distribution, threshold and example charts.",
        "",
    ])
    return "\n".join(lines)


def _charts_html(
    *,
    division: str,
    epoch: str,
    distributions: Sequence[dict],
    histograms: Sequence[dict],
    thresholds: Sequence[dict],
    tails: Sequence[dict],
    notable_nonexceptional: Sequence[dict],
) -> str:
    preferred = "rated_fight_count"
    distribution_data = [row for row in distributions if row["cohort"] == preferred]
    histogram_data = [row for row in histograms if row["cohort"] == preferred]
    payload = json.dumps(
        {
            "distribution": distribution_data,
            "histogram": histogram_data,
            "thresholds": list(thresholds),
            "tails": list(tails),
            "notable": list(notable_nonexceptional),
        },
        separators=(",", ":"),
    ).replace("</", "<\\/")
    title = f"Elo-89 surprise exploration: {division.title()}"
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <script src="{PLOTLY_CDN}"></script>
  <style>
    :root {{ color-scheme: light; font-family: system-ui, sans-serif; }}
    body {{ margin: 0 auto; max-width: 1200px; padding: 1rem; color: #20242a; }}
    h1 {{ font-size: clamp(1.45rem, 3vw, 2rem); margin-bottom: .25rem; }}
    .lede {{ color: #535b66; max-width: 78ch; }}
    .controls {{ display: flex; gap: .75rem; align-items: center; flex-wrap: wrap; margin: 1rem 0; }}
    select {{ font: inherit; padding: .35rem .6rem; }}
    .chart {{ width: 100%; min-height: 430px; margin: 1rem 0 2rem; }}
    .error {{ color: #9b2c2c; font-weight: 600; }}
    @media (max-width: 640px) {{ .chart {{ min-height: 360px; }} body {{ padding: .65rem; }} }}
  </style>
</head>
<body>
  <h1>{title}</h1>
  <p class="lede">Epoch {epoch}. Surprise is actual rated wins minus wins expected from pre-bout Elo-89 probabilities. Charts are exploratory and do not adopt notable or exceptional thresholds.</p>
  <p id="error" class="error"></p>
  <div class="controls"><label for="fight">Histogram after rated fight</label><select id="fight"></select></div>
  <div id="histogram" class="chart" aria-label="Daily surprise histogram"></div>
  <div id="envelope" class="chart" aria-label="Daily surprise quantiles"></div>
  <div id="per-fight-envelope" class="chart" aria-label="Surprise per rated fight quantiles"></div>
  <div id="frequency" class="chart" aria-label="Candidate threshold frequency"></div>
  <div id="examples" class="chart" aria-label="Historical tail examples"></div>
  <div id="notable-band" class="chart" aria-label="Notable but non-exceptional examples"></div>
<script>
const DATA={payload};
const config={{responsive:true,displaylogo:false,modeBarButtonsToRemove:["lasso2d","select2d"]}};
const base={{paper_bgcolor:"white",plot_bgcolor:"white",margin:{{l:70,r:25,t:65,b:60}},hovermode:"closest"}};
if(!window.Plotly){{
  document.getElementById("error").textContent="Plotly could not load from the CDN. The CSV outputs remain available.";
}}else{{
const fightSelect=document.getElementById("fight");
const fights=[...new Set(DATA.distribution.map(r=>r.fight_number))].sort((a,b)=>a-b);
fights.forEach(fight=>{{const option=document.createElement("option");option.value=fight;option.textContent=`After ${{fight}} fights`;fightSelect.appendChild(option);}});
fightSelect.value=fights.includes(15)?15:fights[fights.length-1];
function drawHistogram(){{
  const fight=Number(fightSelect.value); const rows=DATA.histogram.filter(r=>r.fight_number===fight);
  Plotly.react("histogram",[{{type:"bar",x:rows.map(r=>r.bin_midpoint),y:rows.map(r=>r.count),customdata:rows.map(r=>[r.bin_lower,r.bin_upper,r.share]),marker:{{color:"#386f8f"}},hovertemplate:"%{{customdata[0]:.2f}} to %{{customdata[1]:.2f}}<br>%{{y:,}} observations (%{{customdata[2]:.1%}})<extra></extra>"}}],{{...base,title:`After ${{fight}} rated fights: empirical surprise distribution`,xaxis:{{title:"Actual wins minus expected wins"}},yaxis:{{title:"Observations",rangemode:"tozero"}},bargap:.04}},config);
}}
fightSelect.addEventListener("change",drawHistogram);
const d=DATA.distribution;
Plotly.newPlot("envelope",[
  {{type:"scatter",mode:"lines",x:d.map(r=>r.fight_number),y:d.map(r=>r["q0.975"]),line:{{width:0}},showlegend:false,hoverinfo:"skip"}},
  {{type:"scatter",mode:"lines",x:d.map(r=>r.fight_number),y:d.map(r=>r["q0.025"]),fill:"tonexty",fillcolor:"rgba(56,111,143,.14)",line:{{width:0}},name:"Central 95%",hovertemplate:"After %{{x}} fights<br>2.5%: %{{y:.3f}}<extra></extra>"}},
  {{type:"scatter",mode:"lines",x:d.map(r=>r.fight_number),y:d.map(r=>r["q0.9"]),line:{{width:0}},showlegend:false,hoverinfo:"skip"}},
  {{type:"scatter",mode:"lines",x:d.map(r=>r.fight_number),y:d.map(r=>r["q0.1"]),fill:"tonexty",fillcolor:"rgba(56,111,143,.30)",line:{{width:0}},name:"Central 80%",hovertemplate:"After %{{x}} fights<br>10%: %{{y:.3f}}<extra></extra>"}},
  {{type:"scatter",mode:"lines+markers",x:d.map(r=>r.fight_number),y:d.map(r=>r["q0.5"]),name:"Median",line:{{color:"#183c50",width:3}},hovertemplate:"After %{{x}} fights<br>Median: %{{y:.3f}}<extra></extra>"}}
],{{...base,title:"Historical surprise ranges after each rated fight",xaxis:{{title:"Rated fights completed",dtick:1}},yaxis:{{title:"Actual wins minus expected wins"}},legend:{{orientation:"h",y:-.2}}}},config);
Plotly.newPlot("per-fight-envelope",[
  {{type:"scatter",mode:"lines",x:d.map(r=>r.fight_number),y:d.map(r=>r["per_fight_q0.975"]),line:{{width:0}},showlegend:false,hoverinfo:"skip"}},
  {{type:"scatter",mode:"lines",x:d.map(r=>r.fight_number),y:d.map(r=>r["per_fight_q0.025"]),fill:"tonexty",fillcolor:"rgba(110,78,145,.14)",line:{{width:0}},name:"Central 95%",hovertemplate:"After %{{x}} fights<br>2.5%: %{{y:.3f}} per fight<extra></extra>"}},
  {{type:"scatter",mode:"lines",x:d.map(r=>r.fight_number),y:d.map(r=>r["per_fight_q0.9"]),line:{{width:0}},showlegend:false,hoverinfo:"skip"}},
  {{type:"scatter",mode:"lines",x:d.map(r=>r.fight_number),y:d.map(r=>r["per_fight_q0.1"]),fill:"tonexty",fillcolor:"rgba(110,78,145,.30)",line:{{width:0}},name:"Central 80%",hovertemplate:"After %{{x}} fights<br>10%: %{{y:.3f}} per fight<extra></extra>"}},
  {{type:"scatter",mode:"lines+markers",x:d.map(r=>r.fight_number),y:d.map(r=>r["per_fight_q0.5"]),name:"Median",line:{{color:"#4e306b",width:3}},hovertemplate:"After %{{x}} fights<br>Median: %{{y:.3f}} per fight<extra></extra>"}}
],{{...base,title:"Average surprise per rated fight narrows as evidence accumulates",xaxis:{{title:"Rated fights completed",dtick:1}},yaxis:{{title:"(Actual wins minus expected wins) per rated fight"}},legend:{{orientation:"h",y:-.2}}}},config);
const frequencyGroups={{}};
DATA.thresholds.filter(r=>r.tail==="positive").forEach(positive=>{{
  const share=1-positive.quantile;
  const negative=DATA.thresholds.find(r=>r.tail==="negative"&&r.fight_number===positive.fight_number&&Math.abs(r.quantile-share)<1e-9);
  const key=`${{(100*share).toFixed(1)}}% in each tail`;
  (frequencyGroups[key]??=[]).push({{fight:positive.fight_number,mean:positive.mean_labels_per_basho,positiveAny:positive.basho_with_any_share,negativeAny:negative.basho_with_any_share}});
}});
Plotly.newPlot("frequency",Object.entries(frequencyGroups).map(([name,rows])=>({{type:"scatter",mode:"lines+markers",name,x:rows.map(r=>r.fight),y:rows.map(r=>r.mean),customdata:rows.map(r=>[r.positiveAny,r.negativeAny]),hovertemplate:"After %{{x}} fights<br>%{{y:.2f}} labels per basho in each tail<br>Positive tail appears in %{{customdata[0]:.1%}} of basho<br>Negative tail appears in %{{customdata[1]:.1%}} of basho<extra></extra>"}})),{{...base,title:"Mean labels per basho for candidate tail cut-offs",xaxis:{{title:"Rated fights completed",dtick:1}},yaxis:{{title:"Mean labels per basho in each tail",rangemode:"tozero"}},legend:{{orientation:"h",y:-.25}}}},config);
const tailColours={{positive:"#16724a",negative:"#a23b3b"}};
Plotly.newPlot("examples",["positive","negative"].map(tail=>{{const rows=DATA.tails.filter(r=>r.tail===tail);return {{type:"scatter",mode:"markers",name:`${{tail}} tail`,x:rows.map(r=>r.fight_number),y:rows.map(r=>r.surprise),text:rows.map(r=>`${{r.shikona}} — ${{r.date}} (${{r.chii}}), ${{r.wins}}-${{r.losses}}, latest on Day ${{r.calendar_day}}`),marker:{{color:tailColours[tail],opacity:.68,size:8}},hovertemplate:"%{{text}}<br>After %{{x}} fights<br>Surprise %{{y:.3f}}<extra></extra>"}};}}),{{...base,title:"Largest historical positive and negative examples",xaxis:{{title:"Rated fights completed",dtick:1}},yaxis:{{title:"Actual wins minus expected wins"}},legend:{{orientation:"h",y:-.2}}}},config);
const notableColours={{notable_positive:"#9a6415",notable_negative:"#6f4a8e"}};
Plotly.newPlot("notable-band",["notable_positive","notable_negative"].map(label=>{{const rows=DATA.notable.filter(r=>r.candidate_label===label);return {{type:"scatter",mode:"markers",name:label==="notable_positive"?"Positive notable":"Negative notable",x:rows.map(r=>r.fight_number),y:rows.map(r=>r.surprise),customdata:rows.map(r=>[r.shikona,r.date,r.chii,r.wins,r.losses,r.expected_wins,r.empirical_percentile,r.calendar_day]),marker:{{color:notableColours[label],opacity:.42,size:7}},hovertemplate:"%{{customdata[0]}} — %{{customdata[1]}} (%{{customdata[2]}})<br>Record %{{customdata[3]}}-%{{customdata[4]}}, expected %{{customdata[5]:.2f}}<br>After %{{x}} fights (latest on Day %{{customdata[7]}})<br>Surprise %{{y:.3f}}, percentile %{{customdata[6]:.2%}}<extra></extra>"}};}}),{{...base,title:"Candidate notable but non-exceptional performances",xaxis:{{title:"Rated fights completed",dtick:1}},yaxis:{{title:"Actual wins minus expected wins"}},legend:{{orientation:"h",y:-.2}},annotations:[{{xref:"paper",yref:"paper",x:0,y:1.12,showarrow:false,text:"Bands: 2.5–5% and 95–97.5%; exceptional tails excluded",font:{{size:12,color:"#535b66"}}}}]}},config);
drawHistogram();
}}
</script>
</body>
</html>
"""


def produce_exploration(
    *,
    elo_root: Path,
    output_root: Path,
    division: str = "makuuchi",
    epoch: str = "1989/01",
    names_root: Path | None = None,
    start_fight: int = 5,
    histogram_width: float = 0.25,
    tail_count: int = 12,
) -> dict:
    if not 1 <= start_fight <= 15:
        raise ValueError("Start fight must be between 1 and 15")
    epoch = validate_epoch(epoch)
    elo_root = elo_root.resolve()
    manifest_path = elo_root / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("model_id") != "elo-89":
        raise ValueError("Expected an Elo-89 production run")
    ledger_path = (elo_root / manifest["files"]["bout_ledger"]).resolve()
    if elo_root not in ledger_path.parents:
        raise ValueError("Ledger is outside the Elo-89 input root")
    names, name_paths = _load_names(names_root.resolve() if names_root else None)
    _safe_output(output_root, [manifest_path, ledger_path, *name_paths])

    observations = load_observations(
        ledger_path, division=division, epoch=epoch, names=names
    )
    if not observations:
        raise ValueError(f"No {division} observations found")
    distributions = distribution_rows(observations, division=division, start_fight=start_fight)
    histograms = histogram_rows(
        observations,
        division=division,
        start_fight=start_fight,
        width=histogram_width,
    )
    tails = tail_rows(
        observations,
        division=division,
        start_fight=start_fight,
        count=tail_count,
    )
    thresholds = threshold_effect_rows(observations, division=division, start_fight=start_fight)
    reviews = review_rows(
        observations,
        division=division,
        start_fight=start_fight,
        count=tail_count,
    )
    notable_nonexceptional = notable_nonexceptional_rows(
        observations, start_fight=start_fight
    )

    output_root.mkdir(parents=True, exist_ok=True)
    paths = {
        "observations": output_root / "fight_observations.csv",
        "distributions": output_root / "distributions.csv",
        "histogram": output_root / "histogram.csv",
        "tails": output_root / "tail_examples.csv",
        "thresholds": output_root / "threshold_effects.csv",
        "reviews": output_root / "review_candidates.csv",
        "notable": output_root / "notable_nonexceptional.csv",
        "report": output_root / "report.md",
        "charts": output_root / "charts.html",
        "manifest": output_root / "manifest.json",
    }
    _write_csv(paths["observations"], [asdict(row) for row in observations])
    _write_csv(paths["distributions"], distributions)
    _write_csv(paths["histogram"], histograms)
    _write_csv(paths["tails"], tails)
    _write_csv(paths["thresholds"], thresholds)
    _write_csv(paths["reviews"], reviews)
    _write_csv(paths["notable"], notable_nonexceptional)
    paths["report"].write_text(
        _report(
            division=division,
            distributions=distributions,
            tails=tails,
            reviews=reviews,
            start_fight=start_fight,
            epoch=epoch,
        ),
        encoding="utf-8",
    )
    paths["charts"].write_text(
        _charts_html(
            division=division,
            epoch=epoch,
            distributions=distributions,
            histograms=histograms,
            thresholds=thresholds,
            tails=tails,
            notable_nonexceptional=notable_nonexceptional,
        ),
        encoding="utf-8",
    )
    output_manifest = {
        "schema_version": 1,
        "analysis": "elo89-surprises-exploration",
        "status": "exploratory",
        "division": division,
        "epoch": epoch,
        "start_fight": start_fight,
        "histogram_width": histogram_width,
        "tail_count": tail_count,
        "definition": "sum(actual_win - pre_bout_elo89_win_probability)",
        "comparison_coordinate": "completed rated fights",
        "primary_cohort": "rated_fight_count",
        "elo89": {
            "root": str(elo_root),
            "manifest_sha256": _sha256(manifest_path),
            "ledger_sha256": _sha256(ledger_path),
            "history": manifest.get("history"),
            "model_id": manifest.get("model_id"),
        },
        "names": {
            "root": None if names_root is None else str(names_root.resolve()),
            "file_count": len(name_paths),
            "purpose": "labels only; no analytical values",
        },
        "counts": {
            "observations": len(observations),
            "basho": len({row.date for row in observations}),
            "distribution_rows": len(distributions),
            "review_rows": len(reviews),
            "notable_nonexceptional_rows": len(notable_nonexceptional),
        },
        "outputs": {key: path.name for key, path in paths.items() if key != "manifest"},
    }
    paths["manifest"].write_text(
        json.dumps(output_manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return {
        "observation_count": len(observations),
        "basho_count": len({row.date for row in observations}),
        **paths,
    }
