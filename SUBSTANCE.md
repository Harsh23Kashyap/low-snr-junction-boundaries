# Substance

## What an expert learns

With the released code at reduced settings (stride 3, 100 iterations), the field of junctions beats a tuned Gaussian gradient by 0.045 per-image F at 0 dB (95% interval 0.021 to 0.070, 40 images), mainly through precision, and switching off the boundary consistency term costs 0.071 F.

## Strongest objection

The control is weak: a Gaussian gradient is not one of the paper's comparison detectors (gPb, HED, Ofir et al.), and the metric is a pixel 2-pixel tolerance on released edge maps, so the result shows the method clears a simple baseline on these two synthetic categories, not that the paper's margins hold. The blobs gap at 8 dB is only 0.004, and 146 of 150 field-of-junctions maps were not rerun.

## Auditor verdict

Accept. All 10 claims in claims.json resolve to the stated values in results/ (checked 2026-12-02), the primary target was set before the sealed run and met (lower bound 0.021 above 0), and an independent validator reproduced every primary field to within 1e-9. The objection above stands and is stated on the site and in FINDINGS.md: the comparison is against a simple tuned control at reduced settings, and the field-of-junctions arms are spot-checked (4 of 150 maps rerun), not fully rerun. Not parked as thin, because the ablation (0.071, 95% interval 0.048 to 0.094) tests the paper's central mechanism and not only a baseline.
