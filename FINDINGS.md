# Findings: field of junctions against a tuned gradient at 0 dB

Paper: Verbin and Zickler, "Field of Junctions: Extracting Boundary Structure at Low SNR", ICCV 2021 (arXiv 2011.13866v3). Protocol sealed before the run (PROTOCOL.md, results/freeze.json).

## Primary result

On 40 released synthetic images (20 blobs, 20 voronoi) at 0 dB PSNR, the field of junctions scored a higher per-image boundary F than a Gaussian-gradient detector tuned on a development slice. Mean paired difference: 0.045, 95% bootstrap interval 0.021 to 0.070 (10,000 resamples). The field of junctions won on 27 of 40 images and lost on 13. The lower bound is above 0, so the sealed target is met. The interval half-width is 0.024, inside the 0.04 precision floor. Label: actual local execution, with separately implemented local validation.

## Control beside it

Pooled F over the same 40 images at 0 dB, each method at its development-slice threshold:

- Field of junctions: F 0.777 (precision 0.893, recall 0.687).
- Tuned gradient (sigma 3): F 0.726 (precision 0.778, recall 0.680).
- Field of junctions with the boundary consistency weight lambda_B set to 0: F 0.696 (precision 0.727, recall 0.668).

Most of the gain over the gradient is precision; recall is close for all three.

## Mechanism check

Field of junctions minus the lambda_B 0 variant at 0 dB: mean 0.071, 95% interval 0.048 to 0.094, 33 wins and 7 losses of 40. Removing the boundary consistency term lowers F, as the hypothesis predicted.

## Secondary measures

- At 8 dB, field of junctions minus gradient: 0.024, 95% interval 0.008 to 0.040, 27 wins and 13 losses of 40. Pooled F 0.975 against 0.965.
- Per category at 0 dB (means of the per-image F lists in results/primary.json): blobs 0.790 against 0.752 (difference 0.037, 15 of 20 wins); voronoi 0.692 against 0.639 (difference 0.053, 12 of 20 wins).
- At 8 dB the blobs difference is 0.004; the 8 dB gap comes mostly from voronoi (0.044).
- Map time: blobs maps took a median 142.6 s (75 maps), voronoi a median 17.4 s (75 maps), on a machine shared with other jobs.

## Baseline fidelity

The paper's Figure 7 shows field of junctions F of about 0.75 at 0 dB (read off the plot by eye). On our 10-image development slice, field of junctions pooled F is 0.784 at 0 dB and 0.981 at 8 dB, inside the tolerances (0.65 and 0.85) written before the run. These development values come from scripts/dev_baseline_check.py, written after the run, which reads the saved maps with the sealed scoring code. This agrees with the paper.

## What failed

- The first timing preflight read the edge map as input by mistake. Its F-score is void and was not used.
- The run took about 4.6 hours against a 2.9 CPU-hour estimate because the machine was shared.
- The gradient F on the development slice at 0 dB is 0.724 after the run against 0.720 before the seal; the cause was not checked.

## Validation and rerun

- An independent validator (validate/validate_primary.py, no imports from src/ or scripts/) recomputed every field of results/primary.json to within 1e-9 and rejected 5 of 5 planted corruptions.
- Clean rerun, partial: the gradient control reran in full and matched exactly (100 of 100 image scores). 4 of 150 field-of-junctions maps reran and matched bit for bit. The other 146 were not rerun, so the field-of-junctions arms are spot-checked, not fully rerun.

## Limits

- Pixel edge maps with a 2-pixel tolerance, not the paper's sub-pixel metric.
- Stride 3 and 100 refinement iterations, not the paper's stride 1 and 1000.
- Blobs and voronoi only; squares has no released edge maps.
- The control is a Gaussian gradient, not gPb, HED or Ofir et al., so this says nothing about the paper's ordering against those detectors.
- One noise draw per image, one torch seed.

## Unrun

- Full clean rerun of the 146 remaining field-of-junctions maps (about 3 CPU hours): the command in results/rerun.json (unrun_command) with a new run directory results/runs/rerun-2.
- A correct-input timing preflight: environment/.venv/bin/python scripts/preflight_timing.py 100.
- Stride 1, 1000 iterations, squares images and the paper's learned and classical comparison detectors.
