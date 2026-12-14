# Contact and the scope of Sumo-Tools

14 December 2026 · Review of the local trial through commit `5b6be2c`

## Recommendation

Pause the trial before public deployment. Keep the work available for
evaluation. The original requirement was to let readers contact the owner
without seeing the owner's email address. The local trial has demonstrated
one way to meet it. The open question is how much of the website should
depend on this facility.

**The analytical site should still build, open and work if Contact is
removed or unavailable.** This matters more than the choice of message
processor. Changing to Formspree alone would leave the menu, browser
dependencies and build checks in place.

**Decision following review, 14 December 2026.** Retire the CGI experiment,
restore the previous site builder and navigation, and start a standalone
Formspree page linked from the introductory prose. The assessment below
describes the trial before that decision.

## What the project is for

The [project overview](../../../README.md) describes a pipeline from sumo
history through analysis and precomputed artifacts to a static website.
[What this site is](../../products/make_site89/prose/What%20this%20site%20is.html)
describes a personal project exploring sumo and Elo-89. A reader pointing
out an incorrect result or an unclear explanation can improve that work.
There is no evidence yet of a volume of correspondence that would justify
developing a message management application.

Two implementation commits added 823 lines including tests, documentation
and subsequent revisions. The more important cost is the number of things
that now need to keep working together.

## Two decisions that affect the whole site

### 1. Giving Contact a permanent place in the menu

Discoverability is useful. A permanent menu entry also promises a working
service. The [site definition](../../products/make_site89/site_definition.py)
promotes Contact as a prose page, while the [form code](../../products/make_site89/runtime/site-refactor/ui/contact.js)
enables sending on just one LAN address. A normal public build can therefore
offer readers a form they cannot send.

The [router](../../products/make_site89/runtime/site-refactor/app.js)
captures the previous view. The [shared panel renderer](../../products/make_site89/runtime/site-refactor/panels/render-content-panel.js)
passes that information through its general interface and imports the Contact
module at startup. A CGI outage affects sending alone. A missing or broken
Contact module can prevent unrelated pages from opening. These are different
failure modes. No outage of the analytical site was observed in this review.

The smallest public option is a link in the existing introductory prose
to a separate form, once a working destination exists. That preserves
discoverability without a new permanent menu item. If a menu entry is
preferred, keep its availability independent of the analytical pages and
test that they still open when Contact cannot load.

### 2. Making correspondence depend on the definition of a valid site URL

The [CGI handler](../cgi/sumo89-contact.py) accepts the two URL fields as
strings. It never decides whether they identify valid pages. The
[viewer](../viewer.py) decides which strings to make clickable using rules
from the most recent local build. In the opposite direction, the
[builder](../../products/make_site89/build.py) now runs a
[URL checker](../../products/make_site89/url_rules.py) that can stop the
entire build over a link in navigation or prose. A reader's submission
cannot fail a build. The builder never reads the inbox.

The checker derives many choices from the manifest, but also reads chart
data and knows about particular calendars, ranking routes, axes and rank
combinations. Some browser behaviour is now specified twice. A valid link
from an older deployment can appear red in today's inbox. A mistaken rule
can delay publication even when the browser would accept the link.

For correspondence, plain text is sufficient. A report about a broken link
is valuable precisely because the link may be invalid. If clickable links
are worth retaining, restrict destinations to known site addresses and
preserve the original string. Never reject correspondence on this basis.

Assess internal link checking separately as a publishing tool. A useful
test is whether we would make exactly this check mandatory if Contact
were deleted tomorrow. Until that case is made, prefer a separate check
or a warning for data-dependent links. A shared URL specification would
need an explicit owner and tests against browser behaviour.

## What was worth learning from the trial

- A message alone is sufficient. Names, email, subject and a relevant
  page link can all be optional. Visitors need no account or category.
- An apology and an intact draft matter more than extra controls. The
  trial also demonstrated safe retry after losing a receipt. Leaving or
  reloading the page can still discard the draft.
- The originating page can help reproduce a problem, but it may be
  unrelated. If retained, explain the capture and keep it separate from
  the URL the visitor supplied. Reconsider forwarding it to a third party.
- If self-hosting continues, independent private files, a read-only
  viewer and separation from deployment are sound decisions. A rebuild
  can recreate a chart. It cannot recreate a reader's message.

## Ideas the assistant suggested that the original requirement did not need

These are suggestions to set aside, including some that were subsequently
requested and implemented. The aim is to identify where scope grew, without
attributing every feature to the same person.

| Suggestion | Disposition and reason |
| --- | --- |
| A dedicated page as the default way to make contact discoverable | Implemented. An introductory link could suffice. The owner chose the precise menu position. |
| A compulsory category and a list of six choices | Dropped. Readers may choose the wrong category or cover several topics. |
| Category-specific email subjects and filtering | Dropped. A single stable prefix covers the filtering requirement if email is used. |
| Automatically recording the referring page | Implemented and refined together. Useful context, with a cost in routing complexity and disclosure. |
| Showing that page dynamically on the form | Deferred. A short disclosure already explains capture. |
| A dedicated outgoing email alias | Optional only if the owner needs privacy when replying. |
| A password-protected web inbox | Deferred. It would introduce another publicly reachable application and authentication. |
| Sorting controls, filters, read flags and archiving | Deferred. Newest first has been adequate for the trial. |
| Automatic retrieval on browser refresh | Deferred. The snapshot command works. Its behaviour needs to be clear. |
| A general URL validator with detailed parameter and data checks | Implemented with approval. Far beyond the needs of a private reader. Review the publication benefit independently. |
| Further reuse for obsolete links and browser URL testing | Deferred pending a separate publishing requirement. |

The owner suggested possible future AI classification. There is no current
case for it. The owner also asked for a styled HTML reader and clickable
links. Those were deliberate choices in the trial. Neither commits us to
running a private inbox indefinitely.

## What choosing a provider changes

| Question | Self-hosted CGI | Formspree |
| --- | --- | --- |
| Is the owner's address in the page? | No | No |
| Who handles the submission? | The site's hosting environment and the owner's local copy | Formspree and, for notifications, the email system |
| How does the owner learn of feedback? | Retrieve the inbox and check it | Email notifications under normal service conditions |
| Who handles operational problems? | The owner manages storage, abuse, availability and retrieval | The owner relies on the service, its filters, account access and limits |
| What happens to old messages? | The owner needs a retention and deletion policy | Dashboard visibility and actual retention differ. Mailbox copies also remain. |

Formspree's [account limits](https://help.formspree.io/articles/account-management/account-limits/)
give the free account 50 submissions a month and 30 days of dashboard
history. Older submissions remain stored. Its [over-limit policy](https://help.formspree.io/articles/form-and-project-settings/over-limit-submissions)
says visitors can still submit after the limit. Notifications stop and
the owner must reprocess held messages when capacity is available.
These conditions were checked on 14 December 2026.

Neither option conceals a personal address used to reply directly.
Leaving the email field blank does not guarantee anonymity from server
logs. An HTTPS Formspree endpoint would encrypt the submission in transit
to that endpoint, but the current HTTP site cannot guarantee that the form
or its destination reached the reader unmodified.

The CGI trial limits a single request but has no overall storage limit
or rate limiting. A public installation would also require a tested
retrieval process and a decision about retaining private correspondence.
Those obligations persist even if almost nobody writes.

## Where to stop

If third-party processing is acceptable, favour a minimal form with clear
disclosure, a fixed email prefix and no automatic browsing context by
default. If it is unacceptable, keep the CGI trial local until the owner
decides the benefit warrants the operational work. Leaving Contact out of
the public site is also a reasonable outcome.

The success criterion is that a reader can send a useful comment without
knowing the owner's address, the owner can read it, and failure of the
facility leaves the analytical site usable. Revisit further features only
when actual correspondence demonstrates a need.
