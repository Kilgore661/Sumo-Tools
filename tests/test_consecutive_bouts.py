"""Tests for the canonical window-adjudicated streak artifact."""

from __future__ import annotations

from src.analysis.absences.jsa_check.model import FinalRecord
from src.analysis.sumo_history.records.consecutive_bouts import (
    Streak,
    compute_consecutive_bout_records,
    longest_streak_rows,
)
from src.products.make_site89.manifest.builder import build_runtime_manifest
from src.products.make_site89.publication_model import build_publication_plan
from src.products.make_site89.site_definition import SITE
from src.sumo_core.Banzuke import Banzuke, RikChii, RikShikona
from src.sumo_core.BashoState import BashoState
from src.sumo_core.BasicEnums import Outcome, Symbol
from src.sumo_core.BasicPrimitives import Day, Pair, RikId, Riks, Shikona, Torikumi
from src.sumo_core.Chii import Chii
from src.sumo_core.History import Date, History
from src.sumo_core.Summary import BoutResult, DailyResults, Decision, ResultLookup, Summary


A = RikId(1)
B = RikId(2)
DATE = Date.from_ints(1989, 1)


def test_assigned_empty_window_splits_a_subsekitori_streak() -> None:
    history = _history((1, 3, 7, 9, 11, 13))
    records = {DATE: {A: _record("3-3-1", 3, 3, 1), B: _record("3-3-1", 3, 3, 1)}}

    guaranteed, possible, breaks, ambiguity = compute_consecutive_bout_records(history, records)
    a_guaranteed = [streak for streak in guaranteed if streak.rikishi_id == A]
    a_possible = [streak for streak in possible if streak.rikishi_id == A]

    assert [(streak.bouts, streak.start, streak.end) for streak in a_guaranteed] == [
        (2, "1989/01/01", "1989/01/03"),
        (4, "1989/01/07", "1989/01/13"),
    ]
    assert [(streak.bouts, streak.start, streak.end) for streak in a_possible] == [
        (2, "1989/01/01", "1989/01/03"),
        (4, "1989/01/07", "1989/01/13"),
    ]
    assert A in breaks
    assert A not in ambiguity


def test_ambiguous_empty_windows_produce_guaranteed_and_possible_bounds() -> None:
    history = _history((1, 5, 9))
    records = {DATE: {A: _record("2-1-1", 2, 1, 1), B: _record("1-2-1", 1, 2, 1)}}

    guaranteed, possible, breaks, ambiguity = compute_consecutive_bout_records(history, records)
    a_guaranteed = [streak.bouts for streak in guaranteed if streak.rikishi_id == A]
    a_possible = [streak.bouts for streak in possible if streak.rikishi_id == A]

    assert a_guaranteed == [1, 1, 1]
    assert a_possible == [3]
    assert A not in breaks
    assert ambiguity[A] == [
        "1989/01: 1 recorded absence(s), candidate window(s) 3-4, 7-8, 11-12, 13-15"
    ]


def test_unrelated_career_ambiguity_does_not_mark_an_exact_longest_streak() -> None:
    longest = Streak(A, "2000/01/01", "2010/01/01", 100, False)
    later = Streak(A, "2011/01/01", "2011/01/15", 7, False)

    rows = longest_streak_rows(
        guaranteed=(longest, later),
        possible=(longest, later),
        definite_breaks={A},
        ambiguity={A: ["2011/03: ambiguous absence window"]},
        shikona_store=_ShikonaStore(),
        limit=50,
    )

    assert rows[0].bouts == 100
    assert rows[0].possible_bouts == 100
    assert rows[0].precision == "exact"
    assert rows[0].uncertainty_help == ""


def test_open_end_uses_a_sort_key_later_than_every_dated_end() -> None:
    open_streak = Streak(A, "2020/01/01", "2026/11/15", 50, True)

    row = longest_streak_rows(
        guaranteed=(open_streak,),
        possible=(open_streak,),
        definite_breaks=set(),
        ambiguity={},
        shikona_store=_ShikonaStore(),
        limit=50,
    )[0]

    assert row.end == "-"
    assert row.end_sort == "9999/99/99"


def test_refined_artifact_owns_the_canonical_public_contract() -> None:
    manifest = build_runtime_manifest(build_publication_plan(SITE))

    assert "most_consecutive_bouts_refined" not in manifest["artifacts"]
    artifact = manifest["artifacts"]["most_consecutive_bouts"]
    assert artifact["rows_source"]["path"].endswith(
        "/longest_streak_candidates.csv"
    )
    columns = {column["id"]: column for column in artifact["columns"]}
    assert columns["clean"]["heading"] == "Whole"
    assert columns["end"]["sort_key"] == "end_sort"

    panel = next(
        panel
        for panel in manifest["ui"]["content_panels"]
        if panel["page_id"] == "most_consecutive_bouts"
    )
    assert panel["contents"]["filter_section"]["filters"][0]["label"] == "Whole career"


def _history(days: tuple[int, ...]) -> History:
    bouts = {
        day: _bout(A, Outcome.W if index % 2 == 0 else Outcome.L, B)
        for index, day in enumerate(days)
    }
    entries = {A: ("A", "Ms1e"), B: ("B", "Ms1w")}
    return History(
        {
            DATE: BashoState(
                banzuke=Banzuke(
                    riks=Riks(entries),
                    rikchii=RikChii({rid: Chii.from_str(chii) for rid, (_, chii) in entries.items()}),
                    rikshik=RikShikona({rid: Shikona(name) for rid, (name, _) in entries.items()}),
                ),
                summary=Summary(
                    {
                        Day(day): _daily([bouts[day]] if day in bouts else [])
                        for day in range(1, 16)
                    }
                ),
            )
        }
    )


def _bout(a: RikId, outcome: Outcome, b: RikId) -> BoutResult:
    other = Outcome.L if outcome == Outcome.W else Outcome.W
    return BoutResult(
        rikishi1=a,
        outcome1=outcome,
        rikishi2=b,
        outcome2=other,
        decision=Decision("blank"),
        symbol=Symbol.W if outcome == Outcome.W else Symbol.L,
    )


def _daily(bouts: list[BoutResult]) -> DailyResults:
    lookup = ResultLookup({Pair(bout.rikishi1, bout.rikishi2): bout for bout in bouts})
    return DailyResults(torikumi=Torikumi(lookup), results_lookup=lookup)


def _record(source: str, wins: int, losses: int, absences: int) -> FinalRecord:
    return FinalRecord(
        source_text=source,
        wins=wins,
        losses=losses,
        absences=absences,
        draws=0,
    )


class _ShikonaStore:
    def full_shikona(self, _rikishi_id: RikId) -> str:
        return "A"
