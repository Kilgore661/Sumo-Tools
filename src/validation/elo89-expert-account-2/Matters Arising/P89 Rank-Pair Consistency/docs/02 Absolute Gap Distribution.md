# Step 2 — Absolute gap distribution

Most historical bouts belong to rank pairs whose observed win rates are
close to P89's predictions. Large gaps are common when each plotted rank
pair counts equally, and they contribute enough to the bout-weighted
discrepancy to merit a closer look.

## Experiment

Use the frozen Step 1 pair table for January 1989 through November 2026.
The experiment includes all 11,673 eligible distinct-rank pairs and all
494,909 bouts. For the full sample, each within-division scope, and the
cross-division scope, compare the distribution of absolute observed–P89
gaps with equal weight per pair and with weight proportional to bout
count. The 5, 10 and 20 percentage-point thresholds describe the
distribution. The Step 1 cutoff values define support bands for examining
the tail. [Experiment proposal](Proposal%20-%20Gap%20Distribution.md)

## Code and results

Run the [distribution module](../../../../../analysis/site89/p89_gap_distribution.py)
with the Step 1 run directory and a new output directory:

```powershell
python -m src.analysis.site89.p89_gap_distribution files/output/analysis/p89_rank_pair_consistency/exploratory-november-2026 files/output/analysis/p89_rank_pair_consistency/my-distribution-run
```

- [Run record and input hash](../../../../../../files/output/analysis/p89_rank_pair_consistency/gap-distribution-november-2026/run.json).
- [Distribution summary](../../../../../../files/output/analysis/p89_rank_pair_consistency/gap-distribution-november-2026/distribution_summary.csv),
  [cumulative distribution data](../../../../../../files/output/analysis/p89_rank_pair_consistency/gap-distribution-november-2026/cumulative_distribution.csv)
  and [plot](../../../../../../files/output/analysis/p89_rank_pair_consistency/gap-distribution-november-2026/cumulative_distribution.png).
- [Tail summary by scope and boundary](../../../../../../files/output/analysis/p89_rank_pair_consistency/gap-distribution-november-2026/tail_summary.csv),
  [support bands](../../../../../../files/output/analysis/p89_rank_pair_consistency/gap-distribution-november-2026/support_bands.csv),
  [tail pair table](../../../../../../files/output/analysis/p89_rank_pair_consistency/gap-distribution-november-2026/tail_pairs.csv)
  and [chii summary](../../../../../../files/output/analysis/p89_rank_pair_consistency/gap-distribution-november-2026/chii_tail.csv).

All eight scopes match the Step 1 pair and bout totals. An independent
calculation from the observed and predicted probabilities reproduced the
five-point counts of 2,698 pairs and 343,878 bouts.

## Conclusions

| Overall measure | Equal weight per rank pair | Weighted by bout count |
| --- | ---: | ---: |
| Median absolute gap | 18.88 pp | 3.02 pp |
| 90th-percentile absolute gap | 55.85 pp | 10.15 pp |
| Within 5 pp | 23.1% | 69.5% |
| Within 10 pp | 37.0% | 89.8% |
| Within 20 pp | 51.1% | 96.7% |

Gaps above 20 points cover 5,709 pairs and 16,130 bouts. They represent
3.26% of bouts and contribute 22.95% of the total bout-weighted absolute
discrepancy. The median pair in this tail was observed in one basho.
Of the 5,709 pairs, 5,460 (95.6%) had fewer than ten bouts and accounted
for 64.7% of the bouts in the tail. Gaps above 10 points account for
10.21% of bouts and 42.34% of the bout-weighted absolute discrepancy.

Cross-division matchups have the widest bout-weighted distribution.
Their median gap is 7.61 points and their 90th percentile is 33.95 points.
Jonidan–Jonokuchi contributes about 58% of the cross-division
bout-weighted discrepancy from gaps above 20 points. Some large gaps
also recur in well-supported matchups. J10 and J12 won 23.54 and 20.40
points less often against J14 than P89 predicted, respectively. Each
pair met more than 400 times across 134 basho.

The full sample remains the comparison scope. The two weightings explain
why many plotted points can be far apart while the gap for most scheduled
bouts is modest. Support is useful for interpreting the tail, and the J14
examples show that some of the largest gaps persist in frequently
scheduled matchups.

## Next step

Estimate how large the gaps would be if P89 supplied the probabilities
for the observed schedule. Hold each pair's bout count and P89 probability
fixed and use binomial draws as a reference for independent bouts.
Recompute the distribution and tail summaries on each draw and compare
them with the observed results. This would help judge how much of the
tail is consistent with sampling variation at the actual bout counts.
The historical sample overlaps P89's fitting period, and the reference
assumes independent outcomes within pairs.
