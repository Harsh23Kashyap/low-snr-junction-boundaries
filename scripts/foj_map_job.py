"""Compute one field-of-junctions boundary map and save it; refuses to overwrite."""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import foj_eval as fe

ap = argparse.ArgumentParser()
ap.add_argument("--category", required=True)
ap.add_argument("--index", type=int, required=True)
ap.add_argument("--psnr", type=float, required=True)
ap.add_argument("--noise-seed", type=int, required=True)
ap.add_argument("--lambda-boundary", type=float, required=True)
ap.add_argument("--refine-iters", type=int, required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()
if os.path.exists(a.out):
    sys.exit(f"refusing to overwrite {a.out}")
clean, _ = fe.load_pair(a.category, a.index)
noisy = fe.add_noise(clean, a.psnr, a.noise_seed)
m = fe.foj_map(noisy, fe.foj_opts(stride=3, lambda_boundary=a.lambda_boundary, refine_iters=a.refine_iters), seed=0)
os.makedirs(os.path.dirname(a.out), exist_ok=True)
with open(a.out, "xb") as f:
    np.save(f, m)
