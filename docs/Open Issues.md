# Open Issues

## Purpose and status

This is a deliberately after-the-fact bucket for significant project-wide TBD
items that are not recorded adequately elsewhere.

Sumo-Tools grew through several investigations, infrastructure projects,
analyses and publication efforts. Their outstanding work is consequently
distributed across component-specific requirements, open-questions notes,
next-steps documents, deferred-design records and working plans. This document
does not yet reconcile, prioritise or supersede those records. It exists so
that newly recognised cross-project liabilities have somewhere durable to go
instead of remaining only in a conversation or being forced into the backlog
of whichever component happened to expose them.

A separate exercise must audit all existing TBD and open-issues documents,
deduplicate their contents, establish their authority and dependencies, and put
the remaining work into an intelligible order. That exercise should identify
which matters actually require resolution before the project can be considered
done and which are optional improvements. Until then, this document is a
capture bucket, not a roadmap or completion checklist.

## Inclusion rule

Add an item here when all of the following are true:

- it is significant to the project as a whole or crosses component boundaries;
- it is not already recorded adequately in an authoritative component document;
- losing track of it could compromise source data, shared domain semantics,
  multiple analyses or published claims; and
- resolving it now would distract from the active piece of work.

Component-local defects and ordinary feature ideas should remain with their
component. When an existing authoritative record already owns an issue, this
document should link to it rather than create a competing specification.

## Unordered captured items

### Artifact epochs and pre-1989 result coverage

The Sumo '89 site-data producer currently requires a History beginning at
`1989/01` and passes that same History to rating-dependent and
model-independent artifacts.  The restriction is required by Elo-89, but it is
not automatically appropriate for descriptive artifacts which can consume the
complete banzuke History beginning at `1958/01`.  Each published artifact must
declare the History epoch required by its meaning instead of inheriting the
rating model's epoch accidentally.

First Chii Appearance exposed the problem.  Its producer reports the first
represented bout involving a rikishi assigned each exact chii; it does not
report the first appearance of that chii on a banzuke.  Although its chart uses
`1958/01` as the base for encoding month values, Sumo '89 supplies only the
post-1988 History, so the base date does not extend its coverage.  The resulting
single-series chart cannot answer the intended question about incomplete
pre-1989 results and has been excluded from the Sumo '89 navigation.

A replacement should use the full History from `1958/01` and publish two dates
for every exact chii:

- its first appearance on a represented banzuke; and
- its first represented bout appearance, if any.

The difference is an observation lag which can reveal the historical results
coverage boundary.  It is not by itself proof of missing source data because a
rikishi occupying a chii may legitimately have had no bout.  The replacement
must retain that distinction, represent a missing bout date explicitly, and
state that `1958/01` is the left boundary of the available banzuke History
rather than necessarily the historical invention date of a chii.

The wider review must classify the remaining public and research artifacts as
rating-dependent, result-dependent, banzuke-dependent or mixed, and record
their History inputs and epochs in bundle provenance.  It must also ask whether
an epoch boundary has a material effect on the question answered, rather than
assuming that every artifact capable of using the 1958 History must do so.
Finish Chances by Wins, Win Probability by Ranks and Rating Changes consistently
use the post-1988 record or Elo-89.  Rolling Wins-Based Ranking uses only recent
backward-looking windows, so the History epoch is immaterial while those
windows remain well inside the represented period.  These artifacts may remain
published with their periods and dependencies stated.  Division Persistence
could be extended to the 1958 banzuke record, but that possibility alone does
not establish that its present epoch materially misrepresents its result; the
effect and the intended historical question should be assessed before its
publication policy is changed.

The YokYDJ and Ozeki32 promotion artifacts present a separate provenance issue.
Their prose cites calculated figures and conclusions, but those published
claims are not yet tied to an identified reproducible run recording the input
History, observation period, population, code revision and saved outputs.  Do
not infer their epochs from nearby current code or from the periods used by
other artifacts.  Establish the provenance of the cited results before revising
their claims or deciding whether either promotion artifact has an epoch issue.

### Resolved: `Date` and `IntDate` were not interoperable History keys

The live parser formerly populated History with an `IntDate` subclass while
newer infrastructure constructed the canonical `Date`. Dataclass equality
requires the same concrete class, so equivalent basho dates did not work as
the same dictionary key. This was exposed by the live-store-first Sumo '89
build.

The parser migration is now complete: integer inputs go through
`Date.from_ints`, parser and tracker publication use canonical `Date` keys,
and `IntDate` has been removed. The temporary string-based lookups in the
Sumo '89 publishers have also been removed. Parser and tracker tests assert
that published keys have the exact canonical type. Existing History ZIPs are
already deserialised as canonical dates; rebuilding them from the parser keeps
the persisted artifacts aligned with the live-store path.

### Mae-zumo presence, banzuke membership and result coverage

The parser intentionally excludes `Mz` because mae-zumo is not a formal
banzuke rank. Source banzuke and results pages may nevertheless contain `Mz`
entries and bouts, so absence from the project's parsed banzuke is not
equivalent to absence from basho activity. This ambiguity may affect parsing,
population inference, ratings, completeness checks and public products.

The history of the decision, interim terminology and required source-to-
product audit are recorded in
[`Mae-zumo (Mz) Data Semantics and Audit.md`](Mae-zumo%20(Mz)%20Data%20Semantics%20and%20Audit.md).

### Historical sub-sekitori bout-count invariant

The project contains several assumptions that rikishi below Juryo have a
normal maximum or expected total of seven bouts per basho. That is not valid
throughout the represented History. Makushita and lower divisions normally
fought eight bouts from March 1953 through May 1960; the seven-bout system began
in July 1960. Exceptional eighth bouts can also occur in the seven-bout era.

The raw daily-results parser does not appear to reject an eighth bout: it parses
the represented bout rows across all fifteen days without imposing a
per-rikishi quota. The invalid invariant does, however, occur in later code,
including absence inference, support denominators and result-display helpers.
There may be further occurrences in acquisition checks, legacy code, generated
artifacts, documentation or code paths not yet inspected.

This is broader than the construction of a ratings model. The acquisition and
representation of historical data support multiple analyses and products, so
the invariant must eventually be audited and corrected everywhere it affects
meaning. The repair must distinguish at least:

- the normal eight-bout era through May 1960;
- the normal seven-bout era from July 1960;
- exceptional eighth bouts in the seven-bout era;
- scheduled rest days represented by `hoshi_yasumi`;
- kyujo and fusen; and
- absence of detailed source results.

The audit should begin at source acquisition and parsing, then follow the data
through persistence, validation, analysis and publication. It should not assume
that a hard-coded seven is harmless merely because its current caller normally
selects post-1988 data. Tests and documentation should state the date-sensitive
domain rule explicitly wherever a bout-count expectation is genuinely needed.

### Missing kimarite is not a missing bout result

Some code excludes a `BoutResult` when its `decision` is `"blank"`, commonly by
grouping `"blank"` with `"fusen"`. This is wrong when `"blank"` means only that
the source has no recorded kimarite. If the paired outcomes are `W/L`, the
winner and loser are known and the bout is a valid observed result for ratings,
probability, bout counts and other result-based analysis.

The daily-results parser currently creates `decision="blank"` when the
kimarite cell is empty while still constructing the `BoutResult` from valid
outcomes. The newer clean-Elo and prediction work explicitly preserves and
tests this interpretation. Several other paths still exclude such bouts,
including legacy Equelo simulation and diagnostics, Equelo population-policy
replays, probability builders and empirical matchups, rising-rikishi analysis,
and an Expt2 delta diagnostic. Some documentation also describes `"blank"` as
a non-fought or non-rating event, contradicting the parser and the newer
contracts.

This issue must eventually be traced from parsing through every consumer. The
repair should establish one shared semantic distinction between:

- a known `W/L` result with an unavailable kimarite;
- a recorded fusen result;
- a draw or other represented non-standard outcome;
- a scheduled bout without a recorded outcome; and
- a genuinely absent bout record.

The audit must cover code, tests, diagnostics, generated statistics and prose.
Correcting only the principal ratings simulator would leave other published or
analytical bout populations inconsistent.

This defect also affects the canonical `P1` entrant prior used by Elo-89, even
though the Elo-89 production replay itself already rates binary `W/L` outcomes
without requiring a kimarite. The required `P1` correction, controlled
regeneration, predictive comparison, adoption procedure and `_boot89.ps1`
boundary are recorded in
[`Elo-89 P1 Missing-Kimarite Repair.md`](Elo-89%20P1%20Missing-Kimarite%20Repair.md).

### Analysis-dependent documentation

The experts' accounts, other project documentation and published HTML contain
charts, tables, statistics, examples and incidental factual claims whose truth
depends on project data, analytical methods or both. A claim such as the number
of yokozuna in a period may look like ordinary prose while still being a
derived result. It can become stale when the represented History changes, but
also when rank parsing, population rules, aggregation, weighting, eligibility
rules, parameters, policy choices or other algorithms change.

The project must identify these analysis-dependent documentary elements and
replace manually maintained results with a deterministic documentation-build
mechanism. That mechanism should be driven by persisted, identified inputs,
versioned algorithms, explicit parameters and recorded policy choices. It must
cover prose values and examples as well as conspicuous tables and charts, and
it should support the experts' accounts, project documentation and public HTML
rather than solving the problem separately in only one publisher.

Each generated result should retain enough provenance to identify the data,
code, configuration and method that produced it. The build should detect or
fail on results that are stale, irreproducible or inconsistent with the
currently installed analysis. Required work therefore includes:

- inventorying data- and method-dependent claims across documentation and
  publication outputs;
- ensuring that their required inputs and intermediate analytical results are
  persisted or reproducibly derivable;
- defining a shared way to insert generated charts, tables and inline prose
  values into source documents;
- recording the relevant data, algorithm, parameter, policy and code-version
  provenance; and
- adding build-time checks that expose stale or non-reproducible documentary
  claims.

### Career-comparison explanation, GOAT discussion and `Both` validation

Three different prospective artifacts have emerged from the current Career
Comparisons page. They answer different questions and must not be collapsed
into one artifact merely because they can reuse the same chart machinery:

1. A **GOAT discussion** should explore the many defensible meanings of
   "greatest" and show how criteria such as peak performance, dominance,
   longevity, speed of progression or cumulative performance can support
   different judgements. Career-comparison charts may provide evidence for
   that discussion, but the artifact is about the substantive GOAT question.
2. A **guide to reading career-comparison-like charts** should explain the
   chart for any rikishi: what each y-axis measure means, what chii compression
   changes, what a reader should expect to see, and which comparisons or
   inferences are and are not warranted. This is general chart literacy, not a
   GOAT argument.
3. A **chii/Elo-89 `Both` comparison** should be a separate research artifact.
   It should place the two traces together as an informal check on whether
   their shapes tell broadly similar career stories. That is evidence that
   Elo-89 is not obviously infeasible, not a formal validation of the model.
   The page may permit any number of rikishi while advising readers to use one
   or two so that the comparison remains intelligible. The research question
   is also recorded in [Research TBD](Research%20TBD.md).

The concrete UI consequence is that `Both` does not belong among the ordinary
Career Comparisons options and should be removed from that artifact. The
purpose-built research artifact can reuse Career Comparisons with `Both`
hard-wired rather than exposing it as a general skill choice. Existing
`skill=both` URLs, smoke tests and documentation will need an explicit removal
or compatibility decision when this is implemented.

The presentation form of the first two artifacts remains open. The current UI
policy favours self-explanatory charts, but both a substantive GOAT discussion
and a general reading guide require prose to remain available while the chart
is being inspected or changed. A new `Video presentation` artifact type is one
possible way to combine guided commentary with a chart, but this is currently
blue-sky design work rather than an agreed requirement.

Another option is to put a short link in the artifact's subheading when a
chart needs commentary or a table needs more explanation than its notes can
provide. Link directly to the relevant section of the technical account if
the commentary fits there. Otherwise, link to a standalone Markdown page.
The link could open in a new tab or window so readers can keep the explanation
beside the chart or table while interacting with it, with their selections
still in place. For Career Comparisons, the subheading could link to the
general guide with the label **How to read this chart**.
