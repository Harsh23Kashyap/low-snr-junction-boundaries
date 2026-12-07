# Ideas

## Candidates

1. Tuned classical control. Compare the field of junctions with a Gaussian-gradient detector whose sigma is chosen on a development slice at each noise level, on the released edge maps, paired per image.
2. Boundary consistency ablation. Set lambda_B to 0 (no boundary consistency) and measure the change in F at 0 dB. If the consistency term is what keeps boundaries clean at low SNR, F should drop.
3. Stride under a CPU budget. Compare stride 3 and stride 5 at a fixed wall-clock budget. Lower priority: the supplement already reports stride effects.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: the paper itself (Verbin and Zickler, ICCV 2021, arXiv 2011.13866v3), whose Figure 7 and supplement stride study are the nearest existing comparisons; Ofir et al., the strongest non-learned comparison in Figure 7, is the closest prior method named there.

## Chosen hypothesis

Candidates 1 and 2 together. Hypothesis: at 0 dB the field of junctions (lambda_B = 0.5) beats a dev-tuned Gaussian gradient (sigma 3) in per-image F, and the boundary consistency term accounts for the gain, so removing it (lambda_B = 0) lowers F at 0 dB. The ablation runs at 0 dB only, to keep the run near 3 CPU hours.

Outcomes that can be told apart:
- Supported: field of junctions minus gradient at 0 dB has a 95% interval above 0, and the lambda_B ablation drop at 0 dB has an interval above 0.
- Control matches: the first interval lies within plus or minus 0.03 (tie with the tuned gradient).
- Mechanism not supported: the field of junctions beats the gradient but the ablation interval contains 0.
- Refuted: the first interval lies below 0.
