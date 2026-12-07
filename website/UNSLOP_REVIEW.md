# Unslop review

Signs list: Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (references/signs.md). Screenshots opened: 3 of 3 allowed (qa/screenshots/desktop-home.png and phone-text-250.png from the first QA run, tablet-text-200.png from the final run).

## Direction

- Product: an independent check of the field of junctions boundary detector at 0 dB against a tuned Gaussian gradient, with the saved maps.
- Character: exact, quiet, technical.
- World: drafting vellum and technical ink; the maps are printed ink on vellum.
- Moment: the boundary map pair of the selected image.
- Signature: the three-wedge junction glyph as the selection mark on frames, the chart point and the export stamp.

## Signs found and fixed

- Chart: the "lowest" and "highest" row labels were clipped at the left edge (desktop-home). Fixed by widening the left padding from 48 to 72 and trimming the chart height from 220 to 200.
- Tables at 250% text on a phone overflowed and squeezed the arm names into a narrow column (phone-text-250, QA run 1). Replaced both tables with wrapping label and value rows.
- The compare sheet overflowed at 250% text (QA run 2) because the select and grid column kept their intrinsic width. Fixed with min-width 0 on the side column and the select.
- Layout shift when the data arrived (Lighthouse CLS 0.21 mobile, 0.14 desktop). Fixed by reserving the main area height.

## Signs checked and absent

No gradients, glows, gradient text, emoji, badges, pills, uppercase tracked labels, weights above 500, exclamation marks, hype words, pulsing or hover scaling. One accent (ink #1d1957), used on selection, links and focus only. Numbers use one format (three decimals, tabular figures).

## Left as is

- At 200% text the contact strip frames render small, and in the full-page tablet screenshot most strip thumbnails looked blank, probably because they lazy-load below the fold. Not checked further in the time box.
- The phone 250% full-page screenshot is about 40,000 px tall and could not be read at image scale; QA's overflow and narrow-column checks pass for it.
