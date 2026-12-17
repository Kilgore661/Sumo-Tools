# Proposal: In-Basho Elo-89 Surprises

## Status

Exploratory producer implemented; public artifact unresolved. This document
proposes the analysis and records the first producer under
`src/analysis/surprises/`. It does not yet specify the form of a public
artifact, its presentation, or its integration with `make_site89`.

The working project name is **Surprises**. The name describes results which
depart from Elo-89 expectations in either direction. It avoids implying that
the measure identifies the highest absolute level of sumo, and unlike “hot
shots” it naturally includes unexpectedly poor performances.

## Question

The proposed analysis asks:

> After approximately five rated fights, who is performing notably or
> exceptionally well or badly in this basho relative to Elo-89's pre-bout
> expectations?

This is not an attempt to estimate a rikishi's hidden “performance rating.” It
does not support a statement such as “fighting like a 2550.” It asks instead
whether the results already observed in the current basho amount to an
unusually large positive or negative departure from the model's expectations.

It is also descriptive rather than predictive. It does not predict the
remaining torikumi, define first- and second-week matchmaking regimes, or
forecast how the rikishi will finish the basho.

## Division scope and publication policy

The primary analytical and publication target is **Makuuchi**. The aim is to
produce interesting Makuuchi numbers rather than to establish in advance that
the same artifact is equally useful throughout the banzuke.

There is no evident reason not to perform the same calculation for **Juryo**,
so the producer should support it on the same terms. Rikishi below Juryo fight
only seven scheduled bouts, spread across the fifteen days. Their cumulative
surprise scores will therefore contain fewer results and may be less varied or
interesting. The usefulness of the analysis in those divisions is uncertain,
but that is not a reason to prohibit the calculation.

Division must therefore be a producer parameter rather than a hard-coded
Makuuchi filter. Code written for Makuuchi should operate comparably for Juryo,
Makushita, Sandanme, Jonidan and Jonokuchi wherever the underlying Elo-89 bout
evidence supports it. Supporting those divisions does not imply that their
outputs will be published.

The present publication expectation is:

- design and assess the prospective artifact for Makuuchi;
- support and inspect Juryo without assuming a separate design is needed; and
- permit lower-division runs, while making no present commitment to publish
  them.

Each division must have its own historical reference distribution. Rikishi
from different divisions must not be pooled merely to enlarge the reference
population.

The historical epoch defaults to **1989/01**, matching Elo-89. It must be a
command-line parameter so an exploratory run can select a later represented
basho without changing code. The producer must reject an epoch absent from the
selected saved Elo-89 run rather than silently substitute another boundary.

## Proposed score

For rikishi \(i\), after \(d\) rated fights, define

\[
S_{i,d}=\sum_{b\leq d}(y_b-p_b),
\]

where:

- \(y_b=1\) for a rated win and \(y_b=0\) for a rated loss; and
- \(p_b\) is Elo-89's win probability for that rikishi immediately before the
  bout.

The score is cumulative actual wins minus cumulative expected wins over the
rated bouts already fought. A positive value means that the rikishi has won
more often than Elo-89 expected; a negative value means that he has won less
often than expected.

This definition is the measure. It is calculated directly from the recorded
pre-bout probabilities and results; it is not defined as a change in rating.

For reconciliation only, Elo-89 updates a rikishi after each rated bout by

\[
\Delta R_b=K_i(y_b-p_b).
\]

Each rikishi's \(K_i\) is fixed from his chii at the start of that basho.
Consequently,

\[
S_{i,d}=\frac{\text{bout-derived Elo-89 change through fight }d}{K_i}.
\]

This identity provides a useful implementation check. The producer should
calculate the score from the bout ledger and may retain the corresponding raw
rating-point change as an audit value, but rating change is not the analytical
metric or intended public value.

## Why raw rating change is not the comparison measure

Elo-89 uses different update speeds:

| Chii level | \(K\) |
|---|---:|
| Yokozuna, Ozeki, Sekiwake or Komusubi | 10 |
| Maegashira | 15 |
| Juryo | 25 |
| Makushita, Sandanme, Jonidan or Jonokuchi | 35 |

Raw rating change therefore does not put all rikishi on the same scale. Two
rikishi can depart from expectation by the same amount but receive different
rating-point changes. For that reason the analysis does not use rating change
as its measure. It sums the model residual \(y-p\) directly, which permits a
like-for-like comparison.

The equivalent division by \(K\) is only a reconciliation of the score with
existing Elo-89 arithmetic. It is not an additional performance model or a
forecast of future opponents.

## Historical reference distributions

The meaning of “notable” and “exceptional” should come from the observed
historical distribution rather than from an invented point threshold.

For every represented historical basho, the producer should calculate
\(S_{i,d}\) cumulatively after each rated fight. Five-fight observations should
be compared with historical five-fight observations, six-fight observations
with historical six-fight observations, and so on. The distribution naturally
changes as more results accumulate, so a single threshold for every fight
count would not be appropriate.

The first investigation should produce distributions and candidate quantiles
without yet declaring final labels. Values such as the upper and lower 10 per
cent for **notable**, and the upper and lower 2.5 per cent for **exceptional**,
are hypotheses to inspect rather than adopted definitions. The analysis should
also report how many labels those choices would generate in a typical basho.
An “exceptional” rule which labels someone routinely would need a different
name or a more demanding threshold.

The producer should calculate a separate distribution for each selected
division and retain division, full chii and \(K\) in its intermediate data.
No first- versus second-week classification is proposed.

## Fight-count coordinate and eligibility

Five rated fights is a candidate starting point, not yet a settled boundary.
The producer calculates all available cumulative fight endpoints so that the
usefulness and stability of fights 1–4 can be inspected, while an eventual
artifact may begin after fight 5.

Completed rated fights, not calendar day, form the common analytical
coordinate. This is usually equivalent to day in Makuuchi and Juryo, but it
does not assume on which days a lower-division rikishi should fight. A
lower-division run can therefore compare every rikishi after exactly five,
six or seven rated fights on the same basis as a sekitori run. Calendar day is
retained as context for the latest contributing bout, not as the grouping key.
Rare lower-division eighth fights fall outside the ordinary seven-fight
programme and are not used as an eighth analytical endpoint.

Only bouts which Elo-89 itself rates contribute to the score. The producer
must not silently treat an excluded fusen or another unrated result as a rated
win or loss. It should retain, for every observation:

- the completed rated-fight number;
- the calendar day of the latest contributing fight;
- actual rated wins and losses;
- expected wins;
- the surprise score;
- raw bout-derived Elo-89 change; and
- enough context to identify absences or other incomplete sequences.

A rikishi contributes to the distribution for fight \(d\) only if he has \(d\)
rated fights in that basho. Absences, excluded fusen and ordinary
lower-division scheduling therefore require no invented observation or
expected result. They merely determine the largest fight-count endpoint
available for that rikishi.

## Rating and normalisation boundaries

The measure includes only changes generated by rated bouts in the selected
basho. Elo-89's pre- and post-basho population adjustments are not evidence of
how well an individual rikishi performed and must not contribute to the score.

In particular, a completed-basho observation is built from the rated bouts in
the ledger, not from a post-basho rating endpoint. A difference between two
saved normalised basho endpoints is not an acceptable substitute.

## Candidate producer outputs

The first producer should favour inspectable analytical data over a premature
public schema. Candidate outputs are:

1. A row-level CSV containing one row per `(basho, fight count, rikishi)` observation
   with actual wins, expected wins, their difference, eligibility context,
   division, chii and applicable \(K\). Raw rating change may be retained as
   an audit field but is not a ranking field.
2. A distribution CSV by fight count for the selected division, containing counts,
   minima, maxima and a useful set of quantiles.
3. A threshold-effects CSV showing the number and share of observations and
   typical per-basho label counts produced by each candidate definition of
   “notable” and “exceptional.”
4. A manifest recording the Elo-89 run, History coverage, calculation rules
   and input hashes.
5. A short generated findings report which exposes unusual cases and data
   limitations rather than selecting a publication design automatically.
6. Responsive HTML charts, loading Plotly from the Plotly CDN, for inspecting
   the distributions, their change by fight count, candidate threshold
   frequency and tail examples. Include a separate companion chart of surprise
   per rated fight, \(S_{i,d}/d\): cumulative surprise can widen while the rate
   of deviation narrows as evidence accumulates. Charts are exploratory
   outputs; the CSVs remain their audit data.

The current candidate interpretation uses combined tails: **notable or
better** lies outside the central 90 per cent, while **exceptional** lies
outside the central 95 per cent. The notable-but-not-exceptional diagnostic
therefore shows the 2.5–5 per cent and 95–97.5 per cent bands. These remain
candidate editorial definitions rather than adopted publication labels.

The precise column contract should be fixed only when implementation begins
and the available Elo-89 ledger and daily provenance have been inspected.

## What an eventual artifact might say

The public wording should remain close to the observable calculation. For
example:

> After seven rated fights, Kintaroyama is 1.4 wins above Elo-89 expectation.
> That is an exceptionally positive result compared with historical
> seven-fight performances.

The score does not mean that Kintaroyama has acquired 1.4 additional wins, is
now intrinsically stronger by a stated amount, or will continue at the same
rate. Nor does a small positive score imply poor sumo: a highly rated rikishi
may win nearly every bout while performing close to an already high
expectation.

The eventual artifact might be a table, chart, annotation or another surface.
That decision is deliberately deferred until the distributions and examples
show what the producer can support.

## Out of scope for the first draft

The first implementation should not:

- calculate a maximum-likelihood performance rating;
- standardise the score by a theoretical variance or introduce a new
  significance statistic;
- predict unannounced torikumi or remaining results;
- divide a basho into assumed matchmaking regimes;
- include population-normalisation adjustments;
- choose final editorial labels before their historical frequency is known;
  or
- commit to a website renderer or interaction design.

These exclusions keep the first investigation grounded in Elo-89's recorded
bout arithmetic and the empirical distribution of past results.

## First analytical pass

The next step is a read-only historical probe which:

1. establishes which saved Elo-89 artifacts provide trustworthy pre-bout
   probabilities, bout deltas and day labels;
2. reconstructs cumulative scores for every available basho and rated-fight
   endpoint;
3. verifies that score totals reconcile with bout-derived rating changes
   divided by each rikishi's fixed basho \(K\);
4. describes the fight-count distributions and available support;
5. describes each parameterised division separately, treating Makuuchi as the
   primary case and checking that Juryo and lower-division runs remain
   mathematically and operationally comparable; and
6. shows the practical effect of several candidate label thresholds.

Only after seeing those results should the project settle the starting fight,
population, threshold definitions and form of the eventual artifact.
