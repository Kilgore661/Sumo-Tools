# Proposal for the P89 gap distribution experiment

## Research question

How often do the two traces differ by a little or a lot, and how much of
their total discrepancy comes from the largest gaps? Step 1 found a
bout-weighted mean absolute gap of 4.91 percentage points. It also found
that 23% of rank pairs were within five points and those pairs accounted
for 69.5% of bouts. The distribution will show how representative the
average is for both a plotted rank pair and a bout on the historical
schedule. [Step 1 research record](01%20Exploratory%20Support%20and%20Scope.md)

## Inputs and scope

Reuse Step 1's matched pair table and record its hash. It covers January
1989 through November 2026 and contains 11,673 distinct-rank pairs and
494,909 bouts in the chart's displayed rank domain. Each unordered pair
appears once. Carry every eligible pair forward, including those with one
bout. Retain the same scopes: overall, each of the six within-division
groups, and cross-division matchups.
[Matched pair table](../../../../../../files/output/analysis/p89_rank_pair_consistency/exploratory-november-2026/matched_pairs.csv)

## Distribution measures

Use the absolute difference between the observed win fraction and the
P89 probability for each pair, in percentage points. For every scope,
report pair and bout totals, the median and 90th-percentile gap, and the
shares within 5, 10 and 20 points. Give each pair weight 1 in the first
view and weight equal to its bout count in the second. A bout therefore
inherits the absolute gap of its rank pair.

Define each percentile as the smallest gap at which the cumulative share
reaches the requested percentile. Count exact threshold matches as within
the threshold. Five points carries forward the descriptive yardstick
from Step 1. Ten and twenty points describe progressively larger misses.
Show the cumulative share across all observed gap values so the comparison
is readable beyond those three thresholds.

## Where the largest gaps occur

For gaps above 10 and above 20 points, report the share of pairs, the share
of bouts, and the share of total absolute discrepancy. Calculate the last
share under both weighting schemes by dividing the weighted sum of gaps
in the tail by the weighted sum of gaps across the whole scope.

Compare the tail with the full sample using bout counts and distinct basho
counts. Reuse the Step 1 cutoff values as boundaries between support bands
and report the total and tail pair and bout counts in each band. Check
whether the largest bout-weighted contributions cluster at particular
division boundaries or repeatedly involve the same chii. For recurrent
chii, record the opponents, support, and signed gaps from that chii's
perspective. This distinguishes a recurring direction of error from
several large gaps pointing in different directions.

The observed win fraction is noisier for sparsely observed pairs. A tail
concentrated in those pairs would motivate a follow-up comparison against
the amount of variation expected at their actual bout counts. A pattern
repeated across well-supported opponents would motivate a focused chii
or schedule analysis.

## Deliverables and checks

Produce the distribution summary, cumulative distribution data and a
plot, and an auditable tail table that retains bout and basho support.
Check the pair and bout totals against Step 1 and independently reproduce
the overall five-point shares before interpreting the new summaries.
Record the code, input hash, results, conclusions and next step in the
Step 2 research record. This experiment extends the magnitude comparison
in the [study proposal](Proposal.md).
