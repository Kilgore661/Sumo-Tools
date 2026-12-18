# Most Consecutive Bouts

## Status

Settled public artifact using the sub-sekitori scheduling-window policy.

The public page id is:

```text
most_consecutive_bouts
```

## Policy

- `W`, `L`, `FS` and draws are appearance points.
- `FP` breaks a streak on its represented day.
- An unsanctioned missing sekitori appearance breaks a streak.
- From 1989/01, a sub-sekitori final-record absence is assigned to an empty
  JSA scheduling window when that assignment is unique.
- An assigned empty window splits the appearances on either side without
  inventing an exact absence day.
- When the recorded absences cannot be assigned uniquely, `bouts` is the
  guaranteed lower bound and `possible_bouts` is the optimistic maximum.
- Sanctioned exceptions use the existing whitelist, currently Tamawashi's
  2022/07 heya-quarantine withdrawal.
- Earlier represented History retains basho-level adjudication because the
  window experiment begins at 1989/01. The normal eight-bout era through
  1960/05 is handled explicitly.

An ambiguous public value receives an asterisk. Its accessible hover text
gives the guaranteed total, possible maximum and affected basho/windows.

`Whole` means that no break is present in the represented career. It is not a
statement about the validity of the displayed streak.

## Outputs

The producer writes:

```text
longest_streak_candidates.csv
streaks_audit.csv
```

Only `longest_streak_candidates.csv` is published. The audit file supports
review of the streak partitions behind the public candidates.

## Production

The site89 data bundle must be regenerated before a local-only site build,
because an older bundle does not contain the additional required artifact:

```powershell
py -m src.analysis.site89
py -m src.products.make_site89 --local-only
```
