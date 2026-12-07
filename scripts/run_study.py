"""Sealed runner: development thresholds, then the evaluation cohort, then the primary endpoint."""
import argparse
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import foj_eval as fe
from prt import integrity

DEV = list(range(0, 5))
EVAL = list(range(50, 70))
PSNRS = (0.0, 8.0)
SIGMA = 3.0
TOL = 2
REFINE = 100
ARMS = {"foj": 0.5, "foj_no_bc": 0.0}
ARMS_AT = {0.0: ("foj", "foj_no_bc"), 8.0: ("foj",)}


def noise_seed(ci, index, psnr):
    return 100000 * ci + 1000 * int(psnr) + index


def images(indices):
    return [(ci, cat, i) for ci, cat in enumerate(fe.CATEGORIES) for i in indices]


def foj_maps(run_dir, arm, indices, psnr):
    maps = []
    for ci, cat, i in images(indices):
        name = f"{arm}_{cat}_{i:03d}_psnr{psnr:g}"
        out = os.path.join(run_dir, "maps", name + ".npy")
        if not os.path.exists(out):
            cmd = [sys.executable, os.path.join(PKG, "scripts", "foj_map_job.py"), "--category", cat, "--index", str(i),
                   "--psnr", str(psnr), "--noise-seed", str(noise_seed(ci, i, psnr)), "--lambda-boundary", str(ARMS[arm]),
                   "--refine-iters", str(REFINE), "--out", out]
            rec = integrity.run_with_receipt(cmd, os.path.join(run_dir, "receipts", name + ".json.gz"), cwd=PKG, timeout=3600)
            integrity.append_progress(os.path.join(run_dir, "progress.jsonl"),
                                      {"map": name, "returncode": rec["returncode"], "seconds": rec["seconds"]})
            if rec["returncode"] != 0:
                raise SystemExit(f"map job failed: {name}; receipt kept")
        maps.append((np.load(out), fe.load_pair(cat, i)[1]))
    return maps


def gradient_maps(indices, psnr):
    out = []
    for ci, cat, i in images(indices):
        clean, gt = fe.load_pair(cat, i)
        out.append((fe.gradient_map(fe.add_noise(clean, psnr, noise_seed(ci, i, psnr)), SIGMA), gt))
    return out


def paired_ci(diffs, seed=20261202, n_boot=10000):
    rng = np.random.default_rng(seed)
    d = np.asarray(diffs)
    boots = rng.choice(d, size=(n_boot, d.size), replace=True).mean(axis=1)
    return float(d.mean()), float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", default=os.path.join(PKG, "results", "runs", "sealed-1"))
    a = ap.parse_args(argv)
    changed = integrity.check_seal(PKG)
    if changed:
        raise SystemExit(f"seal check failed: {changed}")
    final = os.path.join(PKG, "results", "primary.json")
    if os.path.exists(final):
        raise SystemExit(f"refusing to overwrite {final}")
    os.makedirs(a.run_dir, exist_ok=True)
    record = {"cohort": {"categories": list(fe.CATEGORIES), "dev_indices": DEV, "eval_indices": EVAL},
              "settings": {"sigma": SIGMA, "tolerance_px": TOL, "refine_iters": REFINE, "stride": 3}, "by_psnr": {}}
    for psnr in PSNRS:
        block = {}
        dev = {"gradient": gradient_maps(DEV, psnr)}
        dev.update({arm: foj_maps(a.run_dir, arm, DEV, psnr) for arm in ARMS_AT[psnr]})
        thresholds = {k: fe.best_threshold_f(v, TOL)[1] for k, v in dev.items()}
        ev = {"gradient": gradient_maps(EVAL, psnr)}
        ev.update({arm: foj_maps(a.run_dir, arm, EVAL, psnr) for arm in ARMS_AT[psnr]})
        per_image = {k: [fe.image_f(m, g, thresholds[k], TOL) for m, g in v] for k, v in ev.items()}
        for k in ev:
            f, p, r = fe.fscore([fe.pr_counts(m, g, thresholds[k], TOL) for m, g in ev[k]])
            block[k] = {"dev_threshold": thresholds[k], "pooled_f": f, "precision": p, "recall": r, "per_image_f": per_image[k]}
        contrasts = {"foj_minus_gradient": ("foj", "gradient"), "foj_minus_no_bc": ("foj", "foj_no_bc")}
        for name, (x, y) in contrasts.items():
            if y not in ev:
                continue
            diffs = [u - v for u, v in zip(per_image[x], per_image[y])]
            mean, lo, hi = paired_ci(diffs)
            block[name] = {"n": len(diffs), "mean": mean, "ci95": [lo, hi], "wins": sum(d > 0 for d in diffs),
                           "losses": sum(d < 0 for d in diffs)}
        record["by_psnr"][f"{psnr:g}"] = block
    with integrity.open_new(final) as f:
        json.dump(record, f, indent=1)


if __name__ == "__main__":
    main()
