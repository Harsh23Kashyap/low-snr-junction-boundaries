# Protocol: field of junctions against a tuned gradient at 0 dB

## Status at registration

UNRUN; locally frozen. Sealed 2026-12-02 before any method was run on the evaluation cohort. No field-of-junctions F-score has been computed on any correct input.

## Question

On the released synthetic images, at 0 dB PSNR, does the field of junctions (Verbin and Zickler, ICCV 2021) find boundaries better than a Gaussian-gradient detector whose smoothing scale was tuned on a development slice, and does the boundary consistency term carry that difference?

## Hypothesis

Field of junctions per-image F exceeds the tuned gradient's at 0 dB, and setting lambda_B to 0 lowers the field of junctions F at 0 dB.

## Data

foj_data.zip (sha256 b946809aa35fd5db94a9d3a881b47388307b2d6febcdd545fb16e7a9419dbcc8), categories blobs (151 x 151, cropped to 150 x 150) and voronoi (55 x 55, cropped to 54 x 54), the two with released edge maps. Input is img_NNN.png converted to gray in [0, 1]; ground truth is edges_NNN.png above 127. Noise: additive Gaussian, sigma = 10^(-PSNR/20), seed 100000 x category index + 1000 x PSNR + image index.

## Evaluation cohort

Rule fixed now: indices 50 to 69 of blobs and of voronoi, 40 images. Development slice, used before the seal and inside the runner for thresholds: indices 0 to 4 of each, 10 images. No image is in both.

## Methods

Field of junctions from the released code (commit 1b743a84ecb577117b3b672654404c04a6a1a24e): R 21, stride 3, eta 0.01, delta 0.05, lr_angles 0.003, lr_x0y0 0.03, lambda_B 0.5, lambda_C 0.1, nvals 31, 30 initialization and 100 refinement iterations, greedy step every 50, torch seed 0. Output: the global boundary map, scaled to [0, 1]. Boundaries: threshold, skeletonize, match with a 2-pixel tolerance by distance transform.

## Control

Gaussian gradient magnitude, sigma 3 (best of 1, 2, 3 on the development slice at 0 dB), scaled to [0, 1]. Each method's threshold is the best pooled-F threshold on the development slice at that PSNR, from a grid of 49 values in [0.02, 0.98]. Mechanism check: the same field of junctions with lambda_B = 0.

## Primary endpoint

Mean paired per-image F difference, field of junctions minus control, at 0 dB, over the 40 images, with a 95% bootstrap interval (10,000 resamples, seed 20261202). Target for support: lower bound above 0.

## Analysis plan

- Independent unit: the image; pairs share the noise draw.
- Clustering: two categories; per-category means are reported as a secondary measure, the primary pools both.
- Discriminating power (results/preflight/power-check.json): development per-image SD 0.084, paired SD assumed 0.119 (no correlation, conservative), 95% half-width 0.052 at 20 images and 0.037 at 40. The design was widened from 20 to 40 evaluation images before the seal for this reason. The precision floor is a half-width of 0.04.
- Minimum detectable effect: about 0.04 at 40 images under the conservative SD. The gap between the plot-read 0.75 and the development gradient F 0.720 is 0.03, so a true gap that small may come out inconclusive.
- Discordant-pair floor: wins and losses are counted; a sign result is reported only with at least 10 non-tied pairs.
- Tie: interval inside plus or minus 0.03.
- Inconclusive: interval crosses 0 and is not inside the tie margin, or observed half-width above 0.05.
- Mechanism check: the same statistic for field of junctions minus lambda_B 0; supported if the lower bound is above 0.

## Secondary measures

Pooled precision, recall and F per method at 0 and 8 dB; field of junctions minus control at 8 dB; per-category means; seconds per map from the progress log.

## Costs

150 field-of-junctions maps (0 dB: 2 arms x 50 images; 8 dB: 1 arm x 50). About 75 maps at 150 x 150 near 140 s each (1 timing) is about 2.9 CPU hours; the 54 x 54 maps are untimed and smaller.

## Rerun tolerance

The gradient arm is deterministic: exact match. Field of junctions on CPU with fixed seeds: per-image F within 0.01, primary mean within 0.005.

## Failure handling

A failed map job stops the runner and keeps its receipt. Fixes go in AMENDMENT-1.md and a new run directory; the first run's files are not edited. If the development-slice field of junctions F at 0 dB is below 0.65 (BASELINE_FIDELITY.md), the primary result is reported as a comparison against a baseline that did not reproduce.

## Validation scope

Validates the boundary F-score on released pixel edge maps with a 2-pixel tolerance at reduced iterations and stride 3. Does not validate the paper's sub-pixel metric, squares images, stride 1, 1000 iterations, or the comparisons with gPb, HED and Ofir et al.

## Unrun

- The whole sealed run: `cd <workspace>/toolkit && python3 -m prt heavy -- bash -c "cd . && environment/.venv/bin/python scripts/run_study.py"`.
- The development-slice field-of-junctions baseline check (computed inside the same run).
- A correct-input timing preflight: `environment/.venv/bin/python scripts/preflight_timing.py 100`.
