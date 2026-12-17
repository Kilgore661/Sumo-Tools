"""Build the make_site89 static output tree from produced site data."""

from __future__ import annotations

import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode

from .account_prose import render_account_prose
from .bundle import copy_site_data_bundle, load_site_data_bundle
from .models import BuildOutput
from .p89_chart import P89_CHART_PATH, load_p89_rows, render_p89_chart_data
from .publication_model import build_publication_plan
from .render import render_site_shell
from .site_definition import SITE
from .site_manifest import build_public_site_shell, build_runtime_manifest


PACKAGE_ROOT = Path(__file__).resolve().parent
REPO_ROOT = PACKAGE_ROOT.parents[2]
DEFAULT_OUTPUT_ROOT = REPO_ROOT / "files" / "output" / "make_site89"
RUNTIME_CSS_SOURCE_ROOT = PACKAGE_ROOT / "runtime" / "css"
RUNTIME_MODULE_SOURCE_ROOT = PACKAGE_ROOT / "runtime" / "site-refactor"
PROSE_SOURCE_ROOT = PACKAGE_ROOT / "prose"
ELO89_VS_CHII_PAGE = "Elo-89 vs Chii.html"
SURPRISE_METHODOLOGY_SOURCE = Path(
    "src/analysis/surprises/docs/Proposal - Surprise Measurement Producer.md"
)
INPUT_ASSET_ROOT = REPO_ROOT / "files" / "input"
OUTPUT_ASSET_ROOT_NAME = "assets"
STATIC_ASSETS = {
    "trash.svg": INPUT_ASSET_ROOT / "trash.svg",
    "eye.svg": INPUT_ASSET_ROOT / "eye.svg",
    "eye-closed.svg": INPUT_ASSET_ROOT / "eye-closed.svg",
    "start.svg": INPUT_ASSET_ROOT / "start.svg",
    "back.svg": INPUT_ASSET_ROOT / "back.svg",
    "next.svg": INPUT_ASSET_ROOT / "next.svg",
    "end.svg": INPUT_ASSET_ROOT / "end.svg",
}
MODULE_IMPORT_RE = re.compile(
    r'(?P<prefix>(?:from\s+|import\s+)["\'])(?P<path>\.{1,2}/[^"\']+\.js)(?P<suffix>["\'])'
)


def build_site(
    *,
    data_bundle: Path,
    output_root: Path = DEFAULT_OUTPUT_ROOT,
    cache_mode: str = "dev",
    cache_bust_token: str | None = None,
) -> BuildOutput:
    """Build make_site89 using only an already-produced site-data bundle."""

    if cache_mode not in {"dev", "prod"}:
        raise ValueError(f"Unsupported cache mode: {cache_mode!r}")
    bundle = load_site_data_bundle(data_bundle)
    account_prose = render_account_prose(REPO_ROOT)
    surprise_methodology = render_surprise_methodology()
    p89_rows = load_p89_rows(REPO_ROOT)
    p89_chart_data = render_p89_chart_data(REPO_ROOT, p89_rows)
    elo89_vs_chii = render_elo89_vs_chii(p89_rows)
    resolved_cache_bust_token = (
        cache_bust_token
        if cache_bust_token is not None
        else datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    )

    output_root.mkdir(parents=True, exist_ok=True)
    for child in output_root.iterdir():
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()
    (output_root / "runtime").mkdir(parents=True, exist_ok=True)

    copy_site_data_bundle(bundle, output_root)
    p89_chart_path = output_root / P89_CHART_PATH
    p89_chart_path.parent.mkdir(parents=True, exist_ok=True)
    p89_chart_path.write_text(p89_chart_data, encoding="utf-8")
    plan = build_publication_plan(SITE)
    (output_root / "index.html").write_text(
        render_site_shell(
            build_public_site_shell(plan),
            cache_mode=cache_mode,
            cache_bust_token=resolved_cache_bust_token,
        ),
        encoding="utf-8",
    )
    runtime_manifest = build_runtime_manifest(plan)
    _materialise_standings_paths(runtime_manifest, bundle.site_root)
    (output_root / "runtime" / "site-manifest.json").write_text(
        json.dumps(runtime_manifest, indent=2),
        encoding="utf-8",
    )
    (output_root / "runtime" / "site-data-bundle.json").write_text(
        json.dumps(bundle.manifest, indent=2) + "\n",
        encoding="utf-8",
    )
    shutil.copyfile(
        PACKAGE_ROOT / "runtime" / "site.css",
        output_root / "runtime" / "site.css",
    )
    copy_static_assets(output_root=output_root)
    copy_prose(output_root=output_root)
    (output_root / "prose" / ELO89_VS_CHII_PAGE).write_text(elo89_vs_chii, encoding="utf-8")
    (output_root / "prose" / "surprise-methodology.html").write_text(
        surprise_methodology, encoding="utf-8"
    )
    for relative_path, html in account_prose.items():
        path = output_root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(html, encoding="utf-8")
    copy_runtime_css(output_root=output_root)
    copy_runtime_modules(
        output_root=output_root,
        cache_mode=cache_mode,
        cache_bust_token=resolved_cache_bust_token,
    )
    return BuildOutput(
        root=output_root,
        entrypoint=output_root / "index.html",
        file_count=count_output_files(output_root),
    )


def copy_static_assets(*, output_root: Path) -> None:
    asset_output_root = output_root / OUTPUT_ASSET_ROOT_NAME
    asset_output_root.mkdir(parents=True, exist_ok=True)
    for output_name, source in STATIC_ASSETS.items():
        if not source.is_file():
            raise FileNotFoundError(f"Static asset not found: {source}")
        shutil.copyfile(source, asset_output_root / output_name)


def render_surprise_methodology() -> str:
    from markdown_it import MarkdownIt

    source = (REPO_ROOT / SURPRISE_METHODOLOGY_SOURCE).read_text(encoding="utf-8")
    body = MarkdownIt("commonmark", {"html": False}).enable("table").render(source)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Surprise methodology</title>
  <style>
    body {{ max-width: 48rem; margin: 2rem auto; padding: 0 1rem;
           font: 1rem/1.55 system-ui, sans-serif; }}
    table {{ border-collapse: collapse; }}
    th, td {{ padding: 0.3rem 0.6rem; border-bottom: 1px solid #888; }}
  </style>
</head>
<body>
<main>
{body}
</main>
</body>
</html>
"""


def copy_prose(*, output_root: Path) -> None:
    if PROSE_SOURCE_ROOT.is_dir():
        shutil.copytree(PROSE_SOURCE_ROOT, output_root / "prose")


def render_elo89_vs_chii(p89_rows: list[dict]) -> str:
    source = (PROSE_SOURCE_ROOT / ELO89_VS_CHII_PAGE).read_text(encoding="utf-8")
    marker = "<!-- P89 RATING ROWS -->"
    if source.count(marker) != 1:
        raise ValueError(f"Expected one {marker} in {ELO89_VS_CHII_PAGE}")

    rating_by_rank = {row["rank"]: row["rating"] for row in p89_rows}
    ranks = ("Y1", "O1", "S1", "K1", "M1", "J1", "Ms1", "Sd1", "Jd1", "Jk1")
    rows = []
    previous = None
    for rank in ranks:
        if rank not in rating_by_rank:
            raise ValueError(f"Elo-89 P89 prior has no public landmark for {rank}")
        rating = rating_by_rank[rank]
        if previous is not None and not previous[1] > rating:
            raise ValueError(
                "Elo-89 P89 introductory ratings must be strictly descending: "
                f"{previous[0]} ({previous[1]}) must be greater than {rank} ({rating})"
            )
        previous = (rank, rating)
        label = rank.removesuffix("1") if rank in {"Y1", "O1", "S1", "K1"} else rank
        rows.append(f'    <tr><th scope="row">{label}</th><td>{round(rating)}</td></tr>')
    return source.replace(marker, "\n".join(rows))


def copy_runtime_css(*, output_root: Path) -> None:
    shutil.copytree(RUNTIME_CSS_SOURCE_ROOT, output_root / "runtime" / "css")


def copy_runtime_modules(
    *, output_root: Path, cache_mode: str, cache_bust_token: str
) -> None:
    runtime_output_root = output_root / "runtime"
    for source_path in RUNTIME_MODULE_SOURCE_ROOT.rglob("*"):
        if not source_path.is_file() or source_path.name == "README.md":
            continue
        destination = runtime_output_root / source_path.relative_to(
            RUNTIME_MODULE_SOURCE_ROOT
        )
        destination.parent.mkdir(parents=True, exist_ok=True)
        if source_path.suffix == ".js" and cache_mode == "dev" and cache_bust_token:
            content = source_path.read_text(encoding="utf-8")
            destination.write_text(
                cache_bust_module_imports(content, cache_bust_token),
                encoding="utf-8",
            )
        else:
            shutil.copyfile(source_path, destination)


def cache_bust_module_imports(content: str, cache_bust_token: str) -> str:
    query = urlencode({"cb": cache_bust_token})
    return MODULE_IMPORT_RE.sub(
        lambda match: (
            f'{match.group("prefix")}{match.group("path")}?{query}'
            f'{match.group("suffix")}'
        ),
        content,
    )


def count_output_files(output_root: Path) -> int:
    return sum(1 for path in output_root.rglob("*") if path.is_file())


def _materialise_standings_paths(manifest: dict, site_root: Path) -> None:
    config_path = site_root / "current-sumo/standings-by-wins/data/site_config.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    anchor = config.get("anchor_token")
    if not isinstance(anchor, str) or not anchor:
        raise ValueError("Standings site config has no anchor_token")
    artifact = manifest["artifacts"]["standings_by_wins"]
    for source in artifact["data_sources"]:
        source["path"] = source["path"].replace("__ANCHOR_TOKEN__", anchor)
        source["metadata_path"] = source["metadata_path"].replace(
            "__ANCHOR_TOKEN__", anchor
        )
