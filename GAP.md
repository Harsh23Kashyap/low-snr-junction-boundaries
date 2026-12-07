# Gap

## Demonstrated

Verbin and Zickler (ICCV 2021, arXiv 2011.13866v3, Figure 7) show that the field of junctions keeps a boundary F-score near 0.75 at 0 dB PSNR on their 300-image synthetic set (100 blobs, 100 squares, 100 four-region junction images), while gPb, HED and Ofir et al. fall to roughly 0.20 to 0.49 and BM3D then HED reaches about 0.60 (values read off the plot by eye). Noise is additive, uncorrelated and Gaussian; ground truth is sub-pixel; the method runs on a V100 with stride 1 and 1000 refinement iterations.

## Reproducible here

- The released code runs on this laptop's CPU (Apple M4 Pro, PyTorch 2.5.1). One 150 x 150 input at stride 3 with 30 initialization and 100 refinement iterations took 139.7 s (1 timing, results/preflight/timing-r100.log). The paper's 1000 refinement iterations do not fit the time box.
- The archive ships released edge maps (edges_NNN.png) for blobs and the junction images only; squares has image files alone. Images are 151 x 151 for blobs and 55 x 55 for the junction images. This study uses the 200 images with released edge maps.
- No released boundary outputs, logs or checkpoints, so a released-output replay is not possible. The baseline must be run.

## Weakness

The comparison methods in Figure 7 are general-purpose detectors (gPb, HED) and one learned junction detector. None is a smoothed-gradient detector whose smoothing scale is tuned for the noise level, which is the simplest equally informed control. On the development slice (10 images: blobs and junction images, indices 0 to 4) a Gaussian gradient with sigma 3 scored F = 0.720 at 0 dB and 0.980 at 8 dB with a 2-pixel tolerance (results/preflight/dev-gradient.json). That is close to the 0.75 read off Figure 7 for the field of junctions, under a different metric setting, so the size of the paper's margin over a tuned classical control is open.

## Prior work

The paper itself evaluates against gPb, HED and Ofir et al., with and without BM3D. The supplement studies stride and correlated (Perlin) noise. In the sections read, no comparison against a noise-tuned smoothed gradient was found, and no ablation of the boundary consistency weight lambda_B on the F-score curve was found. Later work was not searched (quick depth).

## Outcomes

- Useful: a paired per-image F difference with a 95% interval that excludes zero, either way, for the field of junctions against the tuned gradient at 0 dB; and a mechanism check showing whether lambda_B carries the low-SNR result.
- Tie: the interval sits inside plus or minus 0.03.
- Failure: the field of junctions run does not finish, or the interval is wider than 0.10 so neither direction nor a tie can be told apart.
