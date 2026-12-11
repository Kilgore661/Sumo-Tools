"""Refresh only the Divisional Comparison Surface in an existing site bundle."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from src.analysis.elo89.api import load_day_end_ratings
from src.infra.live_store.api import get_history
from src.infra.persistence.annotated_serialiser import load_history_with_annotations
from src.sumo_core.History import History

from .divisional_comparison import (
    SURFACE_ARTIFACT_ID,
    SURFACE_PATH,
    SURFACE_PRODUCER,
    produce_divisional_comparison,
)
from .producer import DEFAULT_OUTPUT_ROOT


def refresh_divisional_comparison(bundle_root: Path, *, history_zip: Path | None = None) -> Path:
    bundle_root = bundle_root.resolve()
    manifest_path = bundle_root / "manifest.json"
    original = manifest_path.read_bytes()
    manifest = json.loads(original)
    site_root = bundle_root / "site"
    if manifest.get("model_id") != "elo-89" or manifest.get("schema_version") != 1 or not site_root.is_dir():
        raise ValueError(f"Not an existing Elo-89 site-data bundle: {bundle_root}")

    artifact_list = manifest["artifacts"]
    surface_entries = [entry for entry in artifact_list if entry["id"] == SURFACE_ARTIFACT_ID]
    if len(surface_entries) > 1 or (surface_entries and surface_entries[0]["files"] != [SURFACE_PATH]):
        raise ValueError("Existing surface manifest entry has unexpected files or duplicate entries")
    if any(SURFACE_PATH in entry["files"] for entry in artifact_list if entry["id"] != SURFACE_ARTIFACT_ID):
        raise ValueError(f"Another artifact already declares {SURFACE_PATH}")
    surface_entry = {"id": SURFACE_ARTIFACT_ID, "producer": SURFACE_PRODUCER, "files": [SURFACE_PATH]}
    manifest_changed = not surface_entries or surface_entries[0] != surface_entry
    if surface_entries:
        artifact_list[artifact_list.index(surface_entries[0])] = surface_entry
    else:
        artifact_list.append(surface_entry)

    run_relative = Path(manifest["rating_run"])
    run_manifest = (bundle_root / run_relative).resolve()
    if run_relative.is_absolute() or not run_manifest.is_relative_to(bundle_root) or run_manifest.name != "manifest.json":
        raise ValueError("The bundle must point to a saved Elo-89 rating manifest inside the bundle")
    ratings_manifest, daily = load_day_end_ratings(run_manifest.parent)
    history_meta = manifest["history"]
    start, end = history_meta["start"], history_meta["end"]
    ratings_history = ratings_manifest["history"]
    if (ratings_history["start"], ratings_history["end"]) != (start, end):
        raise ValueError(f"Saved Elo-89 ratings cover a different date range from the bundle ({start} to {end})")
    q = float(ratings_manifest["q"])
    if not math.isfinite(q) or q <= 0:
        raise ValueError("Saved Elo-89 ratings have no positive finite q")

    history = _load_history(history_zip, source=history_meta.get("source", ""), end=end)
    history = History({date: basho for date, basho in history.items() if start <= str(date) <= end})
    dates = {str(date) for date in history}
    if not dates or min(dates) != start or max(dates) != end or set(daily) - dates:
        raise ValueError(f"History does not cover the saved Elo-89 run ({start} to {end})")

    target = site_root / SURFACE_PATH
    with TemporaryDirectory(prefix=".surface-refresh-", dir=bundle_root) as stage:
        staging = Path(stage)
        payload = produce_divisional_comparison(
            history=history, day_end_ratings=daily, q=q, output_path=staging / "surfaces.json",
        )
        if manifest_changed:
            staged_manifest = staging / "manifest.json"
            staged_manifest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            backup = staging / "previous-surfaces.json"
            if target.is_file():
                shutil.copyfile(target, backup)
        if manifest_path.read_bytes() != original:
            raise ValueError("The bundle manifest changed during refresh. Run the command again.")
        target.parent.mkdir(parents=True, exist_ok=True)
        payload.replace(target)
        if manifest_changed:
            try:
                staged_manifest.replace(manifest_path)
            except OSError:
                if backup.is_file():
                    backup.replace(target)
                else:
                    target.unlink()
                raise
    return target


def _load_history(history_zip: Path | None, *, source: str, end: str) -> History:
    if history_zip is None:
        recorded = Path(source)
        if recorded.suffix.lower() == ".zip" or (source and recorded.with_suffix(".zip").is_file()):
            history_zip = recorded
        else:
            try:
                return get_history()
            except SystemExit:
                year = end.split("/", 1)[0]
                history_zip = Path("files/output/Historys") / f"1958_01 to {year}_11.zip"
                print(f"Live store unavailable; trying History zip: {history_zip}")

    archive = history_zip if history_zip.suffix.lower() == ".zip" else history_zip.with_suffix(".zip")
    if not archive.is_file():
        raise FileNotFoundError(f"History zip not found: {archive}. Supply the bundle's snapshot with --history-zip.")
    print(f"History source: {archive.resolve()}")
    return load_history_with_annotations(str(archive.resolve().with_suffix("")))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-bundle", type=Path, default=DEFAULT_OUTPUT_ROOT)
    parser.add_argument("--history-zip", type=Path, help="Use this annotated History archive.")
    args = parser.parse_args(argv)
    try:
        output = refresh_divisional_comparison(args.data_bundle, history_zip=args.history_zip)
    except (KeyError, OSError, ValueError) as error:
        parser.error(str(error))
    print(f"Refreshed {output}")
    print(f"Bundle manifest: {args.data_bundle.resolve() / 'manifest.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
