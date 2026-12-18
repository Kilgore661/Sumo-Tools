"""Produce one complete post-1988 Elo-89 site-data bundle."""

from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from src.analysis.chii_prediction.export_validation_chart import (
    SITE_CHART_PATH,
    export_production_chart_data,
)
from src.analysis.elo89 import Elo89Artifacts, produce_elo89
from src.analysis.elo89.producer import DEFAULT_PRIOR
from src.analysis.ages.average_age_by_division import produce_average_age_by_division
from src.analysis.prospects import produce as produce_prospects
from src.analysis.surprises.producer import produce_surprises
from src.infra.get_bios.api import load_bio_store
from src.infra.get_bios.career_rows import DEFAULT_RIKISHI_PAGES
from src.infra.get_bios.parser import OUTPUT_JSON as DEFAULT_BIOS_JSON
from src.infra.parser.parser2_utils import RESULTS_DIR
from src.infra.new_banzuke.api import NewBanzuke
from src.infra.torikumi import Future
from src.sumo_core.History import History

from .banzuke_changes import produce_banzuke_changes
from .basho_results import produce_basho_results
from .career_comparisons import produce_career_comparisons
from .divisional_comparison import (
    SURFACE_ARTIFACT_ID,
    SURFACE_PATH,
    SURFACE_PRODUCER,
    produce_divisional_comparison,
)
from .highest_rating import produce_highest_rating
from .model_independent import produce_model_independent
from .prospects import produce_prospects_site_data
from .rating_changes import produce_rating_changes
from .rikishi_bio_data import produce_rikishi_bio_data
from .standings import produce_standings
from .typical_rating_values import produce_typical_rating_values
from .torikumi import produce_torikumi
from .win_probability import produce_win_probability_by_standing


DEFAULT_OUTPUT_ROOT = Path("files/output/analysis/site89_bundle")
DEFAULT_BANZUKE_SOURCE = Path("files/output/bcr")


def produce_site89_bundle(
    *,
    history: History,
    output_root: Path = DEFAULT_OUTPUT_ROOT,
    history_source: str = "provided History",
    banzuke_source_root: Path = DEFAULT_BANZUKE_SOURCE,
    prior_path: Path = DEFAULT_PRIOR,
    future: Future | None = None,
    new_banzuke: NewBanzuke | None = None,
    results_root: Path = Path(RESULTS_DIR),
    career_pages_root: Path = DEFAULT_RIKISHI_PAGES,
    progress: Callable[[str], None] | None = None,
) -> Path:
    report = progress if progress is not None else lambda _message: None
    dates = sorted(history)
    if not dates or str(dates[0]) != "1989/01":
        raise ValueError("The site89 production History must begin at 1989/01")
    if output_root.exists():
        shutil.rmtree(output_root)
    site_root = output_root / "site"
    work_root = output_root / "sources"
    site_root.mkdir(parents=True)

    elo_root = work_root / "elo89"
    report("Replaying Elo-89 ratings...")
    produce_elo89(
        history=history,
        output_root=elo_root,
        prior_path=prior_path,
        history_source=history_source,
    )
    report("Loading the Elo-89 rating snapshots and bout forecasts...")
    ratings = Elo89Artifacts.load(elo_root)
    current_date = dates[-1]
    current_cutoff = history[current_date].summary.last_defined()
    if future is None:
        future_date = (
            new_banzuke.date
            if new_banzuke is not None and new_banzuke.date > current_date
            else current_date
        )
        future = Future(
            date=future_date,
            completed_through=(
                current_cutoff if future_date == current_date else None
            ),
            days=(),
            generated_at=datetime.now(timezone.utc),
        )
    upcoming_banzuke = None
    if future.date not in history:
        if new_banzuke is None or new_banzuke.date != future.date:
            actual = None if new_banzuke is None else str(new_banzuke.date)
            raise ValueError(
                f"Torikumi target {future.date} is outside History but matching "
                f"New Banzuke is {actual}"
            )
        upcoming_banzuke = new_banzuke.to_banzuke()
    elif new_banzuke is not None and new_banzuke.date > current_date:
        raise ValueError(
            f"Torikumi snapshot {future.date} is stale relative to published "
            f"New Banzuke {new_banzuke.date}"
        )
    report("Loading rikishi bios...")
    bios = load_bio_store()
    report("Producing the Torikumi artifact...")
    artifacts = {
        # Keep these reports at artifact boundaries: some producers take long
        # enough that a silent build otherwise looks stalled.
        "torikumi": produce_torikumi(
            history=history,
            future=future,
            ratings=ratings,
            output_root=site_root / "current-sumo/torikumi/data",
            upcoming_banzuke=upcoming_banzuke,
        )
    }
    report("Producing model-independent history artifacts...")
    artifacts.update(
        produce_model_independent(
            history=history,
            work_root=work_root / "model-independent",
            site_root=site_root,
        )
    )

    report("Producing surprise measurements...")
    surprise_run = produce_surprises(
        ratings=ratings,
        output_root=work_root / "surprises",
    )
    report("Producing basho results and career comparisons...")
    artifacts["basho_results_browser"] = produce_basho_results(
        history=history,
        ratings=ratings,
        surprises=surprise_run,
        output_root=site_root / "sumo-history/basho-results/data",
    )
    artifacts["career_comparisons"] = produce_career_comparisons(
        history=history,
        ratings=ratings,
        output_root=site_root / "rikishi/career-comparisons/data",
    )
    report("Producing rating records and current-sumo artifacts...")
    artifacts["rating_changes"] = produce_rating_changes(
        history=history,
        ratings=ratings,
        output_root=site_root / "current-sumo/rating-changes/data",
    )
    artifacts["highest_rating"] = (
        produce_highest_rating(
            history=history,
            ratings=ratings,
            output_root=site_root / "sumo-history/records/highest-rating/data",
        ),
    )
    artifacts["banzuke_changes"] = produce_banzuke_changes(
        history=history,
        structural_source_root=banzuke_source_root,
        ratings=ratings,
        output_root=site_root / "current-sumo/banzuke-changes",
    )
    report("Producing model diagnostics and standings...")
    elo_validation_path = site_root / SITE_CHART_PATH
    export_production_chart_data(ratings.bout_ledger, elo_validation_path)
    artifacts["elo_validation"] = (elo_validation_path,)
    artifacts["typical_rating_values"] = (
        produce_typical_rating_values(
            ratings=ratings,
            output_root=site_root / "ratings-models/rating-and-rank/typical-rating-values/data",
        ),
    )
    artifacts["win_probability_by_standing"] = produce_win_probability_by_standing(
        history=history,
        ratings=ratings,
        output_root=site_root / "ratings-models/observed-vs-modelled/win-probability-by-standing/data",
    )
    artifacts[SURFACE_ARTIFACT_ID] = (
        produce_divisional_comparison(
            history=history,
            day_end_ratings=ratings.day_end_ratings,
            q=float(ratings.manifest["q"]),
            output_path=site_root / SURFACE_PATH,
        ),
    )
    artifacts["standings_by_wins"] = produce_standings(
        history=history,
        output_root=site_root / "current-sumo/standings-by-wins/data",
    )
    report("Producing age analysis...")
    artifacts["average_age_by_division"] = (
        produce_average_age_by_division(
            history=history,
            bios=bios,
            output_root=site_root / "age/average-age-by-division/data",
            results_root=results_root,
        ),
    )
    report("Producing san'yaku prospects analysis...")
    prospects_root = work_root / "prospects"
    produce_prospects(
        history=history,
        bios=bios,
        results_root=results_root,
        output_root=prospects_root,
        career_pages_root=career_pages_root,
        source_manifest={
            "history": history_source,
            "bios": str(DEFAULT_BIOS_JSON),
            "daily_results": str(results_root),
            "rikishi_pages": str(career_pages_root),
        },
    )
    artifacts["prospects"] = produce_prospects_site_data(
        history=history,
        prospects_root=prospects_root,
        output_root=site_root / "age/prospects/data",
    )
    report("Producing rikishi bio data...")
    artifacts["rikishi_bio_data"] = (
        produce_rikishi_bio_data(
            history=history,
            bios=bios,
            output_root=site_root / "rikishi/bio-data/data",
        ),
    )

    expected = {
        "average_age_by_division", "banzuke_changes", "banzuke_division_by_era", "basho_results_browser",
        "career_comparisons", "career_length", "division_stability", SURFACE_ARTIFACT_ID, "elo_validation", "finish_by_chii",
        "first_chii_appearance", "highest_rating", "longest_careers",
        "fastest_risers",
        "makuuchi_rank_by_era", "most_career_losses", "most_career_wins",
        "most_consecutive_bouts", "most_consecutive_bouts_refined", "rank_at_retirement", "rating_changes",
        "prospects", "rikishi_bio_data", "standings_by_wins", "torikumi", "typical_rating_values", "win_probability_by_standing",
    }
    if set(artifacts) != expected:
        raise AssertionError(f"Incomplete site89 artifact set: {sorted(set(artifacts) ^ expected)}")
    producer_names = {key: "src.analysis.site89.model_independent" for key in expected}
    producer_names.update(
        {
            "banzuke_changes": "src.analysis.site89.banzuke_changes",
            "average_age_by_division": "src.analysis.ages.average_age_by_division",
            "basho_results_browser": "src.analysis.site89.basho_results",
            "career_comparisons": "src.analysis.site89.career_comparisons",
            SURFACE_ARTIFACT_ID: SURFACE_PRODUCER,
            "elo_validation": "src.analysis.chii_prediction.export_validation_chart",
            "prospects": "src.analysis.site89.prospects",
            "highest_rating": "src.analysis.site89.highest_rating",
            "longest_careers": "src.analysis.site89.longest_careers",
            "fastest_risers": "src.analysis.fastest.milestone_matrix",
            "rating_changes": "src.analysis.site89.rating_changes",
            "rikishi_bio_data": "src.analysis.site89.rikishi_bio_data",
            "standings_by_wins": "src.analysis.site89.standings",
            "torikumi": "src.analysis.site89.torikumi",
            "typical_rating_values": "src.analysis.site89.typical_rating_values",
            "win_probability_by_standing": "src.analysis.site89.win_probability",
        }
    )
    manifest = {
        "schema_version": 1,
        "model_id": "elo-89",
        "history": {
            "source": history_source,
            "start": str(dates[0]),
            "end": str(dates[-1]),
        },
        "rating_run": "sources/elo89/manifest.json",
        "surprise_run": "sources/surprises/manifest.json",
        "artifacts": [
            {
                "id": artifact_id,
                "producer": producer_names[artifact_id],
                "files": [path.relative_to(site_root).as_posix() for path in paths],
            }
            for artifact_id, paths in sorted(artifacts.items())
        ],
    }
    report("Writing and validating the site-data manifest...")
    (output_root / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    return output_root
