"""Produce the canonical window-adjudicated consecutive-appearance records."""

from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, Mapping

from src.analysis.absences.jsa_check.model import FinalRecord
from src.analysis.absences.jsa_check.source import load_final_records
from src.analysis.sumo_history.constants import TOP_N_LIMIT
from src.infra.get_bios.FullShikonaStore import FullShikonaStore
from src.infra.live_store.api import get_history
from src.sumo_core.BasicEnums import Division, MSD, Outcome
from src.sumo_core.BasicPrimitives import Day, Month, RikId, Year
from src.sumo_core.History import Date, History


OUTPUT_ROOT = Path("files/output/analysis/sumo_history/records/consecutive_bouts")
EPOCH = Date.from_ints(1989, 1)
WINDOWS = (
    (1, 2),
    (3, 4),
    (5, 6),
    (7, 8),
    (9, 10),
    (11, 12),
    (13, 14, 15),
)


@dataclass(frozen=True)
class SanctionedAbsence:
    """A missed-day interval which does not break an appearance streak."""

    rikishi_id: RikId
    date: Date
    start_day: Day
    end_day: Day
    reason: str

    def includes(self, rikishi_id: RikId, date: Date, day: int) -> bool:
        return (
            self.rikishi_id == rikishi_id
            and self.date == date
            and int(self.start_day) <= day <= int(self.end_day)
        )


SANCTIONED_ABSENCES = (
    SanctionedAbsence(
        rikishi_id=RikId(5944),
        date=Date(Year(2022), Month(7)),
        start_day=Day(13),
        end_day=Day(15),
        reason="Heya Covid quarantine withdrawal.",
    ),
)


@dataclass(frozen=True)
class Streak:
    rikishi_id: RikId
    start: str
    end: str
    bouts: int
    open: bool


@dataclass
class _State:
    start: str | None = None
    end: str | None = None
    bouts: int = 0


@dataclass(frozen=True)
class LongestStreakRow:
    position: int
    rikishi_id: int
    shikona: str
    bouts: int
    possible_bouts: int
    precision: str
    uncertainty_help: str
    start: str
    end: str
    end_sort: str
    clean: bool


@dataclass(frozen=True)
class AuditStreakRow:
    rikishi_id: int
    shikona: str
    policy: str
    bouts: int
    start: str
    end: str
    open: bool


@dataclass(frozen=True)
class ConsecutiveBoutsOutputs:
    output_root: Path
    longest_streak_candidates_csv: Path
    streaks_audit_csv: Path


def build_consecutive_bouts_outputs(
    history: History,
    final_records: Mapping[Date, Mapping[RikId, FinalRecord]] | None = None,
    output_root: Path = OUTPUT_ROOT,
    *,
    limit: int = TOP_N_LIMIT,
) -> ConsecutiveBoutsOutputs:
    """Write canonical window-adjudicated candidate and audit artifacts."""

    if final_records is None:
        final_records = load_final_records(
            start=(int(EPOCH.year), int(EPOCH.month)),
            end=(int(max(history).year), int(max(history).month)),
        )
    shikona_store = FullShikonaStore.from_sources(history)
    guaranteed, possible, definite_breaks, ambiguity = compute_consecutive_bout_records(
        history, final_records
    )
    candidates = longest_streak_rows(
        guaranteed=guaranteed,
        possible=possible,
        definite_breaks=definite_breaks,
        ambiguity=ambiguity,
        shikona_store=shikona_store,
        limit=limit,
    )
    audit = tuple(
        AuditStreakRow(
            rikishi_id=int(streak.rikishi_id),
            shikona=shikona_store.full_shikona(streak.rikishi_id),
            policy=policy,
            bouts=streak.bouts,
            start=streak.start,
            end="-" if streak.open else streak.end,
            open=streak.open,
        )
        for policy, streaks in (("guaranteed", guaranteed), ("possible", possible))
        for streak in streaks
    )

    output_root.mkdir(parents=True, exist_ok=True)
    outputs = ConsecutiveBoutsOutputs(
        output_root=output_root,
        longest_streak_candidates_csv=output_root / "longest_streak_candidates.csv",
        streaks_audit_csv=output_root / "streaks_audit.csv",
    )
    _write_dataclass_csv(candidates, outputs.longest_streak_candidates_csv)
    _write_dataclass_csv(audit, outputs.streaks_audit_csv)
    return outputs


def compute_consecutive_bout_records(
    history: History,
    final_records: Mapping[Date, Mapping[RikId, FinalRecord]],
) -> tuple[list[Streak], list[Streak], set[RikId], dict[RikId, list[str]]]:
    """Return guaranteed and optimistic streak partitions over History."""

    states = {"guaranteed": {}, "possible": {}}
    completed = {"guaranteed": [], "possible": []}
    definite_breaks: set[RikId] = set()
    ambiguity: dict[RikId, list[str]] = defaultdict(list)
    previous_rikishi: set[RikId] = set()

    for date in sorted(history):
        basho = history[date]
        current_rikishi = set(basho.banzuke.riks)
        for missing in previous_rikishi - current_rikishi:
            for policy in states:
                _close(missing, states[policy], completed[policy])
        previous_rikishi = current_rikishi
        represented_days = tuple(sorted(int(day) for day in basho.summary))
        complete = represented_days == tuple(range(1, 16))
        outcomes = _outcomes_by_rikishi_and_day(basho.summary, current_rikishi)

        for rikishi_id in sorted(current_rikishi, key=int):
            chii = basho.banzuke.get_chii(rikishi_id)
            by_day = outcomes[rikishi_id]
            assigned_windows: tuple[int, ...] = ()
            ambiguous_windows: tuple[int, ...] = ()
            legacy_break_at_end = False
            if complete and not _is_sekitori(chii) and date >= EPOCH:
                record = final_records.get(date, {}).get(rikishi_id)
                if record is None:
                    raise ValueError(f"Missing final record for {date} rikishi {rikishi_id}")
                empty = tuple(
                    index
                    for index, window in enumerate(WINDOWS, start=1)
                    if not any(by_day.get(day) for day in window)
                )
                if record.absences and len(empty) == record.absences:
                    assigned_windows = empty
                elif record.absences:
                    ambiguous_windows = empty
                    ambiguity[rikishi_id].append(
                        f"{date}: {record.absences} recorded absence(s), "
                        f"candidate window(s) {_window_labels(empty)}"
                    )
            elif complete and not _is_sekitori(chii):
                expected = 8 if date <= Date.from_ints(1960, 5) else 7
                confirmed = sum(
                    outcome is not None and outcome != Outcome.FP
                    for outcome in by_day.values()
                )
                legacy_break_at_end = confirmed < expected
            assigned_starts = {WINDOWS[index - 1][0] for index in assigned_windows}
            ambiguous_starts = {WINDOWS[index - 1][0] for index in ambiguous_windows}

            for day in represented_days:
                if day in assigned_starts:
                    for policy in states:
                        _close(rikishi_id, states[policy], completed[policy])
                    definite_breaks.add(rikishi_id)
                if day in ambiguous_starts:
                    _close(rikishi_id, states["guaranteed"], completed["guaranteed"])

                outcome = by_day.get(day)
                sanctioned = _is_sanctioned(rikishi_id, date, day)
                if sanctioned:
                    continue
                if outcome is not None:
                    if outcome == Outcome.FP:
                        for policy in states:
                            _close(rikishi_id, states[policy], completed[policy])
                        definite_breaks.add(rikishi_id)
                    else:
                        label = f"{date}/{day:02d}"
                        for policy in states:
                            _append(rikishi_id, label, states[policy])
                elif complete and _is_sekitori(chii):
                    for policy in states:
                        _close(rikishi_id, states[policy], completed[policy])
                    definite_breaks.add(rikishi_id)

            if legacy_break_at_end:
                for policy in states:
                    _close(rikishi_id, states[policy], completed[policy])
                definite_breaks.add(rikishi_id)

    for policy in states:
        for rikishi_id in sorted(states[policy], key=int):
            _close(rikishi_id, states[policy], completed[policy], open=True)
    return (
        completed["guaranteed"],
        completed["possible"],
        definite_breaks,
        dict(ambiguity),
    )


def longest_streak_rows(
    *,
    guaranteed: Iterable[Streak],
    possible: Iterable[Streak],
    definite_breaks: set[RikId],
    ambiguity: Mapping[RikId, list[str]],
    shikona_store: FullShikonaStore,
    limit: int,
) -> tuple[LongestStreakRow, ...]:
    """Return one longest guaranteed row per rikishi."""

    guaranteed_best = _best_by_rikishi(guaranteed)
    possible_best = _best_by_rikishi(possible)
    guaranteed_count: dict[RikId, int] = defaultdict(int)
    for item in guaranteed:
        guaranteed_count[item.rikishi_id] += 1
    ordered = sorted(
        guaranteed_best.values(),
        key=lambda streak: (-streak.bouts, streak.start, int(streak.rikishi_id)),
    )[:limit]
    rows = []
    for position, streak in enumerate(ordered, start=1):
        possible_streak = possible_best[streak.rikishi_id]
        # Career-level ambiguity only qualifies this displayed record when it
        # can change the longest-streak total.  An uncertain later basho must
        # not put an asterisk on an already completed exact record.
        is_ambiguous = possible_streak.bouts > streak.bouts
        details = ""
        if is_ambiguous:
            details = (
                f"Guaranteed streak: {streak.bouts} appearances. "
                f"Possible maximum: {possible_streak.bouts}. "
                + "; ".join(ambiguity.get(streak.rikishi_id, ()))
                + ". The final record proves an absence occurred, but the empty "
                "scheduling windows do not locate it uniquely."
            )
        rows.append(
            LongestStreakRow(
                position=position,
                rikishi_id=int(streak.rikishi_id),
                shikona=shikona_store.full_shikona(streak.rikishi_id),
                bouts=streak.bouts,
                possible_bouts=possible_streak.bouts,
                precision="ambiguous" if is_ambiguous else "exact",
                uncertainty_help=details,
                start=streak.start,
                end="-" if streak.open else streak.end,
                end_sort="9999/99/99" if streak.open else streak.end,
                clean=(
                    streak.rikishi_id not in definite_breaks
                    and streak.rikishi_id not in ambiguity
                    and guaranteed_count[streak.rikishi_id] == 1
                ),
            )
        )
    return tuple(rows)


def _outcomes_by_rikishi_and_day(summary, rikishi_ids: set[RikId]):
    result = {rikishi_id: {} for rikishi_id in rikishi_ids}
    for day in sorted(summary):
        for bout in summary(day).results_lookup.values():
            result.setdefault(bout.rikishi1, {})[int(day)] = bout.outcome1
            result.setdefault(bout.rikishi2, {})[int(day)] = bout.outcome2
    return result


def _is_sekitori(chii) -> bool:
    return isinstance(chii.level, MSD) or chii.level == Division.JURYO


def _is_sanctioned(rikishi_id: RikId, date: Date, day: int) -> bool:
    return any(absence.includes(rikishi_id, date, day) for absence in SANCTIONED_ABSENCES)


def _append(rikishi_id: RikId, label: str, states: dict[RikId, _State]) -> None:
    state = states.setdefault(rikishi_id, _State())
    if state.start is None:
        state.start = label
    state.end = label
    state.bouts += 1


def _close(
    rikishi_id: RikId,
    states: dict[RikId, _State],
    completed: list[Streak],
    *,
    open: bool = False,
) -> None:
    state = states.setdefault(rikishi_id, _State())
    if state.start is None or state.end is None:
        return
    completed.append(
        Streak(
            rikishi_id=rikishi_id,
            start=state.start,
            end=state.end,
            bouts=state.bouts,
            open=open,
        )
    )
    state.start = None
    state.end = None
    state.bouts = 0


def _best_by_rikishi(streaks: Iterable[Streak]) -> dict[RikId, Streak]:
    result: dict[RikId, Streak] = {}
    for streak in streaks:
        incumbent = result.get(streak.rikishi_id)
        if incumbent is None or (-streak.bouts, streak.start) < (-incumbent.bouts, incumbent.start):
            result[streak.rikishi_id] = streak
    return result


def _window_labels(indices: Iterable[int]) -> str:
    labels = [
        f"{WINDOWS[index - 1][0]}-{WINDOWS[index - 1][-1]}"
        for index in indices
    ]
    return ", ".join(labels) if labels else "none"


def _write_dataclass_csv(rows: Iterable[object], path: Path) -> None:
    rows = tuple(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=tuple(rows[0].__dataclass_fields__))
        writer.writeheader()
        writer.writerows(asdict(row) for row in rows)


def main() -> None:
    history = get_history()
    outputs = build_consecutive_bouts_outputs(history)
    print(f"Wrote {outputs.longest_streak_candidates_csv}")
    print(f"Wrote {outputs.streaks_audit_csv}")


if __name__ == "__main__":
    main()
