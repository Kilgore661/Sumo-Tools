"""Command-line entry point for producing a make_site89 data bundle."""

from __future__ import annotations

import argparse
from pathlib import Path
from time import perf_counter

from src.infra.history_artifacts import POST_1988_START_YEAR, history_from_year
from src.infra.live_store.api import get_history
from src.infra.persistence.annotated_serialiser import load_history_with_annotations
from src.infra.torikumi import load_future
from src.infra.torikumi.persistence import DEFAULT_FUTURE_PATH
from src.analysis.elo89.producer import DEFAULT_PRIOR

from .producer import DEFAULT_BANZUKE_SOURCE, DEFAULT_OUTPUT_ROOT, produce_site89_bundle


def main(argv: list[str] | None = None) -> int:
    started = perf_counter()

    def report(message: str) -> None:
        elapsed = perf_counter() - started
        print(f"[site89 +{elapsed:6.1f}s] {message}", flush=True)

    parser = argparse.ArgumentParser(description="Produce the complete Elo-89 site-data bundle.")
    parser.add_argument(
        "--history-zip",
        type=Path,
        help="Explicit History snapshot; omit to use the live store.",
    )
    parser.add_argument("--output-root", type=Path, default=DEFAULT_OUTPUT_ROOT)
    parser.add_argument("--banzuke-source-root", type=Path, default=DEFAULT_BANZUKE_SOURCE)
    parser.add_argument(
        "--prior",
        type=Path,
        default=DEFAULT_PRIOR,
        help="Fixed Elo-89 entrant prior; ordinary production uses the canonical default.",
    )
    parser.add_argument(
        "--future",
        type=Path,
        default=DEFAULT_FUTURE_PATH,
        help="Future snapshot; if absent, publish an empty Torikumi artifact.",
    )
    args = parser.parse_args(argv)
    if args.history_zip is None:
        report("Loading History from the live store...")
        history = history_from_year(get_history(), POST_1988_START_YEAR)
        history_source = "live store (selected from 1989/01)"
    else:
        report(f"Loading History snapshot {args.history_zip}...")
        zipless = (
            args.history_zip.with_suffix("")
            if args.history_zip.suffix == ".zip"
            else args.history_zip
        )
        history = history_from_year(
            load_history_with_annotations(str(zipless)),
            POST_1988_START_YEAR,
        )
        history_source = str(args.history_zip)
    dates = sorted(history)
    report(
        f"Selected {len(dates)} basho from {dates[0]} through {dates[-1]}."
    )
    if args.future.is_file():
        report(f"Loading Future snapshot {args.future}...")
        future = load_future(args.future)
    else:
        report("No Future snapshot found; Torikumi will use the empty fallback.")
        future = None
    report(f"Producing site-data bundle in {args.output_root}...")
    root = produce_site89_bundle(
        history=history,
        output_root=args.output_root,
        history_source=history_source,
        banzuke_source_root=args.banzuke_source_root,
        prior_path=args.prior,
        future=future,
        progress=report,
    )
    report(f"Completed site-data bundle: {root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
