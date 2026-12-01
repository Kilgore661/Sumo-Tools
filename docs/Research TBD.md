# Research TBD

This is the project-wide list of research ideas worth returning to. The
entries are optional investigations. The linked notes hold the evidence
and any detailed proposals. Project-wide liabilities are tracked in
[Open Issues](Open%20Issues.md).

## Elo-89 and rating models

- **TBD — Glicko-2-like systems.** Compare Elo-89 with a model that tracks
  uncertainty alongside each rikishi’s rating. Would that improve forecasts
  for newcomers or returning rikishi, where two equally large rating gaps
  can rest on very different amounts of evidence? Use the same eligible
  bouts and measure performance on later results.
  [Expert Account, alternatives](../src/validation/elo89-expert-account-2/13%20Other%20Choices%20Are%20Possible.md#uncertainty-and-additional-state)
- **TBD — Rikishi-based iteration.** Fit starting ratings for individual
  rikishi from the bout record, with no chii-to-rating map in the fitting
  loop. Then use the resulting ratings to study what chii says about
  performance as a separate exercise. This would let us ask how much
  agreement with the banzuke survives when chii has not supplied the
  starting estimates.
  [Expert Account, Section 9](../src/validation/elo89-expert-account-2/09%20The%20Exact%20Elo-89%20Model.md#a-parallel-in-chess)
- **TBD — Earlier P89 fitting cutoffs.** Once the current model exploration
  is complete, fit P89 through progressively earlier basho and evaluate
  each frozen table on later bouts. Ask how far back the cutoff can move
  before its forecasts or starting values become materially less useful.
  [Expert Account, fitting and release provenance](../src/validation/elo89-expert-account-2/Appendix%20-%20Research%20and%20Implementation%20Guide.md#history-snapshots-and-prior-refits)
- **TBD — Sampling variation in P89 rank-pair gaps.** Revisit this if we
  have reason to improve forecasting within the current Elo-89 structure.
  Compare the observed gaps with the variation expected given the same bout
  counts and P89 probabilities, then examine discrepancies that persist
  among well-supported pairs. This work is deferred for publication.
  [Research handoff](../src/validation/elo89-expert-account-2/Matters%20Arising/P89%20Rank-Pair%20Consistency/Handoff.md#if-the-study-is-resumed)
