# Independent Review of the Elo-89 Expert Account

**29 November 2026.** Review of the second account and its implementation at
`91a202f`, tracing the work back to the original account at `aa311ee`.
The core rating recurrence agrees with the account on the rules examined.
The main weaknesses are in how runs identify their model and inputs, and in
how the account reports the status of the latest P89 research. The mitigations
below are proposals for later integration.

The account now records the production provenance check in the
[Research and Implementation Guide](Appendix%20-%20Research%20and%20Implementation%20Guide.md#production-and-publication-artifacts)
and the exploratory P89 results in
[Appendix B](Appendix%20B%20-%20The%20Elo-89%20Entrant%20Prior.md#rank-pair-consistency-check).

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

## Attack surfaces and proposed mitigations

### Model identity and release reproducibility

The producer accepts overrides for the prior and K configuration. The
manifest still labels the resulting run `elo-89`, so an alternate
configuration can carry the canonical model name. Reserve that name for runs
that match the accepted contract and identify alternate runs as candidates.
A contract fingerprint can bind the accepted P89 contents, exact K schedule,
q, and versioned replay rules. See [the producer](../../analysis/elo89/producer.py)
and [the manifest writer](../../analysis/elo89/output.py).

The manifest records the prior source hash, a descriptive history source
and date range, and a path to the K configuration. Corrections to SumoDB,
parser changes, and edits to that configuration can change the replay
within the same date range. The off-banzuke investigation offers a concrete
example. Seven apparent July 2026 cases disappeared after a TD parsing
repair. Preserve the represented input snapshot and hash it, archive and
hash the K configuration, and record the code revision and artifact hashes.
Until then, qualify reproducibility on preservation of the exact external
inputs. See the [Research and Implementation Guide](Appendix%20-%20Research%20and%20Implementation%20Guide.md#production-and-publication-artifacts)
and the [site-build data integrity proposal](../../products/make_site89/docs/2026-10-30%20Site%20Build%20Data%20Integrity%20and%20History%20Consistency.md).
The account now discloses this risk in [Chapter 11](11%20Critique%20of%20Elo-89.md#11-historical-inputs-can-change-within-the-same-date-range)
and records the [snapshot and refit procedure](Appendix%20-%20Research%20and%20Implementation%20Guide.md#history-snapshots-and-prior-refits).

### Same-day bout order

Chapter 9 relies on ordinary same-day bouts having disjoint participants.
The selector sorts by participant pair, and the replay does not check for
overlap. An unexpected overlap in eligible records could make that sort
order affect ratings and forecasts. Check for duplicate bout identities
before they can collapse into the result lookup. Audit overlapping eligible
bouts and distinguish input defects from any valid exceptions that require
an explicit chronological rule. See [Chapter 9](09%20The%20Exact%20Elo-89%20Model.md#inputs-and-time-domain)
and [bout selection](../../analysis/prediction/bouts.py).

### P89 rank-pair research status

Chapter 12, Appendix B, and the research guide predate the exploratory
quantification. The study covered 11,673 distinct rank pairs and 494,909
bouts in the chart's displayed domain. It found a signed gap of +0.47
percentage points and a bout-weighted mean absolute gap of 4.91 points.
The sampling-variation reference and final interpretation remain open.
Report the exploratory result with its scope and note the overlap with
P89's fitting history. It describes historical agreement on the observed
schedule. Evidence about generalisation requires results outside that
fitting history. See the [27 November handoff](Matters%20Arising/P89%20Rank-Pair%20Consistency/Handoff.md).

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
handoff.
