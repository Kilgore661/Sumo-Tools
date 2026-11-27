"""Describe absolute observed–P89 gaps in the frozen Step 1 pair table."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from dataclasses import asdict, dataclass
from itertools import accumulate, groupby
from math import isclose
from pathlib import Path
from statistics import median

from .common import write_csv, write_json
from .p89_consistency import csv_rows, sha256


WITHIN_THRESHOLDS = (5, 10, 20)
TAIL_THRESHOLDS = (10, 20)
DIVISIONS = ("MAKUUCHI", "JURYO", "MAKUSHITA", "SANDANME", "JONIDAN", "JONOKUCHI")
CROSS = "cross_division"


@dataclass(frozen=True)
class Pair:
    higher_chii: str
    other_chii: str
    higher_division: str
    other_division: str
    higher_ordinal: int
    other_ordinal: int
    n_bouts: int
    distinct_basho: int
    observed: float
    predicted: float
    signed_gap_pp: float

    @property
    def absolute_gap_pp(self):
        return abs(self.signed_gap_pp)

    @property
    def weighted_gap(self):
        return self.n_bouts * self.absolute_gap_pp


def load_pairs(path):
    pairs = []
    keys = set()
    for row in csv_rows(path):
        pair = Pair(
            row["higher_chii"], row["other_chii"], row["higher_division"], row["other_division"],
            int(row["higher_ordinal"]), int(row["other_ordinal"]), int(row["n_bouts"]),
            int(row["distinct_basho"]), float(row["observed"]), float(row["predicted"]),
            float(row["signed_gap_pp"]),
        )
        key = (pair.higher_ordinal, pair.other_ordinal)
        if (
            key in keys or key[0] >= key[1]
            or not 1 <= pair.distinct_basho <= pair.n_bouts
            or not 0 <= pair.observed <= 1 or not 0 <= pair.predicted <= 1
            or not isclose(pair.signed_gap_pp, 100 * (pair.observed - pair.predicted), abs_tol=1e-10)
            or not isclose(pair.absolute_gap_pp, float(row["absolute_gap_pp"]), abs_tol=1e-10)
        ):
            raise ValueError(f"Invalid Step 1 pair {key}")
        keys.add(key)
        pairs.append(pair)
    return sorted(pairs, key=lambda pair: pair.absolute_gap_pp)


def counts(pairs):
    return {"n_pairs": len(pairs), "n_bouts": sum(pair.n_bouts for pair in pairs)}


def shares(subset, total):
    return {
        "pair_share": subset["n_pairs"] / total["n_pairs"],
        "bout_share": subset["n_bouts"] / total["n_bouts"],
    }


def discrepancy(pairs):
    return sum(pair.absolute_gap_pp for pair in pairs), sum(pair.weighted_gap for pair in pairs)


def distribution(scope, pairs):
    total = counts(pairs)
    sizes = [
        (gap, counts(list(group)))
        for gap, group in groupby(pairs, key=lambda pair: pair.absolute_gap_pp)
    ]
    cumulative = [
        {"scope": scope, "absolute_gap_pp": gap,
         **shares({"n_pairs": n_pairs, "n_bouts": n_bouts}, total)}
        for (gap, _), n_pairs, n_bouts in zip(
            sizes, accumulate(size["n_pairs"] for _, size in sizes),
            accumulate(size["n_bouts"] for _, size in sizes), strict=True,
        )
    ]
    summary = {"scope": scope, **total}
    for field, label in (("pair_share", "pair"), ("bout_share", "bout")):
        for fraction, percentile in ((0.5, 50), (0.9, 90)):
            summary[f"{label}_p{percentile}_pp"] = next(
                row["absolute_gap_pp"] for row in cumulative if row[field] >= fraction
            )
    for threshold in WITHIN_THRESHOLDS:
        within = counts([pair for pair in pairs if pair.absolute_gap_pp <= threshold])
        for field, value in {**within, **shares(within, total)}.items():
            summary[f"within_{threshold}pp_{field}"] = value
    return summary, cumulative


def tail_summary(scope, pairs, threshold):
    tail = [pair for pair in pairs if pair.absolute_gap_pp > threshold]
    total, selected = counts(pairs), counts(tail)
    abs_total, weighted_total = discrepancy(pairs)
    abs_tail, weighted_tail = discrepancy(tail)
    return {
        "scope": scope, "above_pp": threshold,
        **{f"scope_{key}": value for key, value in total.items()},
        **{f"tail_{key}": value for key, value in selected.items()},
        **shares(selected, total),
        "pair_discrepancy_share": abs_tail / abs_total if abs_total else None,
        "bout_discrepancy_share": weighted_tail / weighted_total if weighted_total else None,
        "tail_bout_weighted_discrepancy": weighted_tail,
        "scope_median_distinct_basho": median(pair.distinct_basho for pair in pairs),
        "tail_median_distinct_basho": median(pair.distinct_basho for pair in tail) if tail else None,
    }


def support_bands(scope, pairs, cutoffs):
    for low, high in zip(cutoffs, (*cutoffs[1:], None), strict=True):
        band = [pair for pair in pairs if pair.n_bouts >= low and (high is None or pair.n_bouts < high)]
        row = {"scope": scope, "min_bouts": low, "max_bouts": high - 1 if high else None, **counts(band)}
        for threshold in TAIL_THRESHOLDS:
            tail = [pair for pair in band if pair.absolute_gap_pp > threshold]
            for key, value in counts(tail).items():
                row[f"above_{threshold}pp_{key}"] = value
        yield row


def chii_tail(pairs):
    by_chii = defaultdict(list)
    for pair in pairs:
        by_chii[pair.higher_chii].append((pair, pair.signed_gap_pp))
        by_chii[pair.other_chii].append((pair, -pair.signed_gap_pp))
    for threshold in TAIL_THRESHOLDS:
        rows = []
        for chii, matches in by_chii.items():
            all_pairs = [pair for pair, _ in matches]
            tail = [pair for pair, signed in matches if abs(signed) > threshold]
            positive = sum(signed > threshold for _, signed in matches)
            total, selected = counts(all_pairs), counts(tail)
            rows.append({
                "above_pp": threshold, "chii": chii, **total,
                **{f"tail_{key}": value for key, value in selected.items()},
                **{f"tail_{key}": value for key, value in shares(selected, total).items()},
                "tail_positive_pairs": positive, "tail_negative_pairs": len(tail) - positive,
                "tail_bout_weighted_discrepancy": sum(pair.weighted_gap for pair in tail),
            })
        yield from sorted(rows, key=lambda row: (-row["tail_bout_weighted_discrepancy"], row["chii"]))


def write_plot(path, curves):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    from matplotlib.ticker import PercentFormatter

    fig = Figure(figsize=(12, 6.2), layout="constrained")
    FigureCanvasAgg(fig)
    axes = fig.subplots(2, 4, sharex=True, sharey=True)
    for ax, (scope, cumulative) in zip(axes.flat, curves.items(), strict=True):
        gaps = [0, *(row["absolute_gap_pp"] for row in cumulative), 100]
        for field, label, color, style in (
            ("pair_share", "Equal weight per rank pair", "#1d5c9e", "-"),
            ("bout_share", "Weighted by bout count", "#ad4c26", "--"),
        ):
            values = [0, *(row[field] for row in cumulative), 1]
            ax.step(gaps, values, where="post", label=label, color=color, linestyle=style, linewidth=1.8)
        ax.set_title(scope.replace("_", " ").capitalize())
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 1.02)
        ax.set_xticks((0, 20, 40, 60, 80, 100))
        ax.yaxis.set_major_formatter(PercentFormatter(1))
        ax.grid(alpha=0.2)
    axes[0, 0].legend(loc="lower right", fontsize=8, frameon=False)
    fig.suptitle("P89 absolute gap distribution")
    fig.supxlabel("Absolute observed–predicted gap (percentage points)")
    fig.supylabel("Cumulative share within the gap")
    fig.savefig(path, dpi=160)


def run(step1, output):
    pair_path = step1 / "matched_pairs.csv"
    input_hash = sha256(pair_path)
    metadata = json.loads((step1 / "run.json").read_text(encoding="utf-8"))
    pairs = load_pairs(pair_path)
    if sha256(pair_path) != input_hash:
        raise ValueError("Step 1 input changed during the read")
    if counts(pairs) != {key: metadata["overall"][key] for key in ("n_pairs", "n_bouts")}:
        raise ValueError("Pair and bout totals differ from the Step 1 run record")
    scopes = {"overall": pairs, **{division: [] for division in DIVISIONS}, CROSS: []}
    boundaries = defaultdict(list)
    for pair in pairs:
        if pair.higher_division == pair.other_division:
            scopes[pair.higher_division].append(pair)
        else:
            scopes[CROSS].append(pair)
            boundaries[f"{pair.higher_division}/{pair.other_division}"].append(pair)
    summaries, curves = [], {}
    for scope, group in scopes.items():
        summary, curves[scope] = distribution(scope, group)
        summaries.append(summary)
    output.mkdir(parents=True, exist_ok=False)
    write_csv(output / "distribution_summary.csv", summaries)
    write_csv(output / "cumulative_distribution.csv", (row for curve in curves.values() for row in curve))
    write_csv(output / "tail_summary.csv", (
        tail_summary(scope, group, threshold)
        for scope, group in {**scopes, **dict(sorted(boundaries.items()))}.items()
        for threshold in TAIL_THRESHOLDS
    ))
    write_csv(output / "support_bands.csv", (
        row for scope, group in scopes.items()
        for row in support_bands(scope, group, metadata["cutoffs_inclusive"])
    ))
    write_csv(output / "tail_pairs.csv", (
        {**asdict(pair), "other_chii_signed_gap_pp": -pair.signed_gap_pp,
         "absolute_gap_pp": pair.absolute_gap_pp, "bout_weighted_discrepancy": pair.weighted_gap}
        for pair in sorted(pairs, key=lambda pair: -pair.weighted_gap)
        if pair.absolute_gap_pp > min(TAIL_THRESHOLDS)
    ))
    write_csv(output / "chii_tail.csv", chii_tail(pairs))
    write_plot(output / "cumulative_distribution.png", curves)
    write_json(output / "run.json", {
        "input": str(pair_path.resolve()), "sha256": input_hash,
        "history": metadata["history"], **counts(pairs),
        "scopes": list(scopes), "within_thresholds_pp": WITHIN_THRESHOLDS,
        "tail_thresholds_pp": TAIL_THRESHOLDS, "support_band_lower_bounds": metadata["cutoffs_inclusive"],
        "percentiles": "Smallest absolute gap reaching the specified cumulative share.",
        "chii_attribution": "Each pair contributes to both participating chii. Rank totals overlap.",
    })
    return summaries[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step1", type=Path, help="Directory of the frozen Step 1 run")
    parser.add_argument("output", type=Path, help="New directory for this distribution run")
    args = parser.parse_args()
    result = run(args.step1, args.output)
    print(f"{result['n_pairs']:,} pairs, {result['n_bouts']:,} bouts. "
          f"Within 5 points: {result['within_5pp_pair_share']:.2%} of pairs, "
          f"{result['within_5pp_bout_share']:.2%} of bouts.")


if __name__ == "__main__":
    main()
