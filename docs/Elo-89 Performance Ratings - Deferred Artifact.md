# Elo-89 Performance Ratings — Deferred Artifact

## Decision

Elo-89 does not currently publish a performance-rating artifact. Performance
ratings are mathematically well-defined, but over the short periods for which
phrases such as “fighting like a 2550” would be most interesting, the estimates
are likely to be too imprecise for the headline number to carry its apparent
meaning.

This note records the idea, its mathematical basis and the reason for not
currently pursuing it. The idea may be reconsidered if we identify:

- a time window that provides a useful balance between relevance and precision;
- an honest and intelligible presentation of uncertainty;
- a substantive question answered better by performance rating than by actual
  wins, expected wins or ordinary Elo-89 rating changes; and
- evidence from simulation that apparently notable performance ratings are not
  merely routine consequences of examining many short runs.

## What does “playing like a 2700” mean?

In chess, we sometimes hear a commentator say, for example, “Blofeld is playing
like a 2700.” When used precisely, this does not merely mean that Blofeld is
playing very well.

It refers to a **performance rating**: the fixed rating under which the player’s
observed results against the given opposition would be most likely.

Suppose competitor \(r\) has \(n\) contests against opponents whose ratings are

\[
E_1,E_2,\ldots,E_n.
\]

Let

\[
y_j=
\begin{cases}
1,&\text{if }r\text{ wins contest }j,\\
0,&\text{if }r\text{ loses contest }j,
\end{cases}
\]

and let

\[
W=\sum_{j=1}^{n}y_j
\]

be the total number of wins.

Under an Elo model with scale parameter \(q\), the probability that \(r\), with
rating \(E_r\), beats opponent \(j\) is

\[
p_{r,j}(E_r)
=
\frac{1}{1+10^{(E_j-E_r)/q}}.
\]

The likelihood of the observed results is

\[
L(E_r)
=
\prod_{j=1}^{n}
p_{r,j}(E_r)^{y_j}
\left[1-p_{r,j}(E_r)\right]^{1-y_j}.
\]

The maximum-likelihood performance rating \(\widehat E_r\) is the value of
\(E_r\) that maximises this likelihood. Equivalently, it is the solution of

\[
\boxed{
\sum_{j=1}^{n}
\frac{1}{1+10^{(E_j-\widehat E_r)/q}}
=
W.
}
\]

At the estimated performance rating, the model’s total expected wins equal the
observed number of wins.

For Elo-89, \(q=400\), so the equation becomes

\[
\sum_{j=1}^{n}
\frac{1}{1+10^{(E_j-\widehat E_r)/400}}
=
W.
\]

Except in special cases, this equation must be solved numerically.

## What information determines the estimate?

The performance rating depends on:

- the total number of wins;
- the number of contests; and
- the ratings of all the opponents.

Given the same set of opponent ratings, it does not depend on which particular
opponents were beaten.

For example, suppose a rikishi faces the same ten opponents and wins five
times. His estimated performance rating is the same whether he beats the five
strongest opponents or the five weakest. The strength of the complete schedule
affects the estimate, but the assignment of the five wins within that schedule
does not.

This is a consequence of the logistic Elo probability model. Conditional on
the opponent ratings, the total number of wins is a sufficient statistic for
the fixed performance rating.

That property may initially seem surprising because sequential Elo updates
behave differently. An upset against a highly rated opponent produces a larger
immediate rating change than an expected win against a weak opponent. A
performance rating and a sequence of Elo updates answer different questions.

## A performance rating is not a new rating

Suppose Blofeld has a published rating of 2500 but produces a surprising run of
results against strong opponents. His maximum-likelihood performance rating for
that run might be 2700.

This does not mean:

- that his underlying ability was certainly 2700;
- that his published rating should immediately become 2700;
- that his rating is likely to become 2700 soon; or
- that Elo has discovered his “true” rating.

It means only that, among the possible fixed ratings considered by the model,
2700 makes that particular collection of results most likely.

A 2500-rated competitor can produce a run of results characteristic of a
higher-rated competitor. The results provide evidence and would cause his
ordinary Elo rating to increase, but the updated rating combines the previous
assessment with the new evidence. There is no reason for the updated rating to
equal the performance rating calculated from the recent results alone.

A precise statement would therefore be:

> Blofeld’s recent results have a maximum-likelihood performance rating of 2700
> under the Elo model.

This is already more limited than the informal statement that he “is playing at
a 2700 level.”

## The point estimate conceals uncertainty

A performance rating is only a point estimate. It identifies the maximum of the
likelihood but does not show how broad the range of reasonably compatible
ratings may be.

The approximate standard error of the maximum-likelihood estimate is

\[
\boxed{
\operatorname{SE}(\widehat E_r)
=
\frac{q}{\ln 10}
\left[
\sum_{j=1}^{n}
p_{r,j}(1-p_{r,j})
\right]^{-1/2}.
}
\]

Here the probabilities are evaluated at \(\widehat E_r\).

The information supplied by a bout depends on \(p(1-p)\). This quantity is
largest when \(p=0.5\), so a relatively even contest is more informative about
the competitor’s rating than a highly one-sided contest.

Since

\[
p(1-p)\leq\frac14,
\]

the standard error cannot be smaller than

\[
\boxed{
\operatorname{SE}(\widehat E_r)
\geq
\frac{2q}{\ln 10\sqrt n}.
}
\]

For Elo-89, where \(q=400\),

\[
\boxed{
\operatorname{SE}(\widehat E_r)
\geq
\frac{347.4}{\sqrt n}.
}
\]

This is a best-case lower bound. Equality requires every contest to be
estimated as an even match. Actual schedules will generally produce a larger
standard error.

## Interpreting the uncertainty

Under the usual normal approximation, one standard error on either side of the
estimate gives an interval with approximately 68% coverage:

\[
\widehat E_r\pm\operatorname{SE}(\widehat E_r).
\]

An approximate 95% confidence interval is

\[
\widehat E_r
\pm
1.96\operatorname{SE}(\widehat E_r),
\]

often rounded to

\[
\widehat E_r\pm2\operatorname{SE}(\widehat E_r).
\]

Consequently, if Blofeld’s estimated performance rating is 2700 and the
half-width of his approximate 95% confidence interval is 150, the statistically
fuller statement is:

> Blofeld’s recent results give a maximum-likelihood performance rating of
> 2700, with an approximate 95% confidence interval from 2550 to 2850.

Less formally, this could be written as

\[
2700\pm150,
\]

provided it is made clear that 150 is the half-width of an approximate 95%
confidence interval, not one standard error.

Once the uncertainty is stated, “playing like a 2700” may no longer sound
particularly informative. The point estimate marks the most likely point within
a broad range of performance levels compatible with the results. It does not establish that
the competitor’s performance was close to 2700 in the ordinary sense of
“close.”

A frequentist 95% confidence interval does not strictly mean that there is a
95% probability that the true rating lies within the particular interval
calculated. It means that the method used to construct the intervals would
contain the fixed rating in 95% of repeated comparable samples.

For small samples, the likelihood may also be noticeably asymmetric. A real
implementation should therefore prefer profile-likelihood intervals to a
simple symmetric interval based on \(1.96\) standard errors. The standard-error
calculation remains useful for showing the fundamental amount of information
available.

## The limit imposed by a sumo basho

A makuuchi rikishi normally has at most 15 regulation bouts in a basho. Even if
all 15 bouts were maximally informative,

\[
\operatorname{SE}(\widehat E_r)
\geq
\frac{347.4}{\sqrt{15}}
\approx89.7.
\]

The narrowest approximate 95% confidence interval would therefore have a
half-width of

\[
1.96\times89.7\approx176.
\]

Suppose Kintaroyama completes a basho with an estimated Elo-89 performance
rating of 2550. Even under the most favourable possible conditions, the
corresponding approximate 95% confidence interval would be no narrower than

\[
2550\pm176,
\]

or approximately

\[
2374\text{ to }2726.
\]

Actual matchups would ordinarily make it wider.

The statement

> Kintaroyama is fighting like a 2550.

sounds like a reasonably precise assessment. The fuller statement

> Kintaroyama’s results have an estimated performance rating of 2550, with an
> approximate 95% confidence interval no narrower than 2374 to 2726.

has a substantially different force. The attractive headline number conceals
how little information 15 binary outcomes can supply.

The best possible precision for some illustrative sample sizes is:

| Bouts | Minimum SE | Minimum approximate 95% half-width |
| ---: | ---: | ---: |
| 5 | 155 | 304 |
| 10 | 110 | 215 |
| 15 | 90 | 176 |
| 30 | 63 | 124 |
| 60 | 45 | 88 |
| 90 | 37 | 72 |

These are optimistic lower bounds, not typical values.

An approximate 95% confidence interval with a half-width of only 10 Elo-89
points would require, even under maximally informative conditions,

\[
n
\geq
\left(
\frac{1.96\times347.4}{10}
\right)^2
\approx4{,}637
\]

independent bouts. A short run cannot support the apparent precision created by
quoting a performance rating as a bare integer.

## Longer windows create a different problem

Using more bouts reduces the statistical uncertainty, but introduces a
different difficulty.

A performance rating treats the competitor as having one fixed performance
level throughout the selected period. That may be a reasonable approximation
over a short window. It becomes less plausible as the window grows.

A rikishi’s ability and circumstances can change because of:

- improvement or decline;
- injury and recovery;
- changes in rank and opposition;
- absence from competition;
- ageing; and
- ordinary variation in physical condition.

This creates a trade-off:

- a short window is relevant to current form but produces a very imprecise
  estimate; and
- a long window produces a more precise estimate but may average over genuine
  changes in performance.

It is not yet clear that there is a window long enough to produce a useful
performance estimate while remaining short enough for “currently fighting
like” to be an honest description.

## Extreme records

If the rikishi loses every bout, the unregularised maximum-likelihood
performance rating tends towards \(-\infty\). If he wins every bout, it tends
towards \(+\infty\).

This is a technical problem rather than the main objection to the artifact. It
could be handled through open-ended bounds, bias-reduced estimation or a prior.
Any such choice would need to be documented because it would modify the pure
maximum-likelihood interpretation.

## What an exploratory artifact could show

A cumulative research artifact for Days 5 through 15 could show:

- the rikishi’s record;
- the opponents’ pre-bout Elo-89 ratings;
- the maximum-likelihood performance rating;
- its confidence interval;
- the rikishi’s basho-start Elo-89 rating;
- actual wins;
- wins expected from the basho-start rating; and
- the difference between actual and expected wins.

Such an artifact might be useful for research. It could show the estimate
changing as results accumulate and the uncertainty generally narrowing. It
should not be published merely because “fighting like a 2550” makes an
appealing headline.

The comparison between actual and expected wins may ultimately answer the
underlying question more directly. For example:

> Kintaroyama won 10 bouts against opposition for which his basho-start Elo-89
> rating predicted 7.2 wins.

That statement exposes both the result and the expectation without converting
a noisy short-run discrepancy into an apparently precise new rating.

Until the conditions for reconsideration are met, the important conclusion is
not that a rikishi can be described as “fighting like a 2550.” It is that the
uncertainty hidden by that phrase is too large for the point estimate to carry
its apparent precision.
