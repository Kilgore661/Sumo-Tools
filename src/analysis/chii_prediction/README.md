# Chii winner prediction

Count how often the rikishi with the stronger pre-basho chii wins. This is a
standalone descriptive baseline, with no Elo fitting or probability calibration.

See [Findings](docs/Findings.md) for the motivation, recorded results, relationship
to the earlier Elo scores, and the agreed limits of this probe.

The completed matched test of current production Elo89 against the higher-chii
rule is specified in
[Proposal: Matched Elo89 versus Chii Winner Accuracy](docs/Proposal%20-%20Matched%20Elo89%20vs%20Chii%20Accuracy.md)
and recorded in [Findings](docs/Findings.md). On the common 583,115-bout domain,
production Elo89 selected 57.774% of winners and higher chii selected 52.635%.
The predeclared ordering `Elo89 > higher chii > random choice` was confirmed
on the matched historical record. This is a necessary retrospective
validation, not a claim that Elo89 is the best possible model.

Each normal site build regenerates the Elo Validation research chart from
the production Elo89 replay for that build. Each point is the arithmetic
mean of 12 per-basho gaps. To export the original frozen study separately:

```powershell
python -m src.analysis.chii_prediction.export_validation_chart files/output/analysis/chii_prediction/elo89_vs_chii_1989_01_to_2026_11/bout_comparison.csv --output files/output/analysis/chii_prediction/elo-validation.csv
```

Run from the repository root:

```powershell
python -m src.analysis.chii_prediction
python -m src.analysis.chii_prediction --start 1989/01 --end 2026/07
python -m src.analysis.chii_prediction.compare_elo89 `
  --history-zip "files/output/Historys/1989_01 to 2026_11.zip" `
  --evaluation-start 1989/01 `
  --evaluation-end 2026/11
```

Options: `--history-zip PATH`, `--start YYYY/MM`, `--end YYYY/MM`,
`--output-root PATH`. The default source is
`files/output/Historys/1958_01 to 2026_11.zip`; the default range begins in
1989/01 and ends at the latest represented basho in that archive.

Outputs in `files/output/analysis/chii_prediction` include both dates in each
filename, for example `counts_1989_01_to_2026_07.csv`,
`report_1989_01_to_2026_07.md`, and `manifest_1989_01_to_2026_07.json`
(source path/hash, range and counts). Re-running the same range replaces these
files; use a different output root to retain separate runs of that range.

The numerator is higher-chii wins; the denominator is eligible bouts. Stronger
means lower `Chii.ordinal()`, including side and annotations. Each W/L result
is counted once using the existing prediction bout selector. Defaults (FS/FP)
and other outcomes are excluded. Blank kimarite does not exclude W/L results.
Missing chii excludes a bout and is reported. The archive also contains some
opponents with equal recorded chii (for example Ms60eTD in 1996/01); these
are excluded and counted separately because no stronger chii can be selected.

Each division row contains bouts with both rikishi in that division.
Cross-division bouts have their own row. The six division rows plus the
cross-division row partition ALL, so no bout is counted twice in that total.
Empty groups have undefined rates, displayed as n/a. The aggregate is weighted
by bout count, not an average of division percentages.

The report gives counts, win percentage, and percentage points above 50%.
These are observed frequencies, not a significance test. The default starts
in 1989 because earlier lower-division records are incomplete. Earlier ranges
can be requested, but results cover only the represented bouts.
