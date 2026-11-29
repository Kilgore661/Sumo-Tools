# P89 Rank-Pair Consistency

**Status.** The exploratory support and absolute-gap distribution
comparisons are complete. The sampling-variation study is deferred for
this publication. Any follow-up should start from the full eligible sample.

The study asks how closely the installed P89 entrant-prior table reproduces
historical win rates between ranks. It complements the completed comparison
of production Elo89 and the higher-chii rule on individual bouts.

The [standalone proposal](docs/Proposal.md) sets out the inputs, the
comparison measures and the decisions to make before running the study.
The expert account explains how the check fits the evidence for the entrant
prior. [Appendix B](../../Appendix%20B%20-%20The%20Elo-89%20Entrant%20Prior.md#rank-pair-consistency-check)

## Research record

[Handoff and resumption notes](Handoff.md).

Each completed step has its own record with the experiment, code and
outputs, conclusions, and the next step.

1. [Exploratory support and scope](docs/01%20Exploratory%20Support%20and%20Scope.md).
2. [Absolute gap distribution](docs/02%20Absolute%20Gap%20Distribution.md).
   [Experiment proposal](docs/Proposal%20-%20Gap%20Distribution.md).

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
