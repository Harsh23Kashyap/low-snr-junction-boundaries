"""Development slice: Gaussian-gradient baseline F-scores (indices 0 to 4 of blobs and voronoi) at 0 and 8 dB."""
import json
import sys

import numpy as np

sys.path.insert(0, "src")
import foj_eval as fe

out = {}
for psnr in (0.0, 8.0):
    for sigma in (1.0, 2.0, 3.0):
        pairs = []
        for ci, cat in enumerate(fe.CATEGORIES):
            for i in range(5):
                clean, gt = fe.load_pair(cat, i)
                noisy = fe.add_noise(clean, psnr, seed=1000 * ci + i)
                pairs.append((fe.gradient_map(noisy, sigma), gt))
        f, t, p, r = fe.best_threshold_f(pairs, tol=2)
        per = [fe.image_f(m, g, t, 2) for m, g in pairs]
        out[f"psnr{psnr:g}_sigma{sigma:g}"] = {"n": len(pairs), "f": round(f, 3), "threshold": t, "precision": round(p, 3),
                                              "recall": round(r, 3), "per_image_sd": round(float(np.std(per, ddof=1)), 3)}
print(json.dumps(out, indent=1))
