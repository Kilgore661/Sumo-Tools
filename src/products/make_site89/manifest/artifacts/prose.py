"""Prose published artifacts."""

from __future__ import annotations

from ...artifact_model import ProseArtifact
from ...technical_account import ACCOUNT_PAGES


WHAT_THIS_SITE_IS_ARTIFACT = ProseArtifact(
    id="what_this_site_is",
    heading="What this site is",
    kind="prose",
    renderer="prose",
    path="prose/What this site is.html",
)

CONTACT_ARTIFACT = ProseArtifact(
    id="contact",
    heading="Contact",
    kind="prose",
    renderer="prose",
    path="prose/Contact.html",
)

RESEARCH_ARTIFACT = ProseArtifact(
    id="research",
    heading="Research",
    kind="prose",
    renderer="prose",
    path="prose/Research.html",
)

WHY_RATINGS_ARTIFACT = ProseArtifact(
    id="why_ratings",
    heading="Why ratings?",
    kind="prose",
    renderer="prose",
    path="prose/Why ratings.html",
)

ELO_EXPLANATION_ARTIFACT = ProseArtifact(
    id="elo_explanation",
    heading="Elo Ratings",
    kind="prose",
    renderer="prose",
    path="prose/Elo Ratings.html",
)

ELO89_ACCOUNT_SECTION_ARTIFACTS = tuple(
    ProseArtifact(
        id=section.page_id,
        heading=section.heading,
        kind="prose",
        renderer="prose",
        path=section.output_path,
    )
    for section in ACCOUNT_PAGES
)

ELO89_ASSUMPTIONS_ARTIFACT = ProseArtifact(
    id="elo89_assumptions",
    heading="Assumptions",
    kind="prose",
    renderer="prose",
    path="prose/Elo-89 Assumptions.html",
)

ELO89_VS_CHII_ARTIFACT = ProseArtifact(
    id="elo89_vs_chii",
    heading="Elo-89 vs Chii",
    kind="prose",
    renderer="prose",
    path="prose/Elo-89 vs Chii.html",
)

PROMOTION_YOKOZUNA_ARTIFACT = ProseArtifact(
    id="promotion_yokozuna",
    heading="Yokozuna promotion",
    kind="prose",
    renderer="prose",
    path="prose/YokYDJ.html",
)

PROMOTION_OZEKI_ARTIFACT = ProseArtifact(
    id="promotion_ozeki",
    heading="Ozeki promotion",
    kind="prose",
    renderer="prose",
    path="prose/Ozeki32.html",
)
