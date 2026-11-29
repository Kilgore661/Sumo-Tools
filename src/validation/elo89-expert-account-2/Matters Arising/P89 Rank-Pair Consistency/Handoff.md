# P89 rank-pair consistency handoff

**Publication decision, 29 November 2026.** The exploratory results are
sufficient for the account. The sampling-variation study is deferred.
Production Elo-89 already improved on the higher-chii rule and chance in
the matched historical winner-selection comparison. That modest
predictive gain is sufficient for the current purpose, given how hard
individual sumo outcomes are to predict. The comparison leaves open how
much of the P89 rank-pair discrepancy is due to sampling variation.

The study compares fixed P89 probabilities with historical win rates for
the rank pairs that actually met. The January 1989 to November 2026 sample
overlaps P89's fitting period.

## Completed work

1. **Support and scope.** The exploratory comparison matched 11,673
   distinct-rank pairs and 494,909 bouts in the chart's displayed rank
   domain. The full-sample signed gap was +0.47 percentage points and the
   bout-weighted mean absolute gap was 4.91 points. The cutoff table is a
   sensitivity check. The decision was to retain every eligible pair
   and division scope. Each unordered pair counts once, and same-chii
   bouts have a separate diagnostic. Chii-level investigation and
   aggregation of neighbouring chii into rank bands remain possible
   follow-ups. [Step 1 record](docs/01%20Exploratory%20Support%20and%20Scope.md)
2. **Absolute-gap distribution.** The median gap was 18.88 points with
   equal weight per pair and 3.02 points with bout weighting. Gaps above
   20 points accounted for 3.26% of bouts and 22.95% of the total
   bout-weighted absolute discrepancy. About 96% of pairs in that tail
   had fewer than ten bouts, although J10–J14 and J12–J14 each had more
   than 400. [Step 2 record](docs/02%20Absolute%20Gap%20Distribution.md)

## If the study is resumed

Use Step 1's frozen `matched_pairs.csv`, including the bout count and
P89 probability for each pair. Hold the schedule, probabilities and
scope fixed. Draw a win count for each pair from a binomial distribution
using its bout count and predicted win probability. Recompute the
absolute-gap distribution and tail summaries for both weightings.
Compare the observed distributions with the simulated reference overall,
within each division, and across divisions. Record the seed, number of
draws, and reference intervals.

The reference assumes independent bouts with a fixed probability per
pair. It estimates how much disagreement the observed schedule could
produce through sampling variation under P89. Revisit support rules
only if a later analysis identifies a concrete reason, and show the
effect of any change alongside the full-sample result.

## Files and reproducibility

- [Study proposal](docs/Proposal.md) and
  [distribution experiment proposal](docs/Proposal%20-%20Gap%20Distribution.md).
- [Step 1 runner](../../../../analysis/site89/p89_consistency.py) and
  [Step 2 runner](../../../../analysis/site89/p89_gap_distribution.py).
  The two step records link the outputs and give the run commands.
- The frozen Step 1 run is under
  `files/output/analysis/p89_rank_pair_consistency/exploratory-november-2026/`.
  The Step 2 run is in the sibling `gap-distribution-november-2026/`.
  These generated runs are Git-ignored. Preserve or transfer them with
  their run metadata when moving to another checkout.
- The Step 2 input SHA-256 is
  `d257e5602972f28c392d025d5936375fa6b3d6605712bebcd46aa5af61e70894`.
  Check it before reusing a copied or regenerated `matched_pairs.csv`.

Give each completed experiment a step record with its question, code,
results, conclusions and next step. At closeout, reconcile the records
against the study proposal, including the open item on trace-level
correlation, and explain any changes in scope or deliverables. The
finished research record should then stand on its own.
