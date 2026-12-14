import ast
import csv
import json
from pathlib import Path

import pytest

from src.products.make_site89.bundle import REQUIRED_ARTIFACT_IDS, REQUIRED_FILES, STANDINGS_WINDOWS, SURFACE_PATH
from src.products.make_site89.build import build_site
from src.products.make_site89.p89_chart import ACCEPTED_PRIOR_PATH
from src.products.make_site89.url_rules import RULES_PATH, valid_query


ROOT = Path(__file__).resolve().parents[1]
PACKAGE_ROOT = ROOT / "src" / "products" / "make_site89"


def write_bundle(root: Path) -> Path:
    artifacts = []
    for artifact_id in sorted(REQUIRED_ARTIFACT_IDS):
        relatives = list(REQUIRED_FILES[artifact_id])
        if artifact_id == "torikumi":
            relatives.append("current-sumo/torikumi/data/by-basho/2026-01.csv")
        if artifact_id == "basho_results_browser":
            relatives.append("sumo-history/basho-results/data/by-basho/1989-01.csv")
        if artifact_id == "rating_changes":
            relatives.append("current-sumo/rating-changes/data/1989-03 1-change.csv")
        if artifact_id == "standings_by_wins":
            relatives.extend(
                f"current-sumo/standings-by-wins/data/multiple basho standings view (1989_01, BACKWARDS, {window}){suffix}"
                for window in STANDINGS_WINDOWS for suffix in (".csv", ".json")
            )
        for relative in relatives:
            path = root / "site" / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            if relative.endswith("basho_results_index.json"):
                content = json.dumps({"entries": [{"payload_path": "data/by-basho/1989-01.csv"}]})
            elif relative.endswith("_thresholds.csv"):
                content = "division,chii\nMakuuchi,Y1e\nJuryo,J1e\n"
            elif relative.endswith("trajectory_master.json"):
                content = json.dumps({"points_by_rikishi": {k: [] for k in ("1123", "1354", "2", "3")}})
            elif relative.endswith("rating_changes_index.json"):
                content = json.dumps({"entries": [{"payload_path": "data/1989-03 1-change.csv"}]})
            elif relative.endswith("torikumi_index.json"):
                content = json.dumps({"default_basho": "2026/01", "entries": [
                    {"basho": "2026/01", "days": [{"day": "1"}],
                     "payload_path": "data/by-basho/2026-01.csv"}
                ]})
            elif relative.endswith("standings-by-wins/data/site_config.json"):
                content = json.dumps({"anchor_token": "1989_01", "supported_num_basho": list(STANDINGS_WINDOWS)})
            elif relative.endswith("fastest-risers/data/rankings.json"):
                content = json.dumps(
                    {
                        "schema_version": 2,
                        "history": {"start": "1989/01", "end": "2026/07"},
                        "routes": {"Jk:M": {}},
                    }
                )
            else:
                content = "{}" if relative.endswith(".json") else "fixture\n"
            path.write_text(content, encoding="utf-8")
        artifacts.append(
            {
                "id": artifact_id,
                "producer": f"fixture.{artifact_id}",
                "files": [Path(relative).as_posix() for relative in relatives],
            }
        )
    (root / "manifest.json").write_text(
        json.dumps(
            {
                "schema_version": 1,
                "model_id": "elo-89",
                "history": {"start": "1989/01", "end": "2026/07"},
                "artifacts": artifacts,
            }
        ),
        encoding="utf-8",
    )
    return root


def test_build_rejects_unknown_rikishi_in_published_link(tmp_path):
    bundle = write_bundle(tmp_path / "bundle")
    trajectory = bundle / "site/rikishi/career-comparisons/data/trajectory_master.json"
    trajectory.write_text('{"points_by_rikishi": {}}', encoding="utf-8")
    with pytest.raises(ValueError, match=r"index.html:\d+: invalid site URL .*rikishi"):
        build_site(data_bundle=bundle, output_root=tmp_path / "output")


def test_build_uses_only_produced_bundle(tmp_path: Path) -> None:
    output = build_site(
        data_bundle=write_bundle(tmp_path / "bundle"),
        output_root=tmp_path / "output",
        cache_mode="prod",
    )

    assert output.entrypoint.is_file()
    rules = json.loads((output.root / RULES_PATH).read_text(encoding="utf-8"))
    for query in ("page=career_comparisons&skill=rating&rikishi=2%2C3",
                  "page=torikumi&year=2026&month=1&day=1", "page=torikumi&basho=202601"):
        assert valid_query(query, rules), query
    for query in ("page=contact&x=date", "page=career_comparisons&skill=oops",
                  "page=career_comparisons&log=maybe", "page=career_comparisons&rikishi=999",
                  "page=torikumi&year=2026", "page=torikumi&month=02&year=2026",
                  "page=torikumi&day=2", "page=fastest_risers&start=Ms&finish=Jd",
                  "page=finish_by_chii&division=juryo&chii=Y1e"):
        assert not valid_query(query, rules), query
    assert (output.root / "runtime" / "site-manifest.json").is_file()
    assert (output.root / "runtime" / "site-data-bundle.json").is_file()
    manifest = json.loads((output.root / "runtime" / "site-manifest.json").read_text(encoding="utf-8"))
    surface = manifest["artifacts"]["divisional_comparison_surface"]
    assert surface["data_sources"][0]["path"] == SURFACE_PATH
    assert (output.root / SURFACE_PATH).is_file()
    research_nav = manifest["ui"]["navigation_bar"]["research_navigation_tree"]
    assert any(item["href"] == "index.html?page=divisional_comparison_surface" for item in research_nav)
    assert (output.root / "sumo-history" / "basho-results" / "data" / "basho_results_index.json").is_file()
    assert (output.root / "prose" / "YokYDJ.html").is_file()
    assert (output.root / "prose" / "Ozeki32.html").is_file()
    contact = manifest["artifacts"]["contact"]
    form = (output.root / contact["path"]).read_text(encoding="utf-8")
    assert 'name="message"' in form
    assert 'type="submit" disabled' in form
    assert 'data-page-id="contact"' in output.entrypoint.read_text(encoding="utf-8")
    prose = (output.root / "prose" / "Elo-89 vs Chii.html").read_text(encoding="utf-8")
    with (ROOT / ACCEPTED_PRIOR_PATH).open(encoding="utf-8", newline="") as source:
        ratings = {row["rank_pair"]: float(row["rating"]) for row in csv.DictReader(source)}
    table_rows = [
        f'<tr><th scope="row">{label}</th><td>{round(ratings[key])}</td></tr>'
        for label, key in (
            ("Y", "Y1"), ("O", "O1"), ("S", "S1"), ("K", "K1"), ("M1", "M1"),
            ("J1", "J1"), ("Ms1", "Ms1"), ("Sd1", "Sd1"), ("Jd1", "Jd1"), ("Jk1", "Jk1"),
        )
    ]
    assert "\n    ".join(table_rows) in prose
    assert '<th scope="col">Elo-89</th>' in prose
    assert "plotly-chart" not in prose
    assert "<!-- P89 RATING ROWS -->" not in prose
    assert 'href="index.html?page=elo89_p89_prior#the-makuuchi--juryo-boundary"' in prose


def test_package_does_not_import_analysis_history_or_make_site2() -> None:
    forbidden = ("src.analysis", "src.sumo_core", "src.infra", "src.products.make_site2")
    violations = []
    for path in PACKAGE_ROOT.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            else:
                continue
            for name in names:
                if name.startswith(forbidden):
                    violations.append(f"{path.relative_to(ROOT)} imports {name}")
    assert violations == []


def test_site_uses_elo89_title(tmp_path: Path) -> None:
    output = build_site(
        data_bundle=write_bundle(tmp_path / "bundle"),
        output_root=tmp_path / "output",
        cache_mode="prod",
    )

    assert "The Sumo &#x27;89 Lab" in output.entrypoint.read_text(encoding="utf-8")


def test_first_chii_appearance_is_excluded_from_publication(tmp_path: Path) -> None:
    output = build_site(
        data_bundle=write_bundle(tmp_path / "bundle"),
        output_root=tmp_path / "output",
        cache_mode="prod",
    )
    manifest = json.loads(
        (output.root / "runtime" / "site-manifest.json").read_text(encoding="utf-8")
    )
    index = output.entrypoint.read_text(encoding="utf-8")

    assert "first_chii_appearance" not in manifest["artifacts"]
    assert "first_chii_appearance" not in {
        panel["page_id"] for panel in manifest["ui"]["content_panels"]
    }
    assert 'data-page-id="first_chii_appearance"' not in index
    assert "First chii appearance" not in index


def test_goats_link_excludes_pre_1989_rikishi(tmp_path: Path) -> None:
    output = build_site(
        data_bundle=write_bundle(tmp_path / "bundle"),
        output_root=tmp_path / "output",
        cache_mode="prod",
    )
    index = output.entrypoint.read_text(encoding="utf-8")
    prose = (output.root / "prose" / "What this site is.html").read_text(
        encoding="utf-8"
    )

    assert "rikishi=1123%2C1354%2C2%2C3" in index
    assert "rikishi=1123%2C1354%2C2%2C3" in prose
    assert "3987" not in index + prose
    assert "4080" not in index + prose
