# Handoff on Surprise and absences

## What is in use

Surprise is actual wins minus the sum of the pre-bout Elo-89 win probabilities
for the bouts a rikishi fought. We compare the score with historical results
from January 1989 onward in the same division and after the same number of
rated bouts. Labels start after five rated bouts. In each direction, the most
extreme 5% are notable or better, 2.5% exceptional or better, and 0.5%
astonishing.

Basho Results has an optional 😮 column after prizes. The marks `!`, `!!`
and `!!!` indicate results above expectation, with `?`, `??` and `???` below.
Hover shows the full label, score, percentile and rated-bout count. Sorting
uses the tier first and the score within each tier. The Result note links
to the [methodology](Proposal%20-%20Surprise%20Measurement%20Producer.md).

At a fixed fight count and shared K, the same tiers can be expressed as
cutoffs in bout-only ΔElo. Makuuchi has different K values by rank, so its
displayed ΔElo can rank two records differently from Surprise. The displayed
ΔElo can also include a basho-end adjustment and is rounded for display.

## Examples to keep in view

- **Hokutoriki, January 2006.** His 12–3 at M11e was notably good, about
  3.97 wins above expectation after 15 rated bouts. This was the example
  used to verify that the site was serving the new results bundle.
- **Onosato, November 2026.** His 13–2 at Y1e was +2.13 wins against
  an Elo-89 expectation of 10.87 and landed at the 86.35th percentile for
  Makuuchi after 15 rated bouts. It does not reach the 95th-percentile
  positive cutoff. Separately, exactly 13–2 occurred in 66 of 298 full
  Yokozuna records from 1989/01 through 2026/11. That 22% is a frequency
  by rank, with no adjustment for the opposition.
- **An illustrative 14–0–1.** The current calculation can classify the
  fourteen rated wins even though the full record includes an absence.
  The proposed eligibility rule would leave this cell blank. This is a
  test case for the choice about what the column should report.

## What is still open

The current score describes the bouts actually fought. A withdrawal leaves
the last eligible classification in place. Someone who never appears, or
fights fewer than five rated bouts, gets no label. Elo-89 excludes fusen on
both sides and does not assign a rating adjustment to an absence without a
named opponent.

One option is to classify only rikishi who have missed no bouts by the date
of the displayed results. Under that rule a blank can mean either an ordinary
result or insufficient information to classify it. The Result note would
explain the two meanings. The rule is still a proposal. Before adopting it,
decide how to treat fusen wins and losses, how to detect a missed opportunity
in a live basho below Juryo, and whether to apply the same rule to the
historical sample that sets the cutoffs.

Another option is to measure availability as part of the basho result. The
earlier Elo89a experiment deducted K/2 per non-appearance, equivalent to a
loss against a hypothetical equally rated opponent. It was not adopted.
Recentring spread the effect across the active population, and the study
could not establish what an absence should count for. The old proposal also
described a basho-only availability charge that would leave later ratings
alone. Estimating a likely opponent from scheduling patterns was discussed
and left unbuilt. [Elo89a findings](../../elo_penalties/README.md) ·
[The missing-opponent problem](../../elo_penalties/docs/Excursus%20on%20Penalty%20Transfers.md#the-opponentless-absence-problem) ·
[Absence records and scheduling windows](../../absences/docs/On%20Absences.md)

## What to look at next

Compare the official record, rated-bout count, raw score and label for a few
partial records with and without a displayed label. Include an early
withdrawal, a late withdrawal after a strong start, a complete Yokozuna
non-appearance, examples of fusen on both sides, and a lower-division example.
For each, check what a reader would infer from the current label and from
a blank cell. Keep a few full records near the tier boundaries as controls
for any experiment that recalculates the reference distributions.

The separate research backlog now records the proposed wins-by-rank artifact.
It would show the frequency of exactly n official wins at rank x by era,
with sample sizes and separate figures for full records and records with
absences, including complete non-appearances.
[Research TBD](../../../../docs/Research%20TBD.md)
