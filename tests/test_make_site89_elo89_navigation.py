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


def test_elo89_overview_and_technical_account_are_linked_prose_pages() -> None:
    plan = build_publication_plan(SITE)
    shell = build_public_site_shell(plan)
    overview = next(
        item for item in shell.navigation_bar.navigation_tree
        if item.id == "elo89_ratings"
    )
    technical = next(child for child in overview.children if child.label == "Technical Account")

    assert overview.href == "index.html?page=elo89_explanation"
    assert technical.href == "index.html?page=elo89_technical_account"
    assert overview.included and technical.included
    assert all(child.page_id != overview.page_id for child in overview.children)

    manifest = build_runtime_manifest(plan)
    for item in (overview, technical):
        artifact = manifest["artifacts"][item.page_id]
        assert artifact["renderer"] == "prose"
        assert f'data-page-id="{item.page_id}"' in render_site_shell(shell)

    overview_html = (PROSE_SOURCE_ROOT / "Elo-89 Ratings.html").read_text(encoding="utf-8")
    assert f'<a href="{technical.href}">See Technical Summary</a>' in overview_html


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
    technical = next(item for item in overview.children if item.id == "elo89_technical_account")
    manifest = build_runtime_manifest(plan)
    panels = {panel["page_id"]: panel for panel in manifest["ui"]["content_panels"]}
    artifacts = manifest["artifacts"]
    section_ids = [item.page_id for item in technical.children]

    assert section_ids == [page.page_id for page in ACCOUNT_SECTIONS]
    assert all(item.included for item in technical.children)

    contents = generated_prose[ACCOUNT_CONTENTS.output_path]
    contents_links = PageLinks()
    contents_links.feed(contents.split('<h3 id="chapters">', 1)[1])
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
            assert (ACCOUNT_CONTENTS.page_id, "") in links.targets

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
