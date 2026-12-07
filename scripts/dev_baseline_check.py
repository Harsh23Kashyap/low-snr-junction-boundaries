"""Development-slice F per method and PSNR, read from the sealed run's saved maps.

The sealed runner records only the development thresholds, so this reads the same
maps and computes the pooled F that BASELINE_FIDELITY.md checks. Writes a new file only.
"""
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import foj_eval as fe
import run_study as rs

run_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "runs", "sealed-1")
out = os.path.join(PKG, "results", "dev-baseline-check.json")
rec = {"run_dir": os.path.relpath(run_dir, PKG), "tolerance_px": rs.TOL, "by_psnr": {}}
for psnr in rs.PSNRS:
    block = {}
    for arm in ("gradient",) + rs.ARMS_AT[psnr]:
        pairs = []
        for ci, cat, i in rs.images(rs.DEV):
            clean, gt = fe.load_pair(cat, i)
            if arm == "gradient":
                m = fe.gradient_map(fe.add_noise(clean, psnr, rs.noise_seed(ci, i, psnr)), rs.SIGMA)
            else:
                m = np.load(os.path.join(run_dir, "maps", f"{arm}_{cat}_{i:03d}_psnr{psnr:g}.npy"))
            pairs.append((m, gt))
        f, t, p, r = fe.best_threshold_f(pairs, rs.TOL)
        block[arm] = {"n_images": len(pairs), "pooled_f": f, "threshold": t, "precision": p, "recall": r}
    rec["by_psnr"][f"{psnr:g}"] = block
with open(out, "x") as fh:
    json.dump(rec, fh, indent=1)
print(json.dumps(rec["by_psnr"], indent=1))
