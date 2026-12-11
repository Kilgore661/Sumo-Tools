# Divisional Comparison Surface

*Elo-89 bout probabilities across makuuchi*

An Elo-89 rating difference gives us a modelled win probability. A heat map shows that probability for every pair of rikishi in a division.

## An evenly spaced division

Imagine a division of 42 rikishi with ratings evenly spaced from 2600 down to 2200. The highest-rated rikishi is at the top of the rows and at the left of the columns.

![Nominal divisional heat map for 42 evenly spaced Elo ratings](nominal-divisional-heatmap.png)

Pick a row and a column. The square where they meet shows the modelled chance that the row rikishi would beat the column rikishi. Green means the row rikishi is favoured, red means the column rikishi is favoured, and the neutral diagonal marks 50–50. In rating order, green is above the diagonal and red is below it.

Follow any column down and the colour changes smoothly from green through neutral to red. Move one place down and the rating drops by the same amount every time. A diagonal parallel to the centre line therefore has a single shade, because every pair along it has the same rating gap. The palette can show a smooth gradation when the ratings are evenly spaced.

## Rating order in a real basho

In a real basho the ratings are unevenly spaced. Here is the makuuchi division after Day 15 in May 1990, using the same ordering and colour scale.

*[Insert the rating-ordered heat map for May 1990 makuuchi, after Day 15]*

Scan down the green side. The first two rows make a dark band, and just below them the colour steps down. That break marks a 51-point drop from Hokutoumi in second to Konishiki in third. Further down, a broad pale block marks a much more closely rated part of the field. From 15th through 37th, 23 rikishi are spread across 82 Elo points. Even between the two ends of that block, Elo-89 gives the favourite only about a 62% chance of winning. At the bottom, another sharp step marks a 58-point drop from Masurao in 37th to Takahanada in 38th.

## Banzuke order

What happens if we put the rikishi in chii order?

*TBD: Develop this section. Working example below.*

*[Insert the chii-ordered heat map for November 2026 makuuchi, after Day 2]*

Now look at Takayasu’s row in the November 2026 banzuke-ordered map. It looks markedly different from Fujiseiun’s row immediately above it. To the left of the diagonal, Fujiseiun’s squares are all red, while seven of Takayasu’s are green. Elo-89 favours Takayasu against seven of the thirteen rikishi ranked above him on the banzuke. The pattern across the row is visible before you inspect any individual pairing.

You can look for the same reversals in either half of the map. A green square below the diagonal means Elo-89 favours the lower-ranked rikishi. Its red mirror above the diagonal shows the same matchup from the other rikishi’s perspective. The distance from the diagonal shows how many banzuke places separate them, and the strength of the colour gives a rough sense of how strongly Elo-89 favours one over the other.

## Optional probability contours

*Draft note for the site artifact.* Keep the colour shading and offer contours as an optional overlay, off by default. Start with one line every 10 percentage points and always omit the 50% contour. The neutral diagonal already marks 50% for each rikishi compared with himself.

A contour interpolates between neighbouring squares. In the November 2026 chii-ordered map, look down Yoshinofuji’s column. Fujiseiun has about a 32% chance of beating him. Takayasu, one row below, has about a 51% chance. A 50% contour would cross between those squares, away from the diagonal. Neither square represents a 50–50 bout.
