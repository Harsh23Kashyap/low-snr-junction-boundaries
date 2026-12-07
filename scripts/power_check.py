"""Discriminating-power check from the development-slice spread: 95% half-width of a paired mean difference."""
import json
import math

dev = json.load(open("results/preflight/dev-gradient.json"))
sd_single = dev["psnr0_sigma3"]["per_image_sd"]
sd_diff = sd_single * math.sqrt(2)  # assumes the two methods' per-image F are uncorrelated (conservative)
out = {"per_image_sd_dev_gradient_0dB": sd_single, "assumed_paired_diff_sd": round(sd_diff, 3),
       "half_width_95": {str(n): round(1.96 * sd_diff / math.sqrt(n), 3) for n in (10, 20, 40, 60)},
       "dev_gap_reported_minus_gradient": round(0.75 - dev["psnr0_sigma3"]["f"], 3)}
print(json.dumps(out, indent=1))
