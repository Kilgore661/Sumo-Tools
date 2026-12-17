"""Command-line entry point for the surprises exploratory producer."""

from __future__ import annotations

import argparse
from pathlib import Path

from .explore import DIVISIONS, produce_exploration


DEFAULT_ELO_ROOT = Path("files/output/analysis/site89_bundle/sources/elo89")
DEFAULT_NAMES_ROOT = Path(
    "files/output/analysis/site89_bundle/site/sumo-history/basho-results/data/by-basho"
)
DEFAULT_OUTPUT_ROOT = Path("files/output/analysis/surprises")
DEFAULT_EPOCH = "1989/01"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Compile empirical distributions of actual minus expected Elo-89 "
            "wins after each rated fight for one division."
        )
    )
    parser.add_argument(
        "--elo-root",
        type=Path,
        default=DEFAULT_ELO_ROOT,
        help=f"Saved Elo-89 run. Default: {DEFAULT_ELO_ROOT}",
    )
    parser.add_argument(
        "--names-root",
        type=Path,
        default=DEFAULT_NAMES_ROOT,
        help=(
            "Optional directory of by-basho result CSVs used only for public "
            f"names. Default: {DEFAULT_NAMES_ROOT}"
        ),
    )
    parser.add_argument(
        "--division",
        choices=DIVISIONS,
        default="makuuchi",
        help="Division to analyse. Default: makuuchi",
    )
    parser.add_argument(
        "--epoch",
        default=DEFAULT_EPOCH,
        help=f"First represented basho in YYYY/MM form. Default: {DEFAULT_EPOCH}",
    )
    parser.add_argument(
        "--start-fight",
        type=int,
        default=5,
        help="First completed rated fight included in summaries. Default: 5",
    )
    parser.add_argument(
        "--histogram-width",
        type=float,
        default=0.25,
        help="Surprise-win width of empirical histogram bins. Default: 0.25",
    )
    parser.add_argument(
        "--tail-count",
        type=int,
        default=12,
        help="Examples retained at each end of each fight-count distribution. Default: 12",
    )
    parser.add_argument(
        "--output-root",
        type=Path,
        default=DEFAULT_OUTPUT_ROOT,
        help=f"Output directory. Default: {DEFAULT_OUTPUT_ROOT}",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    outputs = produce_exploration(
        elo_root=args.elo_root,
        names_root=args.names_root if args.names_root.exists() else None,
        output_root=args.output_root,
        division=args.division,
        epoch=args.epoch,
        start_fight=args.start_fight,
        histogram_width=args.histogram_width,
        tail_count=args.tail_count,
    )
    print(f"Division: {args.division}")
    print(f"Epoch: {args.epoch}")
    print(f"Fight observations: {outputs['observation_count']:,}")
    print(f"Represented basho: {outputs['basho_count']:,}")
    print(f"Report: {outputs['report']}")
    print(f"Output root: {args.output_root}")


if __name__ == "__main__":
    main()
