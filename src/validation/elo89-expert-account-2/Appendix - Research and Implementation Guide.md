# Appendix: Research and Implementation Guide

## Purpose

The expert account is a synthesis, not a self-contained archive of every
derivation, experiment and implementation decision. The complete project is
[open source](https://github.com/Kilgore661/Sumo-Tools). This appendix points
to the work which defines the current model, supports the principal empirical
claims and records important qualifications.

The guide is deliberately selective. Superseded development notes and the
broader drafting record are archived separately and do not define the current
model.

Research results remain attached to the model, data snapshot and comparison
declared in their source. A result obtained for an earlier prior or an earlier
end date is not silently treated as a new experiment on the final contract.
Where such work still supports a retained policy, that limitation is stated
below.

## The exact Elo-89 contract

The prose specification is [Chapter 9](09%20The%20Exact%20Elo-89%20Model.md).
The production implementation is divided as follows:

- [`model.py`](../../analysis/elo89/model.py) defines the Elo-89 run state and
  recorded observations;
- [`replay.py`](../../analysis/elo89/replay.py) implements the chronological
  recurrence, population shifts, forecasts and bout updates;
- [`producer.py`](../../analysis/elo89/producer.py) binds the accepted prior,
  (K) schedule and input history to the replay;
- [`config.py`](../../analysis/elo89/config.py) identifies the accepted P89
  fitting boundary and immutable run;
- [`output.py`](../../analysis/elo89/output.py) writes the reproducible rating
  artifacts and their manifest; and
- [`bouts.py`](../../analysis/prediction/bouts.py) supplies the common eligible-
  bout selection used by the analyses.

The exact divisional (K) schedule is stored in
[`elo_fide.json`](../../../files/input/elo_fide.json). A standard production
bundle records the resolved inputs and outputs in its generated
[`manifest.json`](../../../files/output/analysis/site89_bundle/sources/elo89/manifest.json).
Files beneath `files/output` are generated locally and are not tracked by Git.

## The January 1989 data boundary

The earlier [bout-data completeness investigation](../../analysis/docs/story/17%20Pre-1989%20Bout-Data%20Completeness%20and%20Rating%20Persistence.md)
establishes that pre-1989 lower-division coverage is substantial but
incomplete. Its lifecycle discussion belongs to an earlier stage of the work
and should not be read as the present Elo-89 contract.

The later [1989--1998 bout-data completeness audit](../../../docs/1989-1998%20Bout-Data%20Completeness%20Audit.md)
rechecks the first ten years of the Elo-89 period at bout level. All sixty
basho contained opponent-paired lower-division results; fifty-nine matched the
corresponding career-result symbols exactly, and the remaining case contained
all seven daily bouts despite anomalous career symbols. This supports the
account's direct statement that the required banzuke and bout record is
available from January 1989.

The separate [Mae-zumo data audit](../../../docs/Mae-zumo%20%28Mz%29%20Data%20Semantics%20and%20Audit.md)
records why incomplete Mz--Mz detail is not the same question as completeness
for bouts between rikishi on the banzuke.

## Ordinary Elo and the interpretation of a rating

The conceptual background used in Chapters 2--7 is developed in:

- [Strength, Purpose and Model Bias](../../analysis/docs/2026%2009%2011%20Strength,%20Purpose%20and%20Model%20Bias%20-%20Lab%20Note.md);
- [Chii and the Measurement of Strength](../../analysis/docs/2026%2009%2026%20Chii%20and%20the%20Measurement%20of%20Strength.md);
- [What It Means to Test a Sumo Model](../../../docs/What%20It%20Means%20to%20Test%20a%20Sumo%20Model.md); and
- the [standard Elo account for a STEM reader](../../analysis/docs/story/06%20Draft%20Standard%20Elo%20Account%20for%20the%20STEM%20Reader.md).

These sources explain why a rating is a model state rather than a direct
observation, why different purposes can justify different summaries, and why
predictive evidence does not by itself establish a unique meaning of
“strength”.

## (q), divisional (K), and the initial model comparison

The [Basic Elo predictive investigation](../../analysis/prediction/docs/experiments/Findings.md)
examines the (q=400) baseline, forecast-before-update protocol, calibration
and rating-maturity effects.

The [controlled retrospective model comparison](../../analysis/elo_model_selection/docs/Results%201.md)
compares constant and divisional (K), and equal and informed
initialisation, over the same eligible bouts. It supports the general use of
divisional (K) and informed initialisation. It does not establish that the
exact 10/15/25/35 schedule is optimal, and it predates the final P89
artifact. The current schedule is therefore partly an empirically supported
policy and partly a retained modelling judgement.

## P89 first ratings

The current production account is the
[P89 README](../../analysis/elo89/prior/README.md). The
[Appendix B](Appendix%20B%20-%20The%20Elo-89%20Entrant%20Prior.md) explains the
evidence rule, iterative mapping search, support-weighted aggregation and evidential
limits. The retained
[aggregation account](../../analysis/equelo_prior_aggregation/README.md)
records the exact promotion decision and artifact identity.

The principal open successor programme is the
[Entrant Prior Mapping Optimisation](Matters%20Arising/Entrant%20Prior%20Mapping%20Optimisation/README.md)
matter arising. It proposes a leakage-controlled comparison of regularised,
hierarchical and optimisation-based alternatives; it does not alter P89.

The fitting implementation is in
[`src.analysis.elo89.prior`](../../analysis/elo89/prior/producer.py). The
accepted side-specific fitted artifact is generated at:

```text
files/output/analysis/elo89/prior/2026-09/run-002/prior.csv
```

The exact paired values consumed by production are persisted in the
[P89 prior CSV](../../analysis/equelo_prior_aggregation/results/priors.csv).
The standard site-data replay copies those values into its generated
[`prior.csv`](../../../files/output/analysis/site89_bundle/sources/elo89/prior.csv).

The retained table is empirical and unsmoothed. It is not constrained to be
monotone with chii. The investigations above discuss sparse-cell instability
and reject an extreme tighter fit, but they do not constitute a dedicated
evaluation of monotonicity or of a monotone or smoothed alternative.

## Population anchoring and normalisation

The retained population policy was selected in the
[Tranche 1 normalisation account](../../analysis/docs/story/15%20Tranche%201%20-%20Population%20Normalisation%20Policy.md).
That work compares population policies while holding the declared fitted
inputs fixed and explains why a longitudinal coordinate requires an explicit
open-population rule.

Later work separates three questions which should not be conflated:

- the [normalisation contribution investigation](../../analysis/elo89_normalisation/docs/Normalisation%20Investigation.md)
  measures how common shifts contribute to reported individual changes;
- the [signed findings](../../analysis/elo89_normalisation/docs/Signed%20Findings.md)
  retain the direction of those contributions; and
- the [per-chii drift findings](../../analysis/elo89_normalisation/docs/Per-Chii%20Drift%20Findings.md)
  show that preserving one global mean does not make ratings stationary at
  every chii or prove absolute cross-era equivalence.

The production recurrence is in
[`replay.py`](../../analysis/elo89/replay.py). The diagnostic accounting code
is in [`accounting.py`](../../analysis/elo89_normalisation/accounting.py).

## Chii as evidence and baseline

The [chii prediction findings](../../analysis/chii_prediction/docs/Findings.md)
record the standalone stronger-chii baseline and a later matched
winner-selection comparison with production Elo-89. The latter compares
categorical accuracy on the same bouts. The separate
[P89 rank-pair consistency check](Appendix%20B%20-%20The%20Elo-89%20Entrant%20Prior.md#rank-pair-consistency-check)
has measured exploratory gaps between probabilities and observed win fractions.

The measurement and interpretation issues are developed more broadly in
[Chii and the Measurement of Strength](../../analysis/docs/2026%2009%2026%20Chii%20and%20the%20Measurement%20of%20Strength.md).

## Connectivity, selective schedules, and toy evidence

The [Toy Elo research guide](../../analysis/toy_elo/README.md) collects the
controlled work on incomplete comparison graphs, division-like populations
and sparse bridges. These experiments demonstrate mechanisms and failure
modes under their declared artificial conditions. They do not establish the
size of the same effects in the historical sumo network.

The production account therefore treats connectivity and selective scheduling
as qualifications on interpretation, not as measured corrections silently
applied to the ratings.

## What has and has not been compared

The main retained empirical comparisons are:

| Question | Principal record | Scope qualification |
| --- | --- | --- |
| Does chronological Basic Elo contain information beyond 50--50? | [Basic Elo findings](../../analysis/prediction/docs/experiments/Findings.md) | Retrospective, beginning January 1989 |
| Constant or divisional (K); equal or informed initialisation? | [Model-selection results](../../analysis/elo_model_selection/docs/Results%201.md) | Earlier fitted prior; supports policies rather than every final numerical choice |
| Are informed first ratings useful, and is final P89 operationally valid? | [Appendix B](Appendix%20B%20-%20The%20Elo-89%20Entrant%20Prior.md) | P89 inherits a tested fitted-source lineage and has replay/build verification; the incremental effect of support-weighted aggregation was not isolated |
| No population adjustment or whole-population preservation? | [Normalisation policy](../../analysis/docs/story/15%20Tranche%201%20-%20Population%20Normalisation%20Policy.md) | Comparison conditional on the fixed inputs used there |
| How large are normalisation contributions? | [Normalisation investigation](../../analysis/elo89_normalisation/docs/Normalisation%20Investigation.md) | Diagnostic rather than a new model-selection gate |
| Does a fixed mean stabilise every chii? | [Per-chii drift findings](../../analysis/elo89_normalisation/docs/Per-Chii%20Drift%20Findings.md) | Descriptive historical audit |
| How often does the stronger chii win? | [Chii findings](../../analysis/chii_prediction/docs/Findings.md) | Favourite accuracy, not a probability comparison |
| Does production Elo-89 pick more winners than stronger chii? | [Matched chii findings](../../analysis/chii_prediction/docs/Findings.md#matched-production-elo89-comparison) | Retrospective, with the same bout denominator for both rules |
| Do P89-implied rank-pair probabilities match observed rates? | [Appendix B](Appendix%20B%20-%20The%20Elo-89%20Entrant%20Prior.md#rank-pair-consistency-check) | Exploratory gaps measured on history overlapping the fit. The sampling-variation comparison is deferred for this publication. |

No comparable completed experiment in the repository establishes superiority
over a Glicko-like uncertainty model, a dynamic Bayesian paired-comparison
model, a fitted probabilistic chii model or a model with persistent matchup
effects. The current evidence is also primarily retrospective. Those absences
are limitations, not evidence that the untested alternatives would win.

## Production and publication artifacts

The standard site-data build is implemented by
[`site89/producer.py`](../../analysis/site89/producer.py). It writes the Elo-89
run beneath `sources/elo89` and records the files used by the website in the
bundle manifest. The website build and its data boundary are described in the
[implementation plan](../../products/make_site89/docs/Implementation%20Plan.md).

The generated artifacts needed to reproduce or audit a particular published
release include:

- the site-bundle manifest;
- the Elo-89 run manifest;
- the paired P89 CSV and its source hash;
- the exact (K) configuration;
- the input-history identity and final basho;
- the bout ledger containing pre-update forecasts; and
- the basho-start, day-end and normalised basho-end rating states.

Generated files are intentionally outside source control. A published release
must therefore preserve or distribute the relevant bundle rather than rely on
the repository alone to recreate a past data snapshot.

Before publishing a run as production Elo-89, check the manifest's prior
source hash against the accepted P89 hash in
[Appendix B](Appendix%20B%20-%20The%20Elo-89%20Entrant%20Prior.md#status)
and verify the K configuration against the accepted schedule. The producer
permits overrides and emits the same `model_id` for those runs. The manifest
label alone cannot establish that a run used the production contract.
Keep runs that substitute a different prior or K schedule under a separate
comparison label and record the substituted inputs. Preserve the exact K
configuration and code revision with the release record. The current
manifest records K by path and History by source description and date
range. Keep the snapshot identity in the release record alongside it.

### History snapshots and prior refits

The acquisition epoch is January 1958 and the Elo-89 replay epoch is
January 1989. The latest represented basho comes from the captured data.
Record the capture time and whether that basho is partial or complete.
The prior-fitting cutoff is an independent, inclusive input. It governs
the fit and leaves acquisition free to collect later results.

1. Before a release, preserve the exact represented History export and
   record its SHA-256. Use that export as the replay input. The site-data
   builder accepts it via `--history-zip`.
2. For each prior fit considered for promotion, record the fitting History
   export and its SHA-256, the inclusive fitting cutoff, the code revision
   and the fitted and paired prior identities. The fitting command also
   accepts `--history-zip`. Record the promoted paired prior hash with
   the release that uses it. Preserve older fits and their provenance.
3. When refreshing data for a new release, distinguish newly added results
   from changes to previously published History. If an upstream correction
   or parser repair changes previously published ratings, note the affected
   period and the reason where known. Keep the previous snapshot and prior
   so the result can be traced or reproduced. See the
   [source freshness policy](../../infra/docs/Source%20Data%20Freshness%20and%20Upstream%20Revisions.md).

The intended cadence is to refit after each completed basho using all
eligible post-1988 evidence through that basho. Each promoted fit has its
own identity. The installed P89 described here remains the September 2026
fit until a successor is promoted. Testing earlier fitting cutoffs remains
future research.

