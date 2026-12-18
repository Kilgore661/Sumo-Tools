"""Canonical make_site89 site definition.

This copies the useful public-site declaration shape from make_site, but stops
before the old ViewSpec/rendering dispatch. Each page points at an ArtifactRef
that can later be resolved into the Publication UI Model.
"""

from __future__ import annotations

from .models import ArtifactRef, PageDefinition, PageRegistry, PageStatus, SiteDefinition
from .navigation import PUBLIC_NAVIGATION, RESEARCH_NAVIGATION
from .p89_chart import P89_CHART_ID, P89_CHART_TITLE
from .technical_account import ACCOUNT_PAGES


def artifact(id: str, kind: str, *, producer: str | None = None) -> ArtifactRef:
    return ArtifactRef(id=id, kind=kind, producer=producer)


PAGES = PageRegistry(
    pages={
        "what_this_site_is": PageDefinition(
            id="what_this_site_is",
            title="What this site is",
            summary="",
            status=PageStatus.PROMOTED,
            artifact=artifact("what_this_site_is", "prose"),
        ),
        "research": PageDefinition(
            id="research",
            title="Research",
            summary="",
            status=PageStatus.PROMOTED,
            artifact=artifact("research", "prose"),
        ),
        "divisional_comparison_surface": PageDefinition(
            id="divisional_comparison_surface",
            title="Divisional Comparison Surface",
            summary="Elo-89 bout probabilities across makuuchi",
            status=PageStatus.PROMOTED,
            artifact=artifact("divisional_comparison_surface", "chart"),
        ),
        "promotion_yokozuna": PageDefinition(
            id="promotion_yokozuna",
            title="Yokozuna promotion",
            summary="",
            status=PageStatus.PROMOTED,
            artifact=artifact("promotion_yokozuna", "prose"),
        ),
        "promotion_ozeki": PageDefinition(
            id="promotion_ozeki",
            title="Ozeki promotion",
            summary="",
            status=PageStatus.PROMOTED,
            artifact=artifact("promotion_ozeki", "prose"),
        ),
        "why_ratings": PageDefinition(
            id="why_ratings",
            title="Why ratings?",
            summary="",
            status=PageStatus.PROMOTED,
            artifact=artifact("why_ratings", "prose"),
        ),
        "elo_explanation": PageDefinition(
            id="elo_explanation",
            title="Elo Ratings",
            summary="",
            status=PageStatus.PROMOTED,
            artifact=artifact("elo_explanation", "prose"),
        ),
        **{
            section.page_id: PageDefinition(
                id=section.page_id,
                title=section.heading,
                summary="",
                status=PageStatus.PROMOTED,
                artifact=artifact(section.page_id, "prose"),
            )
            for section in ACCOUNT_PAGES
        },
        "elo89_assumptions": PageDefinition(
            id="elo89_assumptions",
            title="Assumptions",
            summary="",
            status=PageStatus.PROMOTED,
            artifact=artifact("elo89_assumptions", "prose"),
        ),
        "elo_validation": PageDefinition(
            id="elo_validation",
            title="Elo89 prediction vs Banzuke Favourite",
            summary=(
                "Difference in winner-picking accuracy between Elo89 and picking "
                "the higher-ranked rikishi, averaged over 12 basho."
            ),
            status=PageStatus.PROMOTED,
            artifact=artifact("elo_validation", "chart"),
        ),
        "elo89_vs_chii": PageDefinition(
            id="elo89_vs_chii",
            title="Elo-89 vs Chii",
            summary="",
            status=PageStatus.PROMOTED,
            artifact=artifact("elo89_vs_chii", "prose"),
        ),
        P89_CHART_ID: PageDefinition(
            id=P89_CHART_ID,
            title=P89_CHART_TITLE,
            summary="The accepted Elo-89 entrant prior across all paired banzuke positions.",
            status=PageStatus.PROMOTED,
            artifact=artifact(P89_CHART_ID, "chart"),
        ),
        "banzuke_changes": PageDefinition(
            id="banzuke_changes",
            title="The Banzuke",
            summary="",
            status=PageStatus.PROMOTED,
            artifact=artifact(
                "banzuke_changes",
                "table_app",
                producer="banzuke_compare",
            ),
        ),
        "torikumi": PageDefinition(
            id="torikumi",
            title="Torikumi",
            summary="Day-by-day bouts, fair Elo89 odds and prediction results.",
            status=PageStatus.PROMOTED,
            artifact=artifact(
                "torikumi",
                "indexed_table",
                producer="site89.torikumi",
            ),
        ),
        "standings_by_wins": PageDefinition(
            id="standings_by_wins",
            title="Rolling Wins-Based Ranking",
            summary="Rikishi ranked by average wins over a selected number of recent basho.",
            status=PageStatus.PROMOTED,
            artifact=artifact(
                "standings_by_wins",
                "table_app",
                producer="standings",
            ),
        ),
        "rating_changes": PageDefinition(
            id="rating_changes",
            title="Rating Changes",
            summary="Rikishi ranked by Elo-89 change over a selected recent-basho window.",
            status=PageStatus.PROMOTED,
            artifact=artifact(
                "rating_changes",
                "table",
                producer="rating.rating_changes",
            ),
        ),
        "finish_by_chii": PageDefinition(
            id="finish_by_chii",
            title="Finish Chances by Wins",
            summary=(
                "How often rikishi at a selected chii finished near the top or "
                "bottom of their division by wins."
            ),
            status=PageStatus.PROMOTED,
            artifact=artifact(
                "finish_by_chii",
                "chart",
                producer="misc.finish_by_chii",
            ),
        ),
        "banzuke_division_by_era": PageDefinition(
            id="banzuke_division_by_era",
            title="Banzuke Structure by Era",
            summary="How the size and division makeup of the banzuke changed over time.",
            status=PageStatus.PROMOTED,
            artifact=artifact("banzuke_division_by_era", "chart"),
        ),
        "makuuchi_rank_by_era": PageDefinition(
            id="makuuchi_rank_by_era",
            title="Makuuchi Structure by Era",
            summary="How the lower edge of the top division changed over time.",
            status=PageStatus.PROMOTED,
            artifact=artifact("makuuchi_rank_by_era", "chart"),
        ),
        "division_stability": PageDefinition(
            id="division_stability",
            title="Division Persistence",
            summary=(
                "How consistently each basho's division members stayed in the "
                "same division across that basho and the previous 10."
            ),
            status=PageStatus.PROMOTED,
            artifact=artifact("division_stability", "chart"),
        ),
        "average_age_by_division": PageDefinition(
            id="average_age_by_division",
            title="Average Age by Division",
            summary="How the average age of banzuke rikishi in each division changed over time.",
            status=PageStatus.PROMOTED,
            artifact=artifact(
                "average_age_by_division",
                "chart",
                producer="analysis.ages.average_age_by_division",
            ),
        ),
        "prospects": PageDefinition(
            id="prospects",
            title="San'yaku Prospects",
            summary="How historical chances of reaching san'yaku changed with a rikishi's rank and age.",
            status=PageStatus.PROMOTED,
            artifact=artifact("prospects", "chart", producer="analysis.prospects"),
        ),
        "first_chii_appearance": PageDefinition(
            id="first_chii_appearance",
            title="First Chii Appearance",
            summary=(
                "Earliest observed bout appearance at "
                '<a href="https://sumodb.sumogames.de/">SumoDB</a> for each chii.'
            ),
            status=PageStatus.EXCLUDED,
            artifact=artifact("first_chii_appearance", "chart"),
        ),
        "career_comparisons": PageDefinition(
            id="career_comparisons",
            title="Rikishi History",
            summary="Progress from hatsu dohyo to current date/intai.",
            status=PageStatus.PROMOTED,
            artifact=artifact(
                "career_comparisons",
                "chart",
                producer="make_site89.perf_chart",
            ),
        ),
        "rikishi_bio_data": PageDefinition(
            id="rikishi_bio_data",
            title="Rikishi bio data",
            summary="Age and latest available body measurements for rikishi on the latest banzuke.",
            status=PageStatus.PROMOTED,
            artifact=artifact(
                "rikishi_bio_data",
                "table",
                producer="site89.rikishi_bio_data",
            ),
        ),
        "win_probability_by_standing": PageDefinition(
            id="win_probability_by_standing",
            title="Win Probability by Ranks",
            summary="How likely is one rikishi to beat another based on rank?",
            status=PageStatus.PROMOTED,
            artifact=artifact(
                "win_probability_by_standing",
                "chart",
                producer="probability.matchups",
            ),
        ),
        "basho_results_browser": PageDefinition(
            id="basho_results_browser",
            title="Basho Results",
            summary="Historical and current basho results by division.",
            status=PageStatus.PROMOTED,
            artifact=artifact(
                "basho_results_browser",
                "table",
                producer="sumo_history.basho_results",
            ),
        ),
        "rank_at_retirement": PageDefinition(
            id="rank_at_retirement",
            title="Rank at Retirement",
            summary="Final observed rank group for retired rikishi.",
            status=PageStatus.PROMOTED,
            artifact=artifact(
                "rank_at_retirement",
                "chart",
                producer="sumo_history.career_lifecycle.rank_at_retirement",
            ),
        ),
        "career_length": PageDefinition(
            id="career_length",
            title="Career Length",
            summary="Observed rikishi career lengths from banzuke appearances.",
            status=PageStatus.PROMOTED,
            artifact=artifact(
                "career_length",
                "chart",
                producer="sumo_history.career_lifecycle.career_length",
            ),
        ),
        "most_consecutive_bouts": PageDefinition(
            id="most_consecutive_bouts",
            title="Most Consecutive Bouts",
            summary="Rikishi with the longest policy-continuous bout appearance streaks.",
            status=PageStatus.PROMOTED,
            artifact=artifact(
                "most_consecutive_bouts",
                "table",
                producer="sumo_history.records.consecutive_bouts",
            ),
        ),
        "most_consecutive_bouts_refined": PageDefinition(
            id="most_consecutive_bouts_refined",
            title="Most Consecutive Bouts — Refined Candidate",
            summary="Provisional window-adjudicated longest appearance streaks for sanity checking.",
            status=PageStatus.PROMOTED,
            artifact=artifact(
                "most_consecutive_bouts_refined",
                "table",
                producer="sumo_history.records.consecutive_bouts_v2",
            ),
        ),
        "most_career_wins": PageDefinition(
            id="most_career_wins",
            title="Most Career Wins",
            summary="Rikishi with the greatest number of career wins.",
            status=PageStatus.PROMOTED,
            artifact=artifact(
                "most_career_wins",
                "table",
                producer="sumo_history.records.career_wins",
            ),
        ),
        "most_career_losses": PageDefinition(
            id="most_career_losses",
            title="Most Career Losses",
            summary="Rikishi with the greatest number of career losses.",
            status=PageStatus.PROMOTED,
            artifact=artifact(
                "most_career_losses",
                "table",
                producer="sumo_history.records.career_losses",
            ),
        ),
        "highest_rating": PageDefinition(
            id="highest_rating",
            title="Highest Elo-89 Rating",
            summary="Rikishi ranked by maximum observed Elo-89 rating.",
            status=PageStatus.PROMOTED,
            artifact=artifact(
                "highest_rating",
                "table",
                producer="sumo_history.records.highest_rating",
            ),
        ),
        "longest_careers": PageDefinition(
            id="longest_careers",
            title="Longest Careers",
            summary="Rikishi ranked by observed elapsed career length.",
            status=PageStatus.PROMOTED,
            artifact=artifact(
                "longest_careers",
                "table",
                producer="sumo_history.career_lifecycle.career_length",
            ),
        ),
        "fastest_risers": PageDefinition(
            id="fastest_risers",
            title="Fastest and Slowest Risers",
            summary=(
                "Rikishi ranked by the number of basho taken to progress "
                "between selected rank groups."
            ),
            status=PageStatus.PROMOTED,
            artifact=artifact(
                "fastest_risers",
                "table",
                producer="fastest.milestone_matrix",
            ),
        ),
        "typical_rating_values": PageDefinition(
            id="typical_rating_values",
            title="Typical Elo-89 Ratings",
            summary="Approximate rating landmarks for familiar ranks.",
            status=PageStatus.LEGACY,
            artifact=artifact(
                "typical_rating_values",
                "sectioned_table",
                producer="elo89.landmarks",
            ),
        ),
    }
)


SITE = SiteDefinition(
    id="sumo_lab",
    title="The Sumo '89 Lab",
    navigation=PUBLIC_NAVIGATION,
    research_navigation=RESEARCH_NAVIGATION,
    pages=PAGES,
)
