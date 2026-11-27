# Step 1 — Exploratory support and scope

The first comparison examined whether low bout support or an overly broad
rank domain justified excluding any group from the P89 rank-pair study.
The decision was to carry the full eligible sample into the next comparison.

## Experiment

Freeze the Observed and Predicted chart exports and the P89 table from one
site bundle. For each distinct pair of displayed ranks, compare the observed
win rate with the fixed P89 prediction at `q = 400`. Count each unordered
pair once and orient the signed gap as observed minus predicted for the
higher chii. Keep same-chii matchups in a separate diagnostic.

The run covers January 1989 through November 2026. It matched 11,673
distinct-rank pairs across 494,909 bouts, with no unmatched pairs. The
empirical chart pipeline reproduced the bout and win counts for every
matched pair and supplied the count of distinct basho.

The sensitivity check used minimum bout counts of 1, 10, 25, 50, 100 and
250 to show the coverage lost as the cutoff rises. It reported the overall
sample, six within-division scopes, and the cross-division scope at each
cutoff. The grouped comparison pooled within-division pairs by displayed
rank distance (one, two to three, or four or more steps) and cross-division
pairs by the two divisions involved.

## Code and results

- [Exploratory runner](../../../../../analysis/site89/p89_consistency.py)
  and [run instructions](../README.md#run-the-exploratory-comparison).
- [Run record and frozen input hashes](../../../../../../files/output/analysis/p89_rank_pair_consistency/exploratory-november-2026/run.json).
- [Cutoff sensitivity](../../../../../../files/output/analysis/p89_rank_pair_consistency/exploratory-november-2026/cutoff_sensitivity.csv),
  [matchup groups](../../../../../../files/output/analysis/p89_rank_pair_consistency/exploratory-november-2026/aggregated_groups.csv),
  and [full distinct-rank pair table](../../../../../../files/output/analysis/p89_rank_pair_consistency/exploratory-november-2026/matched_pairs.csv).

## Results and decision

Across the full sample, the bout-weighted signed gap was +0.47 percentage
points and the bout-weighted mean absolute pair gap was 4.91 points. Using
five points as a descriptive yardstick, all 48 cutoff summaries had signed
gaps within ±5 points, and 32 of 48 had mean absolute gaps at or below
5 points. These summaries reuse bouts across scopes and cutoffs.

With all cross-division pairs included, the signed gap was +1.41 points
and the mean absolute gap was 12.97 points. All six cross-division summaries
exceeded 5 points on the absolute measure, and four were below 8 points.
Cross-division pairs averaged about 8 bouts per pair, compared with about
50 within divisions. This makes sampling variation a plausible contributor
to the absolute gaps. Differences in direction across division boundaries
also help explain why the pooled signed gap is small.

The mean absolute gap grew with rank distance in every division. Some large
discrepancies had substantial support. Within Juryo, J14 matchups accounted
for about 8% of bouts and 29% of the total bout-weighted absolute discrepancy.
For example, J10 won 48.3% of 429 bouts against J14 across 134 basho, compared
with 71.8% predicted. This identifies a specific case for further examination.

Retain all eligible rank pairs and division scopes. Keep the cutoff results
as a sensitivity check. If further comparisons show that a discrepancy is
concentrated in sparse pairs or at the edges of the chart's displayed rank
domain, examine bout counts, basho coverage and scope before revisiting the
inclusion rules. Record the rationale and show the effect of any change
alongside the full-sample result.

## Next step

Compare the distribution of absolute gaps across all eligible pairs and
within each division scope. Report the median and 90th percentile, the
shares within 5, 10 and 20 percentage points, and how much of the total
absolute discrepancy comes from the largest gaps. Show the distribution
both with equal weight per rank pair and with weight proportional to bout
count. In this run, 23% of pairs fell within five points and accounted for
69.5% of bouts, so the two views can tell different stories.

Use the pair table to check whether large gaps are isolated, concentrated
in sparse matchups, or recur across well-supported matchups involving the
same chii. Record that comparison in its own research step.

Another possible follow-up is to pool neighbouring chii into rank bands,
for example J1–J7 and J8–J14 in Juryo, and compare their signed and absolute
gaps. This could help locate a discrepancy that spans several ranks within
a division. Defer rank-band analysis until a specific pattern gives us a
reason to choose and compare bands.
