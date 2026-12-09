"""Render the maintained Expert Account into site prose artifacts."""

from __future__ import annotations

import posixpath
from html import escape
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit, urlunsplit

from .p89_chart import P89_CHART_ID, P89_PROTOTYPE
from .technical_account import ACCOUNT_CONTENTS, ACCOUNT_PAGES, ACCOUNT_SOURCE


REPOSITORY_FILES = "https://github.com/Kilgore661/Sumo-Tools/blob/dev/"
ACCOUNT_PAGE_IDS = {
    str(ACCOUNT_SOURCE / page.source): page.page_id for page in ACCOUNT_PAGES
}
ACCOUNT_PUBLICATION_LINKS = {**ACCOUNT_PAGE_IDS, str(P89_PROTOTYPE): P89_CHART_ID}


def render_account_prose(repo_root: Path) -> dict[str, str]:
    """Render every account page before the build replaces its output."""

    try:
        from markdown_it import MarkdownIt
        from mdit_py_plugins.anchors import anchors_plugin
        from mdit_py_plugins.texmath import texmath_plugin
    except ModuleNotFoundError as error:
        raise RuntimeError(
            "Install the make_site89 build dependencies with "
            "python -m pip install -r src/products/make_site89/requirements.txt"
        ) from error

    parser = MarkdownIt("commonmark", {"html": False}).enable("table")
    parser.use(texmath_plugin, delimiters="brackets")
    parser.use(anchors_plugin, min_level=1, max_level=6)
    parser.add_render_rule("math_inline", _render_inline_math)
    parser.add_render_rule("math_block", _render_display_math)
    parser.add_render_rule("math_block_eqno", _render_display_math)

    prose = {}
    for index, page in enumerate(ACCOUNT_PAGES):
        source_path = str(ACCOUNT_SOURCE / page.source)
        source = (repo_root / source_path).read_text(encoding="utf-8")
        env: dict = {}
        tokens = parser.parse(source, env)
        if [token.type for token in tokens[:3]] != ["heading_open", "inline", "heading_close"] or tokens[0].tag != "h1":
            raise ValueError(f"Expert Account page must start with a title: {source_path}")
        # The UI Model already provides the page title as h2.
        tokens = tokens[3:]
        for token in tokens:
            if token.type in {"heading_open", "heading_close"}:
                token.tag = f"h{min(int(token.tag[1:]) + 1, 6)}"
            if token.children:
                _rewrite_links(token.children, source_path)

        html = parser.renderer.render(tokens, parser.options, env)
        if page != ACCOUNT_CONTENTS:
            html += _section_navigation(index)
        prose[page.output_path] = html
    return prose


def _render_inline_math(_renderer, tokens, index, _options, _env):
    return rf"\({escape(tokens[index].content, quote=False)}\)"


def _render_display_math(_renderer, tokens, index, _options, _env):
    token = tokens[index]
    equation = escape(token.content, quote=False)
    # For an unlabelled math_block, texmath sets info to the equation itself.
    if token.type == "math_block_eqno" and token.info:
        equation += rf"\tag{{{escape(token.info, quote=False)}}}"
    return rf"<div>\[{equation}\]</div>" + "\n"


def _rewrite_links(tokens, source_path: str) -> None:
    link_open = None
    for token in tokens:
        if token.type == "link_open":
            link_open = token
        elif token.type == "link_close" and link_open is not None:
            target = _link_target(link_open.attrGet("href"), source_path)
            if target is None:
                link_open.tag = token.tag = "span"
                link_open.attrs = {"title": "Generated locally and not included in this publication"}
            else:
                link_open.attrSet("href", target)
            link_open = None


def _link_target(href: str, source_path: str) -> str | None:
    url = urlsplit(href)
    if url.scheme or url.netloc or not url.path or url.path.startswith("/"):
        return href
    path = posixpath.normpath(posixpath.join(posixpath.dirname(source_path), unquote(url.path)))
    if path.startswith("files/output/"):
        return None
    if path.startswith("../"):
        raise ValueError(f"Expert Account reference leaves the repository: {href}")
    page_id = ACCOUNT_PUBLICATION_LINKS.get(path)
    if page_id is not None:
        return urlunsplit(("", "", "index.html", f"page={page_id}", url.fragment))
    return urlunsplit(("", "", REPOSITORY_FILES + quote(path), url.query, url.fragment))


def _section_navigation(index: int) -> str:
    links = []
    if index > 1:
        previous = ACCOUNT_PAGES[index - 1]
        links.append(f'<a href="index.html?page={previous.page_id}">Previous: {escape(previous.heading)}</a>')
    links.append(f'<a href="index.html?page={ACCOUNT_CONTENTS.page_id}#chapters">Back to the contents</a>')
    if index + 1 < len(ACCOUNT_PAGES):
        following = ACCOUNT_PAGES[index + 1]
        links.append(f'<a href="index.html?page={following.page_id}">Next: {escape(following.heading)}</a>')
    return '<nav aria-label="The Elo-89 Model reading order"><p>' + " · ".join(links) + "</p></nav>\n"
