# P89 Rank-Pair Consistency

**Status.** The first exploratory comparison is complete. Further
comparisons will use the full eligible sample.

The study asks how closely the installed P89 entrant-prior table reproduces
historical win rates between ranks. It complements the completed comparison
of production Elo89 and the higher-chii rule on individual bouts.

The [standalone proposal](docs/Proposal.md) sets out the inputs, the
comparison measures and the decisions to make before running the study.
The expert account explains how the check fits the evidence for the entrant
prior. [Appendix B](../../Appendix%20B%20-%20The%20Elo-89%20Entrant%20Prior.md#proposed-rank-pair-consistency-check)

## Exploratory decision on support and scope

The January 1989 to November 2026 run compared 11,673 distinct-rank pairs
across 494,909 bouts in the chart's displayed rank domain. The cutoff table
contains 48 summaries covering the overall sample, six within-division
scopes, and the cross-division scope at six minimum bout counts. The rows
overlap because they reuse bouts across cutoffs and scopes.

Using five percentage points as a descriptive yardstick, the signed gap
was within ±5 points in all 48 summaries. The bout-weighted mean absolute
pair gap was at most 5 points in 32 of 48 summaries. All six cross-division
summaries exceeded 5 points on the absolute measure, and four of the six
were below 8 points. With all cross-division pairs included, the signed
gap was +1.41 points and the mean absolute gap was 12.97 points.
Cross-division pairs were comparatively sparse, averaging about eight
bouts per pair versus about fifty within divisions. Sparse support can
increase the absolute gap through sampling variation.

These results are encouraging enough to retain every eligible pair and
scope for the next comparisons. The five-point yardstick describes the
observed agreement, and the cutoff table shows how sensitive the summaries
are to filtering. If further comparisons reveal discrepancies
concentrated in sparsely observed pairs or at the edges of the displayed
domain, check their bout counts, basho coverage, and scope before deciding
whether to revise the inclusion rule. Explain any revision and show its
effect alongside the full-sample result.

Run record and cutoff table: `files/output/analysis/p89_rank_pair_consistency/exploratory-november-2026/`.

## Run the exploratory comparison

From the repository root, run:

```powershell
python -m src.analysis.site89.p89_consistency files/output/analysis/site89_bundle files/output/analysis/p89_rank_pair_consistency/my-run
```

Choose a new output directory for each run. The runner freezes the chart
inputs and bundle prior, exports all matched pairs, and reports same-chii
and unmatched pairs separately. The cutoff table compares the full sample
with the specified minimum bout counts (`--cutoffs` to override the
defaults). The grouped table includes every matched distinct-chii pair.
See `run.json` for the input hashes, History interval, and rules used.

Use `--basho-source empirical` to recalculate basho counts through the
chart's empirical matchup pipeline from the live History. Counts are
reported for pairs whose totals and higher-chii wins match the frozen
chart. If only the bundle is available, `--basho-source ledger` provides
provisional coverage where the Elo replay ledger matches those totals.
