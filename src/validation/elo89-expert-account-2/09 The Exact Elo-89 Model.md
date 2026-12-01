# 9. The Exact Elo-89 Model

Elo-89 has two parts. The first is a particular instance of an Elo-like
calculation. Given a table of starting ratings, it works through the bout
record and produces a rating history. The second is a particular choice of
starting ratings, **P89**, which I obtained by going through the same
fitting history repeatedly. To explain how that worked, I’ll start with
what happens on one pass.

## Inputs and time domain

The production replay starts in January 1989 and runs through the latest
basho in the supplied banzuke and bout records, which may still be in
progress. That endpoint comes from the replay input. The date through which
P89 was fitted is a separate choice about what evidence to use in making
the table. The [Research and Implementation Guide](Appendix%20-%20Research%20and%20Implementation%20Guide.md#production-and-publication-artifacts)
explains how to identify the inputs used for a particular release.

## From one bout to the next

Suppose two rikishi, A and B, have ratings \(R_A\) and \(R_B\) just before
they meet. Elo-89 uses the base-ten Elo curve with a scale of 400 points.
The probability it assigns to A winning is

\[
p_A=\frac{1}{1+10^{(R_B-R_A)/400}},
\qquad p_B=1-p_A.
\]

Give A a score \(s_A\) of 1 for a win and 0 for a loss. The difference
\(s_A-p_A\) is how far the result departed from the model’s expectation.
Both ratings are updated from the same pre-bout state:

\[
R_A'=R_A+K_A(s_A-p_A),
\qquad
R_B'=R_B-K_B(s_A-p_A).
\]

Each rikishi’s \(K\) comes from his chii on that basho’s banzuke and stays
fixed for that basho.

| Chii level | \(K\) |
| --- | ---: |
| Yokozuna, Ozeki, Sekiwake or Komusubi | 10 |
| Maegashira | 15 |
| Juryo | 25 |
| Makushita, Sandanme, Jonidan or Jonokuchi | 35 |

When the two \(K\) values differ, the winner can gain a different number of
points from the number the loser gives up. The change in the pair’s total
is \((K_A-K_B)(s_A-p_A)\).

The calculation uses paired wins and losses, including those for which no
kimarite was recorded. A paired fusen (FS/FP) is excluded, as are other
outcome combinations. In production, an otherwise eligible bout involving
a rikishi absent from the basho banzuke stops the replay, as does a rikishi
appearing twice in the same day’s rated bouts. With disjoint participants,
the order of bouts within a day makes no difference.

## From one basho to the next

To run the production calculation, begin with the banzuke and a table that
gives a starting value for each represented chii. Every rikishi on the
banzuke is active for that basho, even if he never fights. Bring forward
each rikishi’s stored rating if he has one. If he is unrated, give him the
table value for his current chii. The replay stops if that entry is
missing. A rikishi who leaves the banzuke keeps his stored rating unchanged
while he is away and brings it back with him if he returns.

The mean of the first active population after its ratings have been assigned
becomes the target \(\mu_*\) for the whole replay. At the start of every basho,
once the active ratings have been assembled, calculate their mean
\(\bar R_{\mathrm{active}}\) and add the difference from the target to
every active rating:

\[
R_i \leftarrow R_i + \bigl(\mu_*-\bar R_{\mathrm{active}}\bigr).
\]

At the first basho, this changes nothing. At subsequent basho, it brings the
pool back to the target after arrivals and departures. Because everyone
active receives the same adjustment, their rating gaps stay the same at
that moment. The adjusted values are the basho-start ratings.

Now work through the days in order. Each rated bout starts with the ratings
left by earlier bouts. Record the forecast and pre-bout ratings before
applying the result, then record the post-bout ratings. The day-end state
follows that day’s updates. At the end of the basho, restore the mean once
more using the mean of the active ratings after the bouts. This accounts
for any net movement caused by unequal \(K\) values and gives the normalised
basho-end state to carry forward. The last day-end rating can therefore
differ from the normalised basho-end rating. A banzuke member with no
eligible result receives the common shifts alone.

Repeat this for each basho in the supplied record. That gives us **one
rating history for one choice of starting table**. We can now ask how to
choose the table in the first place.

## From one pass through history to the next

Here is the idea behind P89. Suppose I give everyone the same starting
rating and run through the record. By the time a rikishi appears at
Maegashira 1 East, he may already have fought a great many bouts. His rating
at the start of that basho reflects those earlier results. If I collect
the start ratings from **every** appearance at Maegashira 1 East, their
average gives me a candidate starting value for that chii. The same
reasoning applies to the other chii. Once I have a new table, I can go back
to January 1989 and see what happens if I start again.

In the actual fit, the first table gives every literal chii a value of
1517. A literal chii keeps its side, any numbered sanyaku position and any
annotation. A fitting pass uses the same probability curve, divisional
\(K\) and paired win/loss rule described above. It uses an earlier
population policy. When a rikishi leaves the banzuke, the fitting replay
adjusts the remaining ratings to restore the mean they shared with the
departing rikishi just before his departure, then discards his stored value.
If he returns, he starts again from the candidate table. The fitting
replay has no production start and end shifts.

At the end of each pass, average the basho-start ratings at each literal
chii. Then bring the **unweighted mean of the table** back to 1517,
allocating the correction across chii in proportion to how often each
appeared. That gives the table for the next pass. This adjustment acts on
the candidate table between passes. The production adjustment acts on the
active rikishi within a pass.

The fitted record ends at September 2026. I selected the candidate
produced by iteration 20, where the fit stopped under an 8.5-point
tolerance. Continuing much further made sparse entries more extreme and
worsened the tested forecasts. I then pooled the fitted literal values by
banzuke appearance count, combining east and west, dropping annotations,
and pooling numbered positions within each of Yokozuna, Ozeki, Sekiwake
and Komusubi. Other ranks keep their number. The resulting paired table
is P89. [Appendix B](Appendix%20B%20-%20The%20Elo-89%20Entrant%20Prior.md)
gives the fitting and selection details.

**Repeated passes are how I obtained the starting values. One chronological
pass with those values is how I obtain the published rating history.**
P89 stays fixed during that pass. Because it was fitted using results
through September 2026, its starting values within that period reflect
evidence that would not yet have been available at the time.

## A parallel in chess

Árpád Elo used successive approximations to estimate individual chess
players’ ratings for the first International Rating List. In my
calculation, the values revised from one pass to the next belong to
*chii*. I wanted to know what a place on the banzuke means when we read it
against the bout record. That led me to estimate a starting value for the
rank itself, using the ratings of the rikishi who occupied it. An
alternative would be to estimate initial ratings for individual rikishi
from their results and use those estimates to study chii separately. I
think that is worth exploring, and I have yet to try it.
[Elo, *The Rating of Chessplayers, Past and Present*, §3.41](https://gwern.net/doc/statistics/order/comparison/1978-elo-theratingofchessplayerspastandpresent.pdf#page=60)
and [§4.25](https://gwern.net/doc/statistics/order/comparison/1978-elo-theratingofchessplayerspastandpresent.pdf#page=78).
