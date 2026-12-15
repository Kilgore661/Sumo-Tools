# Elo-89 Reading Transition Handoff

9 December 2026

The revised introduction takes readers from a first look at the site through to an A-level explanation of ordinary Elo. The next task is to evaluate the transition into the model account. A reader should be able to see what Elo-89 changes for sumo and then find the level of detail they want. This handoff follows the [6 December public prose handoff](2026%2012%2006%20Elo-89%20Public%20Prose%20Handoff.md).

## Current reading routes

- **What this site is** offers three routes in the menu, in this order: **Why ratings?**, **Elo-89 vs Chii** and **Elo Ratings**. Readers with a passing interest can follow a suggested link into the site, get a feel for the numbers from the ten-rank table, or read why a rating and a banzuke position can tell different stories. The table uses Y, O, S and K and retains the rank number from M1 through Jk1. It links directly to the Makuuchi–Juryo example in Appendix B. [Introduction](../prose/What%20this%20site%20is.html) · [Rank comparison](../prose/Elo-89%20vs%20Chii.html)
- **Elo Ratings** gives the win-probability formula, a Plotly curve for \(q=400\), and a Y–M1 worked example. Its 78.4% estimate uses the typical Y rating pooled across yokozuna slots. The observed comparison on **Win Probability by Ranks** is for Y1 against M1, pooling East and West within each numbered rank. Y1 won 450 of 560 included bouts (80.4%). The page links straight to that chart with Makuuchi and Observed selected and closes by directing readers to **The Elo-89 Model**. [Ordinary Elo explanation](../prose/Elo%20Ratings.html)
- **The Elo-89 Model** now combines the short overview and contents on one page. Chapters and appendices sit directly beneath it. The former contents address resolves to the merged page. Edit the maintained Markdown under `src/validation/elo89-expert-account-2`. The site build renders it to HTML. “Technical account” can still describe the material in prose. [Model overview and contents](../../../validation/elo89-expert-account-2/00%20Contents.md)

## The next editorial pass

Start by following the site as a reader who has understood the ordinary Elo example and now asks, “What did you have to change for sumo?” Assess the opening of **The Elo-89 Model** and the menu before rewriting chapters. A short explanation or a direct link may be enough when the material reads well once found. The exact specification, the evidence chapter and the research guide give degree-level readers and academics routes into the details. Preserve the model contract, the distinction between retrospective evidence and forecasts, and the qualifications on what the evidence establishes. [Exact model](../../../validation/elo89-expert-account-2/09%20The%20Exact%20Elo-89%20Model.md) · [Evidence](../../../validation/elo89-expert-account-2/12%20What%20Has%20and%20Has%20Not%20Been%20Established.md) · [Research guide](../../../validation/elo89-expert-account-2/Appendix%20-%20Research%20and%20Implementation%20Guide.md)

Organise the menu around readers’ questions. **The Elo-89 Model** can explain the choices behind the ratings, with direct routes to the specification and evidence. **Research** can give readers ways to explore the evidence and investigate particular questions. The Research overview currently has placeholder text. The menu split and the placement of any new explanation remain open. [Research overview](../prose/Research.html)

Use the Makuuchi–Juryo reversal to test the transition. The public comparison already says that J1 has a higher fitted P89 rating than some Maegashira ranks. Can a reader see what is surprising, why it might happen, and what remains uncertain before going to Appendix B? Keep individual rank–rating reversals distinct from reversals between fitted rank values. Both can help show why the banzuke and Elo-89 tell different stories. [P89 and the Makuuchi–Juryo boundary](../../../validation/elo89-expert-account-2/Appendix%20B%20-%20The%20Elo-89%20Entrant%20Prior.md#the-makuuchi--juryo-boundary)

A later discussion developed that example into a candidate reader question: if
the entrant values look counterintuitive, is the same feature still visible in
individual ratings after decades of replayed results? The November 2026
snapshot, the interpretation of rating differences, the missing persistence
research and a possible reader-led Q&A layer are preserved in a separate
holding note. Do not treat the November snapshot as proof that the entrant
ordering persists, and do not return to the older narrative of minimising an
"M12 problem." [Candidate Q&A and documentation proposal](2026%2012%2015%20High%20Juryo%20and%20Low%20Maegashira%20-%20Candidate%20Q%26A.md)

## Material for later use

- **Pairwise win-probability heatmaps** are planned for future inclusion on the site. The standalone producer already generates chii-ordered and rating-ordered views from saved Elo-89 ratings. Each cell shows the modelled chance that the row rikishi beats the column rikishi. The site bundle and navigation still need to be wired up. Placement and timing remain open. [Heatmap producer](../../../analysis/probability/pairwise_matrix/README.md)
- **Questions and investigations** could provide a reader-led route alongside
  the Technical Account. Entries would state a reasonable question, give the
  current answer or open status, and link to the relevant model definition,
  research artifact and lab notes without becoming a competing authority. Its
  name, menu position, source format, status scheme and first entry remain TBD.
  [Working proposal](2026%2012%2015%20High%20Juryo%20and%20Low%20Maegashira%20-%20Candidate%20Q%26A.md#proposed-questions-and-investigations-layer)
