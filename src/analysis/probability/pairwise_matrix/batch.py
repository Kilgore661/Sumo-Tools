"""Export daily Elo-89 pairwise heat maps as PNGs for thumbnail browsing."""

from __future__ import annotations

import argparse
from datetime import datetime
import math
from pathlib import Path
from time import perf_counter

from PIL import Image, ImageColor

from src.analysis.elo89.api import load_day_end_ratings
from src.infra.live_store.api import get_history
from src.infra.persistence.annotated_serialiser import load_history_with_annotations
from src.sumo_core.History import History

from .__main__ import DEFAULT_HISTORY_ZIP, DEFAULT_OUTPUT_ROOT, DEFAULT_RATINGS_ROOT, DIVISIONS
from .model import PairwiseSnapshot, SortOrder, build_snapshot, win_probability
from .render import CELL_SIZE, EVEN_COLOR, LOSS_COLOR, WIN_COLOR, color_strength


DEFAULT_DAY = 15


def _month(value: str) -> str:
    try:
        return datetime.strptime(value, "%Y-%m").strftime("%Y/%m")
    except ValueError as error:
        raise argparse.ArgumentTypeError("use a basho month in YYYY-MM format") from error


def _load_history(history_zip: Path | None) -> tuple[History, str]:
    if history_zip is None:
        try:
            return get_history(), "live store"
        except SystemExit:
            history_zip = DEFAULT_HISTORY_ZIP
            print(f"Live store unavailable; using History zip fallback: {history_zip}")

    archive = history_zip.resolve()
    if not archive.is_file() or archive.suffix.lower() != ".zip":
        raise FileNotFoundError(f"History zip not found: {archive}")
    return load_history_with_annotations(str(archive.with_suffix(""))), str(archive)


def write_pairwise_png(snapshot: PairwiseSnapshot, order: SortOrder, path: Path) -> None:
    """Save a grid-only image with the same light-mode colours as the HTML map."""
    rows = snapshot.ordered(order)
    neutral = ImageColor.getrgb(EVEN_COLOR)
    loss = ImageColor.getrgb(LOSS_COLOR)
    win = ImageColor.getrgb(WIN_COLOR)
    pixels = []
    for row in rows:
        for column in rows:
            probability = win_probability(row.rating, column.rating, q=snapshot.q)
            target = win if probability >= 0.5 else loss
            strength = color_strength(probability)
            pixels.append(tuple(round(a + (b - a) * strength) for a, b in zip(neutral, target)))

    image = Image.new("RGB", (len(rows), len(rows)))
    image.putdata(pixels)
    side = len(rows) * CELL_SIZE
    path.parent.mkdir(parents=True, exist_ok=True)
    image.resize((side, side), Image.Resampling.NEAREST).save(path)


def main() -> None:
    started = perf_counter()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=_month, required=True, metavar="YYYY-MM")
    parser.add_argument("--end", type=_month, required=True, metavar="YYYY-MM")
    parser.add_argument(
        "--all-days", action="store_true",
        help=f"Export every available day instead of just Day {DEFAULT_DAY}.",
    )
    parser.add_argument(
        "--history-zip", type=Path,
        help="Use this annotated History zip instead of the live store and its automatic fallback.",
    )
    parser.add_argument("--ratings-root", type=Path, default=DEFAULT_RATINGS_ROOT)
    parser.add_argument("--output-root", type=Path, default=DEFAULT_OUTPUT_ROOT / "samples")
    parser.add_argument("--division", choices=tuple(DIVISIONS), default="makuuchi")
    args = parser.parse_args()

    if args.start > args.end:
        parser.error("--start must be at or before --end")
    try:
        history, history_source = _load_history(args.history_zip)
    except FileNotFoundError as error:
        parser.error(str(error))
    print(f"History source: {history_source}")
    dates = sorted(date for date in history if args.start <= str(date) <= args.end)
    if not dates:
        parser.error("No basho in the selected history and month range")
    manifest, ratings_by_date = load_day_end_ratings(args.ratings_root)
    q = float(manifest.get("q", math.nan))
    if not math.isfinite(q) or q <= 0:
        parser.error("Elo-89 manifest contains no positive finite q")

    snapshots = []
    skipped = 0
    for date in dates:
        ratings_by_day = ratings_by_date.get(str(date), {})
        if not args.all_days and str(DEFAULT_DAY) not in ratings_by_day:
            print(f"Skipping {date}: no saved Day {DEFAULT_DAY} Elo-89 ratings")
            skipped += 1
            continue
        if not ratings_by_day:
            parser.error(f"No daily Elo-89 ratings for {date}")
        days = sorted(ratings_by_day, key=int) if args.all_days else (str(DEFAULT_DAY),)
        banzuke = history(date).banzuke
        for day in days:
            snapshots.append(build_snapshot(
                basho=date, latest_day=int(day), banzuke=banzuke,
                ratings=ratings_by_day[day], division=DIVISIONS[args.division], q=q,
            ))

    if not snapshots:
        parser.error(f"No saved Day {DEFAULT_DAY} ratings in the selected basho range")

    for snapshot in snapshots:
        month = snapshot.basho.replace("/", "-")
        filename = f"{month}_day{snapshot.latest_day:02d}_{snapshot.division}.png"
        write_pairwise_png(snapshot, "chii", args.output_root / "chii-order" / filename)
        write_pairwise_png(snapshot, "rating", args.output_root / "elo-order" / filename)

    print(f"Wrote {2 * len(snapshots)} PNGs for {len(dates) - skipped} basho to {args.output_root.resolve()}")
    print(f"Total run time: {perf_counter() - started:.2f} seconds")


if __name__ == "__main__":
    main()
