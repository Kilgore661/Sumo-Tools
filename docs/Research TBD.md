# Research TBD

This is the project-wide list of research ideas worth returning to. The
entries are optional investigations. The linked notes hold the evidence
and any detailed proposals. Project-wide liabilities are tracked in
[Open Issues](Open%20Issues.md).

## Elo-89 and rating models

- **Deferred — Short-window performance ratings.** A maximum-likelihood
  performance rating can support phrases such as “fighting like a 2550,” but a
  15-bout basho cannot estimate it with the precision suggested by the bare
  number. Reconsider a research artifact only if it can present uncertainty
  honestly and answer something more useful than actual versus expected wins.
  [Decision record and derivation](Elo-89%20Performance%20Ratings%20-%20Deferred%20Artifact.md)
- **TBD — Glicko-2-like systems.** Compare Elo-89 with a model that tracks
  uncertainty alongside each rikishi’s rating. Would that improve forecasts
  for newcomers or returning rikishi, where two equally large rating gaps
  can rest on very different amounts of evidence? Use the same eligible
  bouts and measure performance on later results.
  [Expert Account, alternatives](../src/validation/elo89-expert-account-2/13%20Other%20Choices%20Are%20Possible.md#uncertainty-and-additional-state)
- **TBD — Rikishi-based iteration.** Fit starting ratings for individual
  rikishi from the bout record, following Élő’s idea of estimating values
  for individual players. With more than 9,000 rikishi and limited evidence
  for some of them, ask whether this is a sound basis for first ratings.
  Then use the resulting ratings to study what chii says about
  performance as a separate exercise. This would let us ask how much
  agreement with the banzuke survives when chii has not supplied the
  starting estimates.
  [Expert Account, Section 9](../src/validation/elo89-expert-account-2/09%20The%20Exact%20Elo-89%20Model.md#a-parallel-in-chess)
- **TBD — Provisional ratings.** Investigate whether Elo-89 should treat a
  rikishi’s rating as provisional while it rests on relatively few bouts,
  following Élő’s approach. Consider when it should become established and
  how bouts involving a provisional rikishi should affect both ratings.
  [Élő on provisional ratings](https://uscf1-nyc1.aodhosting.com/CL-AND-CR-ALL/CL-ALL/1961/1961_06.pdf#page=9)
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
- **TBD — Chii/Elo-89 career-shape comparison.** Create a research artifact
  which shows chii and Elo-89 traces together for the same rikishi and ask
  whether their shapes tell broadly similar career stories. This is an
  informal plausibility check: broad agreement would show that Elo-89 is not
  obviously infeasible, but would not formally validate the rating system.
  Reuse the Career Comparisons machinery with `Both` hard-wired, allow multiple
  rikishi, and advise readers to select only one or two so the paired traces
  remain legible. Keep this out of the ordinary Career Comparisons skill
  options and treat it as research rather than a first-class public
  deliverable. [Related artifact and UI issue](Open%20Issues.md#career-comparison-explanation-goat-discussion-and-both-validation)

## Basho results

- **TBD — Wins by banzuke rank and era.** Create a research artifact showing
  the observed probability that a rikishi listed at rank *x* gets exactly
  *n* official wins in a basho. Break the distribution down by era and
  report sample counts and percentages separately for full records and
  records with absences, including complete non-appearances. For example,
  how often does a Yokozuna finish exactly 13–2 in each era? These are
  historical frequencies by rank. The Basho Results Surprise label instead
  uses Elo-89 expectations against the opponents actually faced.
