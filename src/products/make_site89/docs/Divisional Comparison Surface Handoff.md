# Divisional Comparison Surface handoff

The surface is under **Research** with the subtitle *Elo-89 bout probabilities across makuuchi*. It opens with the evenly spaced example and offers the May 1990 and November 2026 examples and the latest saved snapshot when available. Real basho can be viewed in either Elo-89 rating order or chii order. The probability scale stays fixed across the views so that the same shade means the same probability.

The contour overlay is off by default. When enabled, it draws labelled probability contours every 10 percentage points, omitting the 50% line. The colours already mark even odds on the diagonal. Contours interpolate between cell centres, so they can stop half a cell short of the outer edge. In chii order, the lines can be irregular because adjacent places on the banzuke can have quite different ratings.

## Next design decisions

**Options placement.** The surface currently renders its controls above the chart in a custom strip. Bring them into the site's standard **Options** layout. Treat division, basho, day and order as selections that define the view, and **Show contours** as a display option. Decide where each belongs using the site's existing conventions. [Current chart controls](../runtime/site-refactor/ui/charts/divisional-comparison.js) · [Standard Options renderer](../runtime/site-refactor/ui/filters.js)

**Written account and interactive chart.** Use an ordinary Research prose page for the explanation, with fixed maps beside the passages that explain them. Start with the evenly spaced toy map to show how to read the colours and what a smooth gradient looks like. Use May 1990 after Day 15 to connect the visible rating-order break to the 51-point gap between Hokutoumi and Konishiki. Use November 2026 after Day 2 to show how Takayasu's row stands out in chii order. [Working draft](Reading%20Elo-89%20as%20a%20Heat%20Map%20-%20Draft.md)

Link from that account to the existing chart artifact. Expand the chart to cover divisions, basho and days as needed. A link from each fixed example should ideally open the chart with that division, basho, day and order selected. The prose page and chart can use the site's existing artifact types. Keep the probability scale fixed as the available selections grow.

## Proposed third view: chii rows, rating columns

Add **Chii rows, Elo-89 rating columns** as a third order option for real basho. Find a rikishi in familiar banzuke order on the left, then read across against opponents from highest to lowest rated. The red-to-green transition in each row falls at that rikishi's rating position. If the two orderings agreed, the transitions would follow the leading diagonal even with uneven rating gaps. A transition left of the diagonal means Elo-89 places the rikishi higher than the banzuke does. A transition to the right means Elo-89 places him lower.

Use a faint dashed diagonal as a guide to equal positions in the two lists. In this view the neutral self-comparison squares can lie away from the guide, and equal ratings can give more than one neutral square. In November 2026 makuuchi after Day 15, Fujiseiun and Takayasu were 13th and 14th in chii order, but 24th and 11th by Elo-89. The two neutral squares are 13 columns apart. The local prototype is at `files/output/analysis/probability/pairwise_matrix/samples/mixed-order/2026-11_day15_makuuchi.png`.

**Implementation.** Use the existing chart artifact and bundle. The JSON already has a probability matrix in chii order and a permutation for rating order. Use separate lists of row and column indices for the matrix, axis labels, hover names and rating gaps. In the mixed view, keep the rows in chii order and apply the rating permutation only to the columns. Label both axes explicitly and keep the probability scale fixed. Use just the probability shading and the dashed position guide in the mixed view so readers can see where each row changes colour. Keep the optional labelled contours in the rating–rating and chii–chii views, off by default and with 50% omitted. [Chart renderer](../runtime/site-refactor/ui/charts/divisional-comparison.js) · [Surface producer](../../../analysis/site89/divisional_comparison.py)

When the standard Options and URL-state work is done, give this view a stable value such as `order=mixed` so the written Day 15 example can deep-link to it. Use that snapshot to check the two neutral squares and hover identities. Within each mixed-order row, win probabilities should be non-decreasing from left to right.

## Refresh and publish

Run `py -m src.analysis.site89.refresh_divisional_comparison` to regenerate the surface from saved daily Elo-89 ratings and History. The command updates the bundle entry as needed and writes `surfaces.json` beneath `files/output/analysis/site89_bundle/site/`. Run `py -m src.products.make_site89 --local-only` separately to assemble and deploy to the mapped-drive target. Changes confined to the presentation can reuse the existing bundle.

Keep generated HTML, PNGs and bundle data under ignored `files/output/`. The fixed [nominal map](nominal-divisional-heatmap.png) is the retained illustration for the draft. [Refresh instructions](../README.md#commands)
