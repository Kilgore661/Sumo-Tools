from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.analysis.probability.pairwise_matrix.model import (
    build_snapshot,
    win_probability,
)
from src.analysis.probability.pairwise_matrix.render import write_pairwise_html
from src.analysis.site89 import refresh_divisional_comparison as refresh
from src.analysis.site89.divisional_comparison import SURFACE_ARTIFACT_ID, SURFACE_PATH, SURFACE_PRODUCER
from src.sumo_core.BasicEnums import Division
from src.sumo_core.BasicPrimitives import RikId, Riks, Shikona
from src.sumo_core.BashoState import BashoState
from src.sumo_core.Banzuke import Banzuke, RikChii, RikShikona
from src.sumo_core.Chii import Chii
from src.sumo_core.History import Date, History
from src.sumo_core.Summary import Summary


def test_probability_is_row_win_probability() -> None:
    assert win_probability(1600, 1600, q=400) == pytest.approx(0.5)
    assert win_probability(1700, 1500, q=400) == pytest.approx(0.7597469)
    assert win_probability(1500, 1700, q=400) == pytest.approx(0.2402531)


def test_snapshot_orders_by_rating_and_chii() -> None:
    snapshot = build_snapshot(
        basho="2026/11",
        latest_day=2,
        banzuke=_banzuke(),
        ratings={"1": 1500.0, "2": 1700.0, "3": 1400.0},
        division=Division.MAKUUCHI,
        q=400,
    )
    assert [row.shikona for row in snapshot.ordered("rating")] == ["Beta", "Alpha"]
    assert [row.shikona for row in snapshot.ordered("chii")] == ["Alpha", "Beta"]


def test_html_contains_cells_original_palette_and_hover_details(tmp_path: Path) -> None:
    snapshot = build_snapshot(
        basho="2026/11",
        latest_day=2,
        banzuke=_banzuke(),
        ratings={"1": 1500.0, "2": 1700.0, "3": 1400.0},
        division=Division.MAKUUCHI,
        q=400,
    )
    path = write_pairwise_html(
        snapshot=snapshot,
        order="chii",
        output_path=tmp_path / "makuuchi_by_chii.html",
    )
    document = path.read_text(encoding="utf-8")
    assert document.count('<rect class="cell ') == 4
    assert 'width="10" height="10"' in document
    assert "var(--loss)" in document
    assert "var(--even)" in document
    assert "var(--win)" in document
    assert 'data-row="Alpha"' in document
    assert 'data-column="Beta"' in document
    assert "pointerenter" in document
    assert "P(${d.row} wins)" in document


def test_refresh_registers_and_updates_only_surface(monkeypatch, tmp_path: Path) -> None:
    manifest_path, daily_path, other_entry = _refresh_fixture(tmp_path, monkeypatch)
    path = refresh.refresh_divisional_comparison(tmp_path)

    assert path == tmp_path / "site" / SURFACE_PATH
    manifest = json.loads(manifest_path.read_text())
    assert manifest["artifacts"] == [other_entry, {
        "id": SURFACE_ARTIFACT_ID, "producer": SURFACE_PRODUCER, "files": [SURFACE_PATH],
    }]
    assert manifest["rating_run"] == "sources/saved/manifest.json"
    assert (tmp_path / "site" / "other.json").read_text() == "unrelated"
    previous = path.read_bytes()
    manifest_bytes = manifest_path.read_bytes()

    daily_path.write_text(json.dumps({"1990/05": {"15": {"1": 1600, "2": 1700}}}))
    assert refresh.refresh_divisional_comparison(tmp_path) == path
    assert path.read_bytes() != previous
    assert manifest_path.read_bytes() == manifest_bytes


def test_refresh_rejects_mismatched_history_before_writing(monkeypatch, tmp_path: Path) -> None:
    manifest_path, _, _ = _refresh_fixture(tmp_path, monkeypatch)
    original = manifest_path.read_bytes()
    monkeypatch.setattr(refresh, "_load_history", lambda *args, **kwargs: History())

    with pytest.raises(ValueError, match="History does not cover"):
        refresh.refresh_divisional_comparison(tmp_path)

    assert manifest_path.read_bytes() == original
    assert not (tmp_path / "site" / SURFACE_PATH).exists()


def _refresh_fixture(root, monkeypatch):
    date = Date.from_ints(1990, 5)
    history = History({date: BashoState(banzuke=_banzuke(), summary=Summary({}))})
    monkeypatch.setattr(refresh, "_load_history", lambda *args, **kwargs: history)
    meta = {"start": str(date), "end": str(date), "source": "live store"}
    other_entry = {"id": "other", "producer": "other", "files": ["other.json"]}
    site = root / "site"
    site.mkdir()
    (site / "other.json").write_text("unrelated")
    ratings = root / "sources" / "saved"
    ratings.mkdir(parents=True)
    daily_path = ratings / "daily.json"
    daily_path.write_text(json.dumps({str(date): {"15": {"1": 1500, "2": 1700}}}))
    (ratings / "manifest.json").write_text(json.dumps({
        "model_id": "elo-89", "q": 400, "history": meta, "files": {"day_end_ratings": daily_path.name},
    }))
    manifest_path = root / "manifest.json"
    manifest_path.write_text(json.dumps({
        "schema_version": 1, "model_id": "elo-89", "rating_run": "sources/saved/manifest.json",
        "history": meta, "artifacts": [other_entry],
    }))
    return manifest_path, daily_path, other_entry


def _banzuke() -> Banzuke:
    chii = {RikId(1): Chii.from_str("M1e"), RikId(2): Chii.from_str("M2w"), RikId(3): Chii.from_str("J1e")}
    shikona = {RikId(1): Shikona("Alpha"), RikId(2): Shikona("Beta"), RikId(3): Shikona("Gamma")}
    return Banzuke(
        riks=Riks(chii),
        rikchii=RikChii(chii),
        rikshik=RikShikona(shikona),
    )
