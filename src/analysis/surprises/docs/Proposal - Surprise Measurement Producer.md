# Surprise methodology

## Status

Implemented as a first production-facing producer and Basho Results column.
The measurement is usable, but the treatment and interpretation of
non-appearances remain explicitly unresolved.

## Purpose

For each rikishi in a represented basho, measure how far his rated results so
far depart from Elo-89's pre-fight expectations, then describe historically
unusual positive and negative departures with a compact label.

The intended first use is an optional **Surprise** column in Basho Results. It
allows equal records to be distinguished by the strength of opposition and
can identify an ordinary-looking record which was highly unexpected.

This is a measurement of results against model expectation. It is not an
estimate of a temporary hidden rating, a judgement of absolute sumo quality,
or a forecast of the remaining basho.

## Measurement

After a rikishi's first `d` rated fights in a basho, Surprise is actual rated
wins minus expected wins. For each fight, subtract the pre-bout Elo-89 win
probability from the result (1 for a win, 0 for a loss), then sum the
differences. A positive score means more wins than expected and a negative
score means fewer.

The expected wins depend on both rikishi's ratings before each fight. A 10–5
record can be close to expectation for a 2600-rated rikishi and well above
expectation for a 2200-rated rikishi. The actual opponents determine how much
each record exceeds expectations.

Completed rated fights are the comparison coordinate. Calendar day is retained
as context but does not define the reference population. This gives Makuuchi,
Juryo and the seven-fight lower divisions the same calculation without
predicting lower-division fight days.

Public classifications begin after five rated fights. Before then the Surprise
column is blank: the calculation is possible, but the first draft deliberately
avoids presenting very early results as historically notable.

### Relationship to ΔElo and K

In each rated bout, the rikishi's Elo change is the difference between the
result and the expected win probability, multiplied by his own `K`. If his
`K` is fixed across the rated bouts being measured, his bout-only ΔElo is
`K × Surprise`. If `K` varies across those bouts, Surprise is the sum of the
individual bout changes divided by their respective `K` values. The displayed
ΔElo can also include a basho-end rating adjustment and is rounded for display.

At a given rated-fight count in a division with a shared `K`, such as Juryo
(`K = 25`) or Makushita (`K = 35`), every Surprise cutoff has an equivalent
bout-only ΔElo cutoff. Multiplying the positive and negative Surprise cutoffs by
the shared `K` gives the Elo gains and losses that qualify for each tier.
Makuuchi uses different `K` values by rank, so the equivalent ΔElo cutoff
depends on the rikishi's rank. Dividing out each rikishi's own `K` puts their
results on the same scale before applying the division's historical cutoffs.

## Historical reference and levels

Reference distributions are separate for every `(division, completed rated
fights)` pair from the default January 1989 epoch. They are not recalculated
within each individual basho. Therefore the same surprise value in the same
division after the same number of rated fights receives the same label within
one version of the reference run.

Each performance receives only its strongest applicable label:

| Signed tier | Display label | Empirical band |
|---:|---|---|
| +3 | Astonishingly good | at or above 99.5% |
| +2 | Exceptionally good | 97.5–99.5% |
| +1 | Notably good | 95–97.5% |
| 0 | blank | 5–95% |
| −1 | Notably disappointing | 2.5–5% |
| −2 | Exceptionally disappointing | 0.5–2.5% |
| −3 | Astonishingly disappointing | at or below 0.5% |

Equivalently, notable-or-better results occupy the outer 10 per cent,
exceptional-or-better the outer 5 per cent, and astonishing results the outer
1 per cent, all combining the two tails.

## Producer contract

`src.analysis.surprises.producer` consumes one saved `Elo89Artifacts` run and
defaults to epoch `1989/01`. It:

1. reads only bouts already rated by Elo-89;
2. builds cumulative observations after each rated fight and classifies from
   the fifth rated fight onward;
3. caps ordinary lower-division analytical endpoints at seven fights;
4. calculates empirical thresholds by division and fight count;
5. assigns the strongest signed tier to each observation;
6. retains the latest available observation for each `(basho, rikishi)`; and
7. writes `thresholds.csv`, `measurements.csv` and `manifest.json` beneath the
   site bundle's `sources/surprises/` directory.

The Basho Results producer consumes the returned measurement mapping and adds
the label, signed tier, surprise value, percentile, rated-fight count and latest
rated calendar day to every payload row. Rows with no rated fight remain blank.

## Basho Results presentation

The table has a **Surprise** checkbox, off by default. Enabling it adds a
sortable 😮 column after prizes. One, two or three exclamation marks show
notable, exceptional or astonishing results above expectation. Question marks
show the equivalent tiers below expectation. Other results appear blank.
Sorting uses the tier first and the raw Surprise score within each tier.

The hover text gives the full label, raw Surprise, empirical percentile, rated-fight count,
latest contributing day, and an explicit reminder that fusen and
non-appearances are excluded.

## Known unresolved matters

### Fusen

Elo-89 excludes paired fusen outcomes under the accepted “no fight, no
information” rule. The official score shown in Basho Results can therefore
contain a win or loss which is absent from the surprise calculation. The
producer does not invent a probability or residual for that result. This can
make the visible record and rated-fight count differ.

### Absences and withdrawals

A rikishi with no rated fight has no surprise value. A rikishi who withdraws
retains the classification reached after his last rated fight. The measurement
does not currently say whether withdrawing itself was surprising, harmful or
informative.

One proposed rule is to classify only rikishi who have missed no bouts as of
the displayed results. Under that rule, a 14–0–1 record would have a blank
Surprise cell. A blank would mean either an ordinary result or insufficient
information for a classification. The Result note would explain both meanings.

Applying the rule would require deciding how to handle fusen on each side and
how to identify missed opportunities in an in-progress basho, especially
below Juryo. We would also need to decide whether to apply the same eligibility
rule to the historical reference distributions. An absence-sensitive measure
remains a separate research question, particularly when the missing opponent
is unknown.

### Yokozuna non-appearance

Yokozuna non-appearance is the most conspicuous case where readers may regard
absence as noteworthy even though the rating model records no competitive
information. It is not yet clear whether this belongs in the Surprise column,
in a separate availability/absence indicator, or only in the displayed result.
The first implementation leaves it blank or unchanged and documents the gap.

### Threshold drift

The empirical boundaries can move when later basho are added. The run manifest
records the epoch and History coverage, but a policy for freezing or versioning
public thresholds remains TBD.

### Interpretation and validation

The labels are descriptive percentile bands, not statistical-significance
claims. Further review should inspect boundary examples, particularly notable
but non-exceptional cases, and check whether the words retain face validity in
Makuuchi. Juryo and lower divisions are supported by the same code without a
present commitment to publish or promote their classifications.
