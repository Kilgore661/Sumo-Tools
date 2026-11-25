"""Produce, assemble and deploy the Sumo '89 site from the live store."""

from __future__ import annotations

from pathlib import Path
from time import perf_counter

from src.analysis.site89.producer import produce_site89_bundle
from src.infra.history_artifacts import POST_1988_START_YEAR, history_from_year
from src.infra.live_store.api import get_history
from src.infra.new_banzuke.api import NEW_BANZUKE_JSON, load_new_banzuke
from src.infra.torikumi import load_future
from src.infra.torikumi.persistence import DEFAULT_FUTURE_PATH
from src.products.make_site89.__main__ import (
    build_parser,
    main as run_make_site89,
    prepare_deployment_targets,
    reject_conflicting_modes,
)


def main(argv: list[str] | None = None) -> None:
    """Run the live-store-first Sumo '89 production and deployment workflow."""

    args = build_parser().parse_args(argv)
    reject_conflicting_modes(args)
    if not args.build_only:
        print("Checking deployment targets...", flush=True)
    prepared_targets = prepare_deployment_targets(args)
    started = perf_counter()

    def progress(message: str) -> None:
        print(f"[{perf_counter() - started:6.1f}s] {message.rstrip('.')}...", flush=True)

    if not args.no_build:
        progress("Loading History from the live store")
        full_history = get_history()
        progress("Selecting post-1988 History and loading schedule inputs")
        history = history_from_year(full_history, POST_1988_START_YEAR)
        future_path = Path(DEFAULT_FUTURE_PATH)
        new_banzuke_path = Path(NEW_BANZUKE_JSON)
        future = load_future(future_path) if future_path.is_file() else None
        new_banzuke = (
            load_new_banzuke(new_banzuke_path) if new_banzuke_path.is_file() else None
        )
        progress("Preparing the site-data bundle")
        produce_site89_bundle(
            history=history,
            output_root=args.data_bundle,
            history_source="live store (selected from 1989/01)",
            future=future,
            new_banzuke=new_banzuke,
            progress=progress,
        )
        print(f"Produced site-data bundle: {args.data_bundle}", flush=True)

    if args.no_build:
        progress("Deploying the existing site")
    elif args.build_only:
        progress("Assembling the static site")
    else:
        progress("Assembling and deploying the static site")
    run_make_site89(argv, prepared_targets=prepared_targets)
    print(f"Complete run after {perf_counter() - started:.1f}s")


if __name__ == "__main__":
    main()
