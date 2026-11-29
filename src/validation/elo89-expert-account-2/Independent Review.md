# Independent Review of the Elo-89 Expert Account

**29 November 2026.** Review of the second account and its implementation at
`91a202f`, tracing the work back to the original account at `aa311ee`.
The core rating recurrence agrees with the account on the rules examined.
This update records the disposition of the findings through `679d02d`.
The account now documents the release provenance procedure and the
exploratory P89 results. The replay enforces the same-day participant rule.

## Changes reviewed

| Date | Commits | Change |
| --- | --- | --- |
| 22 October | `aa311ee` | First thirteen-chapter account. |
| 25–28 October | `8085e6b`–`ad9f9f8` | Investigations of missing kimarite, frozen rating persistence and off-banzuke results. |
| 30 October–6 November | `8bfa2ef`, `f0c7524`, `10b75ff`, `8d9ecf6`, `d2b1fa5` | Successor account, code and prose alignment, refocus on the current model, and research guide. |
| 7–9 November | `aa9f52d`, `c2a87cc`, `da714c8` | P89 documentation, promotion of the epsilon-8.5 entrant prior, and completion of the substantive Appendix B account. |
| 25–27 November | `a7c83aa`, `349316e`, `8ac84fa` | Matched Elo-89 versus stronger-chii result incorporated in the account, followed by exploratory P89 rank-pair results in Matters Arising. |

See the [original three-matter handoff](../elo89-expert-account/Matters%20Arising/Three%20Matters%20-%20Summary%20and%20Review%20Handoff.md)
and the [archived intermediate review](archive/Expert%20Account%20Review%20-%20State%20of%20Play.md)
for the earlier decisions and their context.

## Model coherence

The account distinguishes ordinary Elo, the broader Elo-like family, the
production Elo-89 contract, and P89 as a fitted input to that contract.
The implementation selects paired W/L outcomes independently of kimarite,
rejects eligible W/L records with off-banzuke participants, and keeps stored
ratings literally frozen during absence from the banzuke. It shifts only
active ratings at basho boundaries, accounts for unequal-K rating mass in the
end shift, and records bout probabilities before the corresponding updates.
See [Chapter 9](09%20The%20Exact%20Elo-89%20Model.md),
[bout selection](../../analysis/prediction/bouts.py), and
[the replay](../../analysis/elo89/replay.py).

Chapter 12 separates definitions and mathematical consequences from
empirical findings, judgements, assumptions and open questions. Its
matched stronger-chii comparison supports categorical winner selection
on the historical sample. It leaves the probabilistic comparison against a
fitted chii baseline open. See [Chapter 12](12%20What%20Has%20and%20Has%20Not%20Been%20Established.md).

## Findings and current disposition

### Model identity and release reproducibility

The producer accepts overrides for the prior and K configuration. The
manifest still labels the resulting run `elo-89`, so an alternate
configuration can carry the canonical model name. Commit `3817cdb` documents
the manual release check. Verify the accepted prior hash and K schedule
before publication and label runs using substituted values as comparisons.
The manifest still records K by path and History by source description
and date range. The release record supplies the exact input identities.
See [the release guide](Appendix%20-%20Research%20and%20Implementation%20Guide.md#production-and-publication-artifacts)
and [the manifest writer](../../analysis/elo89/output.py).

### Historical revisions and rolling prior fits

Two snapshots with the same latest basho can differ because of partial
tournament coverage, upstream revisions, or parser repairs. Seven apparent
July 2026 off-banzuke cases disappeared after a TD parsing repair.
Commit `679d02d` integrates that example into Chapter 11 and documents
preserving and hashing the exact History exports used to fit and replay.
The procedure calls for identifying changes to previously published ratings
and retaining the earlier inputs. It depends on the release operator.
See [Chapter 11](11%20Critique%20of%20Elo-89.md#11-historical-inputs-can-change-within-the-same-date-range)
and the [snapshot and refit procedure](Appendix%20-%20Research%20and%20Implementation%20Guide.md#history-snapshots-and-prior-refits).

Acquisition starts at January 1958 and Elo-89 replays from January 1989.
The latest represented basho comes from the snapshot. The prior-fitting
cutoff is an explicit, inclusive input. The intended practice is to refit
after each completed basho using the full available post-1988 record
through that basho and retain each promoted prior's provenance. The
installed P89 still identifies the fit through September 2026. Varying
the cutoff to test earlier fits remains a separate experiment.

### Same-day bout order

An overlap in the rated stream would make same-day processing order affect
ratings and forecasts. Commit `6cae55c` makes the replay reject a repeated
rikishi in the same day's rated bouts before any updates. The error names
the basho, day and rikishi. The check examines the represented bout stream
and cannot detect raw duplicates already collapsed upstream. See
[Chapter 9](09%20The%20Exact%20Elo-89%20Model.md#inputs-and-time-domain)
and [the replay](../../analysis/elo89/replay.py).

### P89 rank-pair research status

Commit `3817cdb` updates Chapter 12, Appendix B and the research guide
with the exploratory quantification. The study covered 11,673 distinct rank pairs and 494,909
bouts in the chart's displayed domain. It found a signed gap of +0.47
percentage points and a bout-weighted mean absolute gap of 4.91 points.
The sampling-variation reference and final interpretation remain open.
The sample overlaps P89's fitting history. It describes historical
agreement on the observed schedule. Evidence about generalisation requires
results outside that fitting history. See
[Appendix B](Appendix%20B%20-%20The%20Elo-89%20Entrant%20Prior.md#rank-pair-consistency-check)
and the [27 November handoff](Matters%20Arising/P89%20Rank-Pair%20Consistency/Handoff.md).

### Limits already disclosed

The account discloses that P89 uses future information within its fitting
period, that rating maturity matters despite the absence of individual
uncertainty estimates, and that divisional K is a coarse proxy. It also
documents sparse lower-rank evidence, selective schedules and connectivity,
normalisation contributions to individual changes, and the conditional
meaning of cross-era comparisons. Concrete safeguards include freezing
P89 for later evaluation, matching bouts when comparing winner selection,
and qualifying generalisations to unsupported matchups and populations.
See [Chapter 11](11%20Critique%20of%20Elo-89.md) and
[Chapter 13](13%20Other%20Choices%20Are%20Possible.md).

## Verification

The review checked the account against the replay, producer, manifest writer
and retained research records. The 23 targeted tests covering production
Elo-89, loading the paired prior, the matched chii comparison and the chii
baseline passed. The P89 exploratory figures above come from the retained
handoff. The same-day check passed 15 focused tests and a production
History smoke test that replayed 583,860 rated bouts from January 1989
through November 2026.
