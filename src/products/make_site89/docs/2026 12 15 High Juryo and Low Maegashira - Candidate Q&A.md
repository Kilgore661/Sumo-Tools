# High Juryo and Low Maegashira: Candidate Q&A

15 December 2026

## Status and purpose

This note preserves two pieces of unfinished work:

1. usable prose prompted by a reader question about P89 placing J1 above some
   low-Maegashira ranks; and
2. a proposal for a reader-led questions-and-investigations layer linking the
   public narrative, the Technical Account, research artifacts and Markdown
   lab notes.

It is a holding document, not an adopted public page or a completed research
finding. The current narrative should use the fitted ordering as an opportunity
to explore what ratings and banzuke positions say, not minimise it as a defect
or revive older attempts to explain away an "M12 problem".

## Candidate reader question

> I note your acceptance of initial values even though they are
> counterintuitive. Does this mean the issue is still observable after 37 years
> of results?

This is a reasonable question, but it joins two different objects:

- P89 is a fitted map of entrant initial ratings by chii; and
- the November 2026 tables contain individual ratings after each rikishi's own
  sequence of results.

Thirty-seven years of replay do not give every active rikishi thirty-seven
years of evidence. New rikishi continue to enter, and their results then move
their ratings away from the entrant value. A current overlap between low
Makuuchi and high Juryo therefore does not by itself show that the P89 boundary
ordering has persisted. That would require a cohort or counterfactual study of
how dependence on the entrant prior changes with accumulated bouts.

## What the November 2026 tables show

The fitted P89 values are strictly decreasing within the represented
Maegashira ranks and separately within Juryo. The conspicuous feature is the
division boundary: J1 is below M14 but above M15--M18. This is described in
[Appendix B](../../../validation/elo89-expert-account-2/Appendix%20B%20-%20The%20Elo-89%20Entrant%20Prior.md#the-makuuchi--juryo-boundary).

Do not describe the November 2026 individual ratings as monotonic in banzuke
order. They are not. The useful observation is instead about overlap between
the divisions. Daiseizan, at M17e, is the lowest-rated Makuuchi rikishi at
2190. Ten Juryo rikishi have a higher rating, so he would be eleventh among the
current Juryo field if it were ordered by Elo-89 alone. The source table is
[`2026-11.csv`](../../../../files/output/analysis/site89_bundle/site/sumo-history/basho-results/data/by-basho/2026-11.csv).

Against Daiseizan's 2190, the ten higher-rated Juryo rikishi are:

| Rikishi | Rating | Difference | Elo-implied win chance against Daiseizan |
|---|---:|---:|---:|
| Wakatakakage | 2607 | +417 | 91.7% |
| Wakanosho | 2327 | +137 | 68.8% |
| Tobizaru | 2325 | +135 | 68.5% |
| Chiyoshoma | 2265 | +75 | 60.6% |
| Kazekeno | 2261 | +71 | 60.1% |
| Nabatame | 2242 | +52 | 57.4% |
| Onokatsu | 2212 | +22 | 53.2% |
| Enho | 2208 | +18 | 52.6% |
| Shodai | 2204 | +14 | 52.0% |
| Asahifuji | 2193 | +3 | 50.4% |

The probabilities use Elo-89's base-ten curve with \(q=400\). They show why a
rating inversion and an important practical difference are not the same thing.
A difference of 1, 10, 20, 50 or 100 points implies respectively about 50.1%,
51.4%, 52.9%, 57.1% or 64.0% for the higher-rated rikishi. Elo-89 does not
attach a standard error to an individual rating, so these are effect sizes, not
tests of statistical significance. "Within experimental error" should not be
used unless an uncertainty procedure has first been defined.

## Preliminary interpretation

The biographies make the overlap interesting rather than self-evidently
wrong. Some highly rated Juryo rikishi recently competed in Makuuchi or much
higher and retain evidence from those bouts. Others have recently performed
strongly in Juryo. This is better described as carried performance evidence
than as "Makuuchi mass".

The very small comparisons are not strong examples. Asahifuji is three points
above Daiseizan; Shodai, Enho and Onokatsu are only 14, 18 and 22 points above
him. Wakanosho, Kazekeno and Nabatame are more informative cases because their
differences are larger and their histories raise different questions about
recent form, promotion timing and the relationship between institutional rank
and estimated strength. Wakatakakage is a particularly large difference, but
his long high-division history means that he answers a different question from
"what rating is typical of J5?"

These biographical interpretations were developed as working observations and
must be checked against the banzuke and bout history before publication. They
are possible explanations of individual cases, not an established explanation
of the fitted P89 boundary ordering.

## Questions worth retaining

### Does promotion congestion create genuine cross-boundary inversions?

A high-Juryo rikishi might be stronger than a low-Makuuchi rikishi because
promotion also depends on timing, vacancies and records. A poor performance
when places are available and a strong performance when competition is stiff
could leave banzuke position lagging estimated ability. The November cases
considered informally did not supply a clean example of that precise mechanism.
It remains a viable hypothesis, not a conclusion.

### How large must an unexpected difference be before it is noteworthy?

No threshold follows from the sign of the difference alone. A useful account
should distinguish:

- direction: which rikishi is rated higher;
- practical size: the win-probability difference implied by \(q=400\);
- uncertainty: how stable the comparison is across bouts, basho, samples or
  reasonable model variants; and
- persistence: whether the ordering remains after further results.

A future convention might call 10--20 points negligible for exposition, about
50 noticeable and 100 or more substantial. Those would be declared practical
conventions, not significance thresholds. A defensible uncertainty claim would
need bootstrap intervals, predictive comparison, sensitivity analysis or
another explicit procedure.

### What does "typical low Maegashira" mean?

Daiseizan is useful for showing that the two divisions overlap, but he is one
current wrestler, the lowest-rated member of Makuuchi, and came out of the
basho 3--12. He must not silently become the definition of typical low
Maegashira.

P89 currently uses a historical fitted mean of replayed basho-start ratings by
literal chii. A contemporary descriptive alternative might be the median
basho-start rating of wrestlers occupying the bottom one or two Makuuchi pairs
over a declared recent window, accompanied by its distribution. A
boundary-relative definition would avoid treating historically variable labels
such as M17 or M18 as identical structural positions. Any definition must be
chosen before inspecting whether it reduces the apparent discontinuity.

## Existing evidence and missing research

The existing P89 rank-pair consistency output is relevant context but does not
answer whether entrant priors remain visible in mature individual ratings. Its
exploratory aggregation contains 2,414 Makuuchi--Juryo bouts across 57 rank
pairs. It reports an aggregate observed-versus-P89 signed gap of about 1.68
percentage points and a mean absolute pair-level gap of about 10.01 percentage
points. The aggregate result is not evidence that every boundary pair is well
represented or well calibrated. [Exploratory aggregation](../../../../files/output/analysis/p89_rank_pair_consistency/exploratory-november-2026/aggregated_groups.csv)

No systematic study has yet been identified for the question in this note.
Possible research would include:

- following entrant cohorts by bouts since initialisation and measuring how
  sensitivity to P89 changes after 15, 30, 60 and more bouts;
- replaying matched histories under alternative entrant maps and comparing the
  resulting current ratings;
- measuring Makuuchi--Juryo overlap across basho rather than selecting one
  boundary wrestler;
- testing promotion congestion using declared vacancy and promotion-pressure
  measures; and
- reporting distributions for contemporary boundary-relative positions.

Research need not manufacture a firm conclusion. A useful linked artifact can
say what was tried, what was ruled out, what was suggested and what remains
unresolved.

## Candidate public answer

> No. The presence of highly rated Juryo rikishi today does not by itself show
> that the entrant initial values remain influential after 37 years. Current
> ratings incorporate each rikishi's own results, while banzuke positions also
> reflect timing, vacancies and recent records. The November table nevertheless
> raises a useful empirical question: how much overlap normally exists between
> the bottom of Makuuchi and the top of Juryo, and how well does Elo-89 predict
> their actual cross-division results? That has not yet been studied here as a
> persistence question.

This is draft prose. It should remain open to revision after the biographical
claims are checked and any systematic investigation is completed.

## Proposed questions-and-investigations layer

A reader-led Q&A could preserve questions like this without forcing them into
the linear Technical Account or presenting every question as a defect to be
resolved. A less defensive public title would be **Questions the Ratings Raise**
or **Questions and Investigations**, rather than **FAQ** or **Objections**.

The proposed relationship is:

```text
Public narrative
├── Technical Account: what Elo-89 is and what has been established
└── Questions and Investigations: what a thoughtful reader may ask
    ├── direct link to the relevant Technical Account definition
    ├── linked research artifact, when one exists
    └── Markdown lab notes and reproducibility material
```

The Q&A would be a routing and editorial-synthesis layer, not a new model
authority. The Technical Account would continue to own the model definition;
research artifacts would own empirical claims; and lab notes would own the
detailed record of what was tried.

A question entry could contain:

1. the reader's question;
2. why the published result reasonably prompts it;
3. a short current answer, including "not yet known";
4. what can presently be observed;
5. what has been investigated and links to the research;
6. what remains open;
7. sources; and
8. a status, model version and review date.

Possible statuses include **answered by the model definition**,
**investigated**, **investigated but inconclusive**, **plausible but untested**,
**open**, and **superseded**.

## TBD

- Decide whether to create a public **Questions the Ratings Raise** or
  **Questions and Investigations** artifact.
- Decide where it belongs in the menu and reading sequence. It should sit
  alongside the Technical Account as a reader-led route, not underneath lab
  notes.
- Decide whether its maintained source is public HTML, Markdown rendered by the
  site build, or another artifact type.
- Define the authority and duplication rules: Q&A entries should summarise and
  link, not silently replace technical definitions or research findings.
- Define statuses, model-version metadata and review ownership.
- Decide whether the high-Juryo/low-Maegashira question should be the first
  entry or remain a worked prototype.
- Verify every biographical statement in the preliminary interpretation before
  public use.
- Choose and declare the meaning of "typical low Maegashira" before using it in
  this comparison.
- Decide whether the persistence question merits a dedicated research artifact;
  if so, specify it separately rather than treating the November snapshot as a
  result.
- Link any eventual research artifact both from the Q&A entry and from the
  Research overview, with its Markdown lab notes available as provenance.

