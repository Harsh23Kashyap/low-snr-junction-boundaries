# UI spec: field of junctions at 0 dB

Written before the markup. The research object is a boundary map: a field of junctions fits, in every small patch, a model of up to three wedges meeting at one vertex, and the patches vote on where boundaries run. The saved maps from our run are the only images we may show (the dataset carries no license, so its clean images and edge maps are not redistributed). The page is built around those maps.

## Audience and job

A vision researcher who knows the paper, or a reader who does not, should learn in one screen what was asked (does the field of junctions still find boundaries at 0 dB PSNR, where noise is as strong as the signal), what the paper showed (Figure 7, about 0.75 F), and what we measured against a tuned Gaussian gradient on 40 images. Then they pick one image, see its two saved maps (with and without boundary consistency) and its per-image F for each arm, compare it with a second image and export a case record that a bundled checker accepts.

## Type pairing

- Headings: Palatino (system stack: Palatino, "Palatino Linotype", "Book Antiqua", Georgia, serif), weight 400 to 500. A drafting-room serif for titles of a technical record.
- Text and controls: Seravek (stack: Seravek, "Gill Sans Nova", Ubuntu, Calibri, "DejaVu Sans", sans-serif), 400 and 500.
- Figures and map names: SF Mono (stack: ui-monospace, "SF Mono", Menlo, Consolas, monospace), tabular figures, sentence case.

## Palette with contrast

World: drafting vellum and technical ink. Neutrals tinted warm grey, one ink accent.

| Role | Light | Dark | Contrast (light, dark) |
|---|---|---|---|
| Page (vellum) | #f4f2ee | #1b1c20 | |
| Raised sheet | #fbfaf7 | #24252a | |
| Text | #2a2926 | #e8e6e1 | 13.01, 13.65 on page |
| Secondary text | #5d5a54 | #a9a59c | 6.15, 6.93 on page |
| Ink accent (selection, glyph, links) | #1d1957 | #b9b6f0 | 14.13, 8.93 on page |
| Chart points not selected | #77736b | #8d897f | 4.22, 4.88 on page (ui, needs 3) |
| Focus ring | #1d1957 | #b9b6f0 | ui |

palette.json lists every pair on both the page and the raised sheet; values above are from prt contrast. The map PNGs blend the vellum and ink colours, so a map reads as ink on paper in both schemes (the sheet behind it stays light in dark mode, like a print laid on a desk).

## Spacing

4px grid: steps 4, 8, 12, 16, 24, 32, 48, 64. Sections separated by 48 to 64; inside groups 8 to 16. Text column at most 68 characters.

## Layout archetype

Drafting contact sheet split.

```
[ title line ]
[ question | paper 0 dB claim | our result + control + action ]   [ saved example: two map frames ]
[ The paper: full settings ]        [ Our study: 40 images at 0 dB, stride 3 ]
[ Frame bench: contact strip of 40 frames, category switch, step-through ]
[ evidence sheet: two maps, F table, paths ]  [ compare picker + compare line ]  [ export ]
[ one chart: sorted per-image difference, field of junctions minus gradient, 0 dB ]
[ closed disclosures: methods and limits, validation and rerun, evidence, sources and licenses ]
[ footer ]
```

Asymmetric: text 7 parts, example 5 parts on wide screens; one column under 60rem. `.stack-grid` and `.pair-list` from base.css carry 200% and 250% text.

## Signature visualisation

The saved boundary map pair for the selected image, drawn pixel for pixel (image-rendering: pixelated) in ink on vellum, with the three-wedge junction glyph as the selection mark on the contact strip frame, the chart point and the export stamp. The glyph is the paper's own model of a patch: a circle split into three wedges at one vertex.

## Control states

Buttons and frames: rest (hairline border), hover (sheet step darker, no scale), focus-visible (3px ink outline, 2px offset), pressed or selected (`aria-pressed="true"`, ink border 2px and the junction glyph), disabled (secondary text, no pointer). Every control at least 44px tall.

## Motion

One user-started step-through of the 40 frames in chart order (smallest to largest difference), 700 ms per frame, finite (stops at the last frame), pausable, pauses when the tab is hidden. Under reduced motion the Play control is hidden and the step buttons remain. No load animation, no hover scaling.

## Copy tone

Plain, setting-named headings ("Our study: 40 images at 0 dB, stride 3, 100 iterations"). Every claim sentence on the page is the claims.json text. Per-image values in the bench are projected from results/primary.json by build/project_data.py, which asserts the validation passed and every input hash matches; the projection check compares each back. Numbers carry denominators. No exclamation marks, no hype.

## References used

1. The paper's Figure 7 (F against PSNR): decided that the measured chart is one axis of F differences with a zero line, not a multi-series plot, since only our two arms are measured here.
2. Photographic contact sheets: decided the bench is a strip of small frames you pick from, with the chosen frame marked rather than coloured.
3. Technical drafting sheets with a title block: decided the vellum neutrals, the single ink accent and the evidence sheet as a ruled label and value block.
4. Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided weights 400 and 500 only, sentence-case labels, no glows or gradients, one accent used on selection only.
