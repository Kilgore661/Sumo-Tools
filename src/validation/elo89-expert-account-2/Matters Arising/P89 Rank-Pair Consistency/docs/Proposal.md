# Proposal for testing P89 against observed rank-pair win rates

## Research question

Do the probabilities implied by the fixed Elo89 entrant-prior table, P89,
track the observed win rates between ranks in scheduled sumo bouts? In the
website's **Win probability by ranks** chart, the Observed and Predicted
traces appear broadly similar. This study would measure how closely they
agree and identify where they diverge.

Each trace fixes a selected rank (chii), such as M1, and varies the opponent's
rank along the x-axis. **Observed** is the fraction of bouts won by the
selected rank. **Predicted** uses the two fixed P89 rank ratings with the
Elo expectation at `q = 400`. Each rank pair therefore has one predicted
probability, regardless of the rikishi involved.

A separate matched experiment found that full Elo89 picked 57.774% of
winners, against 52.635% for the higher-chii rule on the same 583,115 bouts
from January 1989 through November 2026. That checks the full model as a
winner selector. The proposed comparison checks the initialisation table
as a source of rank-pair probabilities. The two results can coexist
because P89 can capture average differences between ranks while full Elo89
uses individual bout histories to distinguish opponents.
[Matched Elo89 findings](../../../../../analysis/chii_prediction/docs/Findings.md)

## Data and comparison scope

Freeze the Observed and Predicted CSVs from one site build and record their
hashes, the History interval and the P89 table used. The producer writes
`observed_trace_points.csv` and `rating_trace_points.csv` under
`files/output/analysis/site89_bundle/site/ratings-models/observed-vs-modelled/win-probability-by-standing/data/`
in the standard bundle. The observed CSV includes the number of bouts and
wins behind each empirical rate. [Site data producer](../../../../../analysis/site89/win_probability.py)

1. Use the chart's displayed rank domain and join by selected and opponent
   chii. Report unmatched pairs and the number of observed bouts they
   represent.
2. In pooled summaries, count each unordered pair once. M1 vs J1 and J1 vs M1
   are complementary views of the same bouts. Orient signed gaps consistently
   by taking the higher chii as the selected side.
3. Report same-chii matchups separately. P89 assigns them 50% by construction.
   For the division breakdown, group bouts with both ranks in the same
   division and report cross-division pairs separately.

## How to measure similarity

- **Magnitude, primary measure.** Compute the bout-weighted mean absolute
  gap between observed and predicted probabilities, in percentage points.
  Report it overall and by division, alongside bout and distinct-pair
  counts.
- **Shape.** Measure correlation within each selected-rank trace across its
  opponent ranks. Report how much support each trace has and flag traces
  with too few points or no variation. Keep pooled correlation secondary,
  since broad rank ordering can make it high even when particular traces
  disagree.
- **Systematic differences.** Inspect signed gaps for well-supported pairs,
  including whether P89 tends to overstate the higher rank's chances.
  Retain the observed confidence intervals and bout counts so readers can
  distinguish well-supported discrepancies from noisy rates.

## Decision and interpretation

Agree on a practically meaningful tolerance for the primary gap, and a
support rule for the diagnostics, before examining the discrepancies.
Correlation alone cannot establish agreement in probability. If no tolerance
can be justified, report the measured agreement without a pass/fail verdict.
The initial comparison can use the existing CSVs. If the decision requires
an uncertainty interval for the pooled gap, retain bout-level data and
resample whole basho while holding P89 fixed.

P89 was fitted using results through September 2026, so some agreement on
the overlapping record is expected. A close match would support the
historical consistency of the rank-to-rating table. Material discrepancies
on well-supported matchups would give us specific cases to investigate.
Performance on bouts after the fitting cutoff is a separate test.
[Expert account of the P89 prior](../../../Appendix%20B%20-%20The%20Elo-89%20Entrant%20Prior.md#proposed-rank-pair-consistency-check)

## Deliverables

Produce an auditable table of the matched rank pairs, a summary of the
overall and division-level gaps, and the trace-level correlations. Explain
which rank pairs account for the largest well-supported disagreements and
give a conclusion scoped to the declared History snapshot.

Start by reviewing the comparison scope and settling the tolerance and
support rules. Then run the comparison against the frozen inputs.
