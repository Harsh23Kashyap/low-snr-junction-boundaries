# Baseline fidelity

## Reported

Figure 7 (boundaries panel) of arXiv 2011.13866v3: field of junctions F about 0.75 at 0 dB and about 0.99 at infinite PSNR; the other methods sit at about 0.20 to 0.60 at 0 dB. Values read off the plot by eye; the paper gives no table. Ordering to reproduce: field of junctions above the paper's comparison detectors at 0 dB.

## Ours

- Images: blobs and voronoi only (released edge maps), cropped to 150 x 150 and 54 x 54; development slice indices 0 to 4 of each (10 images).
- Ground truth: released edges_NNN.png pixel maps instead of sub-pixel ground truth.
- Metric: pixel distance-transform matching with a 2-pixel tolerance after thresholding and skeletonizing, pooled over images at one threshold. The paper's matching rule and tolerance were not found in the sections read.
- Method: released code, stride 3, 100 refinement iterations (paper: stride 1, 1000), other options from the released example notebook.
- Comparison: a Gaussian-gradient detector, not gPb or HED (not installed).

## Tolerance

Stated before any field-of-junctions F-score was computed: the baseline counts as reproduced if, on the development slice, the field of junctions F at 0 dB is at least 0.65 (0.75 minus 0.10 for the reduced iterations, stride and metric) and at 8 dB at least 0.85. The ordering against gPb and HED is not checkable here.

## Verdict

Not reached. The field-of-junctions development-slice run is unrun: at about 140 s per 150 x 150 map, 20 maps (10 images, 2 noise levels) did not fit the 20-minute stage box. The one preflight map read the wrong file (the edge map) as input, so it gives no F-score. The sealed runner computes the development slice first and records these values; the check against this tolerance happens then. Command: see PROTOCOL.md, Unrun.

Update after the sealed run (2026-12-02, actual local execution, results/dev-baseline-check.json): within tolerance. On the development slice (10 images), field of junctions pooled F is 0.784 at 0 dB (tolerance 0.65) and 0.981 at 8 dB (tolerance 0.85). The gradient control on the same slice is 0.724 at 0 dB and 0.971 at 8 dB. The sealed runner records only development thresholds, so these F values come from scripts/dev_baseline_check.py, written after the run, which reads the saved maps with the sealed scoring functions. The 0 dB gradient value here is 0.724 against 0.720 in the pre-seal preflight; the cause was not checked.
