"""Run the exploratory P89 rank-pair audit on a frozen site bundle."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from functools import cache
from math import isclose
from pathlib import Path

from src.products.make_site89.manifest.artifacts.ratings import (
    WIN_PROBABILITY_BY_STANDING_ARTIFACT,
)
from src.sumo_core.BasicEnums import Division, MSD, Side
from src.sumo_core.Chii import Chii

from .common import write_csv, write_json


CHART = WIN_PROBABILITY_BY_STANDING_ARTIFACT
DEFAULT_CUTOFFS = (1, 10, 25, 50, 100, 250)
PAIR_FIELDS = (
    "higher_chii", "other_chii", "higher_ordinal", "other_ordinal",
    "higher_division", "other_division", "n_bouts", "n_wins", "observed",
    "predicted", "signed_gap_pp", "absolute_gap_pp", "ci95_lower",
    "ci95_upper", "distinct_basho", "support_bouts", "support_wins",
)


def csv_rows(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        yield from csv.DictReader(stream)


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


@cache
def rank(ordinal):
    return Chii.from_ordinal(ordinal)


def division(ordinal):
    level = rank(ordinal).level
    return Division.MAKUUCHI if isinstance(level, MSD) else level


@cache
def ledger_rank(label):
    chii = Chii.from_str(label)
    return Chii(chii.level, chii.number, Side.NONE, chii.ann).ordinal()


def chart_rows(path):
    """Check complementary chart views, then keep the higher-chii orientation."""
    rows = {}
    for row in csv_rows(path):
        a, b = (int(row[f"{side}_ordinal"]) for side in ("selected", "opponent"))
        for ordinal, side in ((a, "selected"), (b, "opponent")):
            if str(rank(ordinal)) != row[f"{side}_chii"]:
                raise ValueError(f"{path.name}: inconsistent rank label for {ordinal}")
        if any(isinstance(rank(x).level, MSD) and rank(x).level != MSD.MAEGASHIRA
               and str(rank(x)) not in CHART.provenance["sanyaku_display"] for x in (a, b)):
            continue
        if (a, b) in rows:
            raise ValueError(f"{path.name}: duplicate directed pair {(a, b)}")
        rows[a, b] = row
    for (a, b), row in rows.items():
        if a == b:
            continue
        reverse = rows.get((b, a))
        if reverse is None or not isclose(
            float(row["p_selected_wins"]) + float(reverse["p_selected_wins"]), 1.0
        ):
            raise ValueError(f"{path.name}: invalid reverse view for {(a, b)}")
        if "n_obs" in row and (
            row["n_obs"] != reverse["n_obs"]
            or row["n_selected_wins"] != reverse["n_opponent_wins"]
        ):
            raise ValueError(f"{path.name}: conflicting counts for {(a, b)}")
    return {pair: row for pair, row in rows.items() if pair[0] <= pair[1]}


def ledger_support(path, pairs):
    counts = defaultdict(int)
    wins = defaultdict(int)
    dates = defaultdict(set)
    for row in csv_rows(path):
        if not row["chii_a"] or not row["chii_b"]:
            continue
        a, b = ledger_rank(row["chii_a"]), ledger_rank(row["chii_b"])
        pair = (a, b) if a <= b else (b, a)
        if pair not in pairs:
            continue
        counts[pair] += 1
        wins[pair] += (row["a_won"] == "True") if a < b else (row["a_won"] == "False")
        dates[pair].add(row["date"])
    return {pair: (counts[pair], wins[pair], len(dates[pair])) for pair in counts}


def empirical_support(history_interval, pairs):
    from src.analysis.probability.matchups.empirical import compute_empirical_matchups
    from src.infra.live_store.api import get_history
    from src.sumo_core.History import History

    start, end = history_interval["start"], history_interval["end"]
    history = History()
    for date, basho in get_history().items():
        if start <= str(date) <= end:
            history[date] = basho
    if not history or (str(min(history)), str(max(history))) != (start, end):
        raise ValueError(f"Live History does not cover the declared interval {start} to {end}")
    results = compute_empirical_matchups(
        history, start_year=int(start[:4]), end_year=int(end[:4])
    )
    counts = defaultdict(int)
    wins = defaultdict(int)
    dates = defaultdict(set)
    for row in results.bout_rows:
        a, b = ledger_rank(row.chii1), ledger_rank(row.chii2)
        pair = (a, b) if a <= b else (b, a)
        if pair in pairs:
            counts[pair] += 1
            wins[pair] += row.rikishi1_won if a < b else 1 - row.rikishi1_won
            dates[pair].add(row.date)
    return {pair: (counts[pair], wins[pair], len(dates[pair])) for pair in counts}


def pair_row(pair, observed, predicted, support):
    a, b = pair
    n = int(observed["n_obs"]) if observed else None
    wins = int(observed["n_selected_wins"]) if observed else None
    empirical = wins / n if observed else None
    modelled = float(predicted["p_selected_wins"]) if predicted else None
    gap = 100 * (empirical - modelled) if observed and predicted else None
    support_bouts, support_wins, basho = support.get(pair, (None, None, None))
    return {
        "higher_chii": str(rank(a)), "other_chii": str(rank(b)),
        "higher_ordinal": a, "other_ordinal": b,
        "higher_division": division(a).name, "other_division": division(b).name,
        "n_bouts": n, "n_wins": wins, "observed": empirical, "predicted": modelled,
        "signed_gap_pp": gap, "absolute_gap_pp": abs(gap) if gap is not None else None,
        "ci95_lower": float(observed["ci95_lower"]) if observed else None,
        "ci95_upper": float(observed["ci95_upper"]) if observed else None,
        "distinct_basho": basho if (support_bouts, support_wins) == (n, wins) else None,
        "support_bouts": support_bouts, "support_wins": support_wins,
    }


def summary(rows, total):
    n = sum(row["n_bouts"] for row in rows)
    result = {
        "n_pairs": len(rows),
        "n_bouts": n,
        "pair_share": len(rows) / len(total),
        "bout_share": n / sum(row["n_bouts"] for row in total),
    }
    for key, field in (
        ("observed", "observed"), ("predicted", "predicted"),
        ("signed_gap_pp", "signed_gap_pp"), ("mean_absolute_gap_pp", "absolute_gap_pp"),
    ):
        result[key] = sum(row[field] * row["n_bouts"] for row in rows) / n if n else None
    return result


def build_summaries(rows, display_ordinals, cutoffs):
    divisions = defaultdict(list)
    groups = defaultdict(list)
    positions = {
        ordinal: i for i, ordinal in enumerate(sorted(display_ordinals))
    }
    for row in rows:
        a, b = row["higher_ordinal"], row["other_ordinal"]
        high, low = row["higher_division"], row["other_division"]
        if high == low:
            divisions[high].append(row)
            distance = positions[b] - positions[a]
            band = "1" if distance == 1 else "2-3" if distance <= 3 else "4+"
            groups["within_division_distance", high, band].append(row)
        else:
            divisions["cross_division"].append(row)
            groups["cross_division_pair", high, low].append(row)
    sensitivity = [
        {"scope": scope, "min_bouts": cutoff, **summary(
            [row for row in eligible if row["n_bouts"] >= cutoff], eligible
        )}
        for scope, eligible in [("overall", rows), *sorted(divisions.items())]
        for cutoff in cutoffs
    ]
    aggregated = [
        {"grouping": kind, "division": high, "distance_or_other_division": band,
         **summary(group, rows)}
        for (kind, high, band), group in sorted(groups.items())
    ]
    return sensitivity, aggregated


def run(bundle, output, cutoffs, support_source):
    manifest_path = bundle / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    rating_manifest_path = bundle / manifest["rating_run"]
    rating_manifest = json.loads(rating_manifest_path.read_text(encoding="utf-8"))
    if manifest["model_id"] != "elo-89" or rating_manifest["model_id"] != "elo-89":
        raise ValueError("Expected an Elo-89 site bundle")
    q = float(rating_manifest["q"])
    prior_path = rating_manifest_path.parent / rating_manifest["files"]["prior"]
    observed_path, predicted_path = (bundle / "site" / source.path for source in CHART.data_sources)
    output.mkdir(parents=True, exist_ok=False)
    frozen = output / "inputs"
    frozen.mkdir()
    inputs = {}
    for label, path in (
        ("observed", observed_path), ("predicted", predicted_path), ("prior", prior_path),
        ("site_manifest", manifest_path), ("rating_manifest", rating_manifest_path),
    ):
        data = path.read_bytes()
        target = frozen / f"{label}{path.suffix}"
        target.write_bytes(data)
        inputs[label] = {"source": str(path.resolve()), "copy": target.relative_to(output).as_posix(),
                         "sha256": hashlib.sha256(data).hexdigest()}
    observed_path, predicted_path, prior_path = (
        output / inputs[label]["copy"] for label in ("observed", "predicted", "prior")
    )
    prior = {int(row["ordinal"]): float(row["rating"]) for row in csv_rows(prior_path)}
    observed, predicted = chart_rows(observed_path), chart_rows(predicted_path)
    for (a, b), row in predicted.items():
        expected = 1 / (1 + 10 ** ((prior[b] - prior[a]) / q))
        if not isclose(float(row["p_selected_wins"]), expected, rel_tol=1e-12):
            raise ValueError(f"Predicted probability differs from bundle prior for {(a, b)}")
    ledger_path = rating_manifest_path.parent / rating_manifest["files"]["bout_ledger"]
    distinct_pairs = {pair for pair in observed if pair[0] != pair[1]}
    if support_source == "empirical":
        support = empirical_support(manifest["history"], distinct_pairs)
    elif support_source == "ledger" and ledger_path.is_file():
        support = ledger_support(ledger_path, distinct_pairs)
        inputs["ledger"] = {"source": str(ledger_path.resolve()), "sha256": sha256(ledger_path)}
    else:
        support, support_source = {}, "none"
    if support:
        path = write_csv(frozen / "pair_basho_support.csv", (
            {"higher_ordinal": a, "other_ordinal": b, "n_bouts": n, "n_wins": wins,
             "distinct_basho": basho}
            for (a, b), (n, wins, basho) in sorted(support.items())
        ))
        inputs["basho_support"] = {"source": support_source, "copy": path.relative_to(output).as_posix(),
                                  "sha256": sha256(path)}
    matched, same, unmatched = [], [], []
    for pair in sorted(observed.keys() | predicted.keys()):
        row = pair_row(pair, observed.get(pair), predicted.get(pair), support)
        if pair not in observed or pair not in predicted:
            unmatched.append({**row, "missing": "observed" if pair not in observed else "predicted"})
        elif pair[0] == pair[1]:
            same.append(row)
        else:
            matched.append(row)
    if not matched:
        raise ValueError("No matched distinct-chii pairs")
    display_ordinals = {ordinal for pair in observed.keys() | predicted.keys() for ordinal in pair}
    sensitivity, groups = build_summaries(matched, display_ordinals, cutoffs)
    write_csv(output / "matched_pairs.csv", matched, PAIR_FIELDS)
    write_csv(output / "same_chii.csv", same, PAIR_FIELDS)
    write_csv(output / "unmatched_pairs.csv", unmatched, (*PAIR_FIELDS, "missing"))
    write_csv(output / "cutoff_sensitivity.csv", sensitivity)
    write_csv(output / "aggregated_groups.csv", groups)
    write_json(output / "run.json", {
        "analysis": "exploratory", "history": manifest["history"], "inputs": inputs,
        "q": q, "prior_source_sha256": rating_manifest["prior"]["source_sha256"],
        "displayed_sanyaku": CHART.provenance["sanyaku_display"],
        "cutoffs_inclusive": cutoffs,
        "cutoff_rationale": "One bout gives full coverage. The other candidates span tens to hundreds "
                            "of bouts to show what stronger support costs in coverage.",
        "grouping_rationale": "Within divisions, count steps through displayed ranks and pool adjacent "
                              "ranks, two or three steps, and wider gaps. Cross-division groups use the "
                              "actual division pair so each group corresponds to a scheduling boundary "
                              "or a specific nonadjacent matchup.",
        "signed_gap": "Observed minus P89, in percentage points, oriented by higher chii.",
        "same_chii": "Separate diagnostic; the observed first-bout-side orientation is not a rank advantage.",
        "basho_support_source": support_source,
        "basho_support": "Reported only when supporting bout count and higher-chii wins match the trace. "
                         "Ledger-based coverage is provisional because eligibility can differ.",
        "matched_pairs_with_basho_support": sum(row["distinct_basho"] is not None for row in matched),
        "unmatched_pairs": len(unmatched),
        "unmatched_observed_bouts": sum(row["n_bouts"] or 0 for row in unmatched),
        "same_chii_bouts": sum(row["n_bouts"] for row in same),
        "overall": summary(matched, matched),
    })
    return summary(matched, matched)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("output", type=Path, help="New directory for the run")
    parser.add_argument("--cutoffs", type=int, nargs="+", default=DEFAULT_CUTOFFS)
    parser.add_argument("--basho-source", choices=("none", "ledger", "empirical"), default="none",
                        help="Optional basho counts from the bundle ledger or the chart's live History pipeline")
    args = parser.parse_args()
    if min(args.cutoffs) < 1:
        parser.error("cutoffs must be positive")
    cutoffs = sorted({1, *args.cutoffs})
    result = run(args.bundle, args.output, cutoffs, args.basho_source)
    print(f"{result['n_pairs']:,} matched pairs, {result['n_bouts']:,} bouts, "
          f"{result['mean_absolute_gap_pp']:.3f} pp weighted absolute gap")


if __name__ == "__main__":
    main()
