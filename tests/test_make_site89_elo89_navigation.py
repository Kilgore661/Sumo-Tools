import re
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlsplit

import pytest

from src.products.make_site89.account_prose import render_account_prose
from src.products.make_site89.build import PROSE_SOURCE_ROOT, REPO_ROOT
from src.products.make_site89.publication_model import build_publication_plan
from src.products.make_site89.render import render_site_shell
from src.products.make_site89.site_definition import SITE
from src.products.make_site89.site_manifest import (
    build_public_site_shell,
    build_runtime_manifest,
)
from src.products.make_site89.technical_account import ACCOUNT_CONTENTS, ACCOUNT_PAGES, ACCOUNT_SECTIONS, ACCOUNT_SOURCE


@pytest.fixture(scope="module")
def generated_prose() -> dict[str, str]:
    return render_account_prose(REPO_ROOT)


def test_elo89_model_merges_overview_and_contents(generated_prose) -> None:
    plan = build_publication_plan(SITE)
    shell = build_public_site_shell(plan)
    overview = next(
        item for item in shell.navigation_bar.navigation_tree
        if item.id == "elo89_ratings"
    )
    assert overview.label == "The Elo-89 Model"
    assert overview.href == "index.html?page=elo89_explanation"
    assert overview.included
    assert [child.page_id for child in overview.children if child.included][:len(ACCOUNT_SECTIONS)] == [
        section.page_id for section in ACCOUNT_SECTIONS
    ]

    manifest = build_runtime_manifest(plan)
    artifact = manifest["artifacts"][overview.page_id]
    assert artifact["renderer"] == "prose"
    assert artifact["heading"] == "The Elo-89 Model"
    assert "elo89_technical_account" not in manifest["artifacts"]
    assert f'data-page-id="{overview.page_id}"' in render_site_shell(shell)

    overview_html = generated_prose[artifact["path"]]
    assert overview_html.index("initialisation lag") < overview_html.index('id="chapters"')
    headings = ("first-ratings", "rating-drift", "changes-in-performance", "chapters", "appendix",
                "about-this-account", "status", "intended-outcome", "narrative-spine")
    positions = [overview_html.index(f'id="{heading}"') for heading in headings]
    assert positions == sorted(positions)
    choices = generated_prose["prose/technical-account/model-choices.html"]
    for section, note in (("why-use-p89", "historical-note-on-first-ratings"),
                          ("why-preserve-the-whole-population-mean", "historical-note-on-deflation")):
        assert f'href="index.html?page=elo89_model_choices#{section}"' in overview_html
        assert f'id="{note}"' not in overview_html
        assert choices.index(f'id="{section}"') < choices.index(f'id="{note}"')
    assert "Technical Summary" not in overview_html
    for name in ("What this site is.html", "Elo Ratings.html"):
        assert f'href="{overview.href}"' in (PROSE_SOURCE_ROOT / name).read_text(encoding="utf-8")


class PageLinks(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.targets = []
        self.ids = set()

    def handle_starttag(self, tag, attrs) -> None:
        attributes = dict(attrs)
        if attributes.get("id"):
            self.ids.add(attributes["id"])
        href = attributes.get("href")
        if tag == "a" and href:
            url = urlsplit(href)
            if url.path == "index.html" and not url.netloc:
                self.targets.extend(
                    (page, url.fragment) for page in parse_qs(url.query).get("page", ())
                )


def test_generated_account_has_resolvable_contents_and_cross_links(generated_prose) -> None:
    plan = build_publication_plan(SITE)
    shell = build_public_site_shell(plan)
    overview = next(item for item in shell.navigation_bar.navigation_tree if item.id == "elo89_ratings")
    manifest = build_runtime_manifest(plan)
    panels = {panel["page_id"]: panel for panel in manifest["ui"]["content_panels"]}
    artifacts = manifest["artifacts"]
    chapter_ids = {page.page_id for page in ACCOUNT_SECTIONS}
    chapters = [item for item in overview.children if item.page_id in chapter_ids]
    section_ids = [item.page_id for item in chapters]

    assert section_ids == [page.page_id for page in ACCOUNT_SECTIONS]
    assert all(item.included for item in chapters)

    contents = generated_prose[ACCOUNT_CONTENTS.output_path]
    contents_links = PageLinks()
    chapters_and_appendix = contents.split('<h3 id="chapters">', 1)[1].split('<h3 id="about-this-account">', 1)[0]
    contents_links.feed(chapters_and_appendix)
    assert [page for page, _ in contents_links.targets] == section_ids

    links_by_page = {}
    for page_id in (ACCOUNT_CONTENTS.page_id, *section_ids):
        artifact = artifacts[page_id]
        assert artifact["renderer"] == "prose"
        assert panels[page_id]["heading"]["title"] == artifact["heading"]
        links = PageLinks()
        links.feed(generated_prose[artifact["path"]])
        links_by_page[page_id] = links
        if page_id in section_ids:
            assert (ACCOUNT_CONTENTS.page_id, "chapters") in links.targets

    for links in links_by_page.values():
        for page, fragment in links.targets:
            assert page in panels
            if fragment:
                assert fragment in links_by_page[page].ids


def test_generated_account_preserves_math_tables_and_repository_references(generated_prose) -> None:
    ordinary = generated_prose["prose/technical-account/ordinary-elo.html"]
    exact = generated_prose["prose/technical-account/exact-model.html"]
    guide = generated_prose["prose/technical-account/research-guide.html"]
    assert r"\[" in ordinary and r"\frac" in ordinary and r"\]" in ordinary
    assert r"\(K\)" in exact
    assert "<table>" in exact
    assert 'href="index.html?page=elo89_research_guide#production-and-publication-artifacts"' in exact
    assert 'href="https://github.com/Kilgore661/Sumo-Tools/blob/dev/src/analysis/elo89/replay.py"' in guide
    assert 'title="Generated locally and not included in this publication"' in guide
    assert 'href="../../../files/output/' not in guide


def test_generated_account_preserves_equation_tags_without_duplication(generated_prose) -> None:
    for page in ACCOUNT_PAGES:
        markdown = (REPO_ROOT / ACCOUNT_SOURCE / page.source).read_text(encoding="utf-8")
        html = generated_prose[page.output_path]
        source_equations = re.findall(r"(?s)\\\[(.*?)\\\]", markdown)
        rendered_equations = re.findall(r"(?s)<div>\\\[(.*?)\\\]</div>", html)
        assert len(rendered_equations) == len(source_equations), page.source
        assert [eq.count(r"\tag{") for eq in rendered_equations] == [
            eq.count(r"\tag{") for eq in source_equations
        ], page.source
