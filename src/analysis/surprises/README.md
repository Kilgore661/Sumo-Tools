# Elo-89 Surprises

This project investigates a possible producer for identifying unusually good
or bad in-basho results relative to Elo-89 expectations. Makuuchi is the
primary analytical and publication target; division remains a producer
parameter so the same calculation can support Juryo and, without a publication
commitment, the lower divisions.

The first-draft proposal is in
[`docs/Proposal - In-Basho Elo-89 Surprises.md`](docs/Proposal%20-%20In-Basho%20Elo-89%20Surprises.md).

The production-facing contract and unresolved matters are in
[`docs/Proposal - Surprise Measurement Producer.md`](docs/Proposal%20-%20Surprise%20Measurement%20Producer.md).
The [handoff on Surprise and absences](docs/Handoff%20-%20Surprise%20and%20Absences.md)
records the current behaviour, review examples and open decisions.

The first production use is the optional **Surprise** column in Basho Results.
It is off by default and is populated by the Site89 analysis producer.

## Exploratory producer

The first read-only prototype compiles observations after each rated fight, empirical
distributions, histograms, threshold frequencies and review candidates from a
saved Elo-89 bout ledger. Makuuchi and the January 1989 epoch are the defaults;
both division and epoch are command-line parameters. The common coordinate is
completed rated fights, so lower-division results do not depend on assumptions
about which calendar days rikishi should fight.

```powershell
python -m src.analysis.surprises
```

For example:

```powershell
python -m src.analysis.surprises `
  --division juryo `
  --epoch 1995/01 `
  --output-root files/output/analysis/surprises_juryo
```

Outputs include audit CSVs, a Markdown report and responsive HTML charts which
load Plotly from the Plotly CDN. The producer is exploratory and does not adopt
definitions of “notable” or “exceptional.”
