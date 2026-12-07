"""Clean rerun into a new directory: the full gradient control, and field-of-junctions maps for the names given.

Usage: python -B scripts/rerun_clean.py <run_dir> [map_name ...]
The full field-of-junctions rerun (150 maps, several CPU hours) passes every map name.
"""
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import run_study as rs
from prt import integrity

fe = rs.fe


def main(run_dir, names):
    if os.path.exists(run_dir):
        sys.exit(f"refusing to reuse {run_dir}")
    changed = integrity.check_seal(PKG)
    if changed:
        sys.exit(f"seal check failed: {changed}")
    os.makedirs(os.path.join(run_dir, "maps"))
    sealed = json.load(open(os.path.join(PKG, "results", "primary.json")))["by_psnr"]
    out = {"gradient": {}, "foj_maps": {}}
    for psnr in rs.PSNRS:
        dev = rs.gradient_maps(rs.DEV, psnr)
        t = fe.best_threshold_f(dev, rs.TOL)[1]
        ev = rs.gradient_maps(rs.EVAL, psnr)
        per = [fe.image_f(m, g, t, rs.TOL) for m, g in ev]
        f, p, r = fe.fscore([fe.pr_counts(m, g, t, rs.TOL) for m, g in ev])
        out["gradient"][f"{psnr:g}"] = {"dev_threshold": t, "pooled_f": f, "precision": p, "recall": r, "per_image_f": per}
    order = [(ci, cat, i) for ci, cat, i in rs.images(rs.EVAL)]
    for name in names:
        arm = "foj_no_bc" if name.startswith("foj_no_bc_") else "foj"
        cat, i, p = name[len(arm) + 1:].split("_")
        ci, i, psnr = fe.CATEGORIES.index(cat), int(i), float(p[4:])
        dest = os.path.join(run_dir, "maps", name + ".npy")
        cmd = [sys.executable, "-B", os.path.join(PKG, "scripts", "foj_map_job.py"), "--category", cat, "--index", str(i),
               "--psnr", str(psnr), "--noise-seed", str(rs.noise_seed(ci, i, psnr)), "--lambda-boundary", str(rs.ARMS[arm]),
               "--refine-iters", str(rs.REFINE), "--out", dest]
        rec = integrity.run_with_receipt(cmd, os.path.join(run_dir, "receipts", name + ".json.gz"), cwd=PKG, timeout=3600)
        if rec["returncode"] != 0:
            sys.exit(f"map job failed: {name}; receipt kept")
        gt = fe.load_pair(cat, i)[1]
        t = sealed[f"{psnr:g}"][arm]["dev_threshold"]
        ref = np.load(os.path.join(PKG, "results", "runs", "sealed-1", "maps", name + ".npy"))
        new = np.load(dest)
        out["foj_maps"][name] = {"image_f": fe.image_f(new, gt, t, rs.TOL),
                                 "sealed_image_f": sealed[f"{psnr:g}"][arm]["per_image_f"][order.index((ci, cat, i))],
                                 "max_abs_map_diff": float(np.abs(new - ref).max()), "seconds": rec["seconds"]}
    with integrity.open_new(os.path.join(run_dir, "rerun-values.json")) as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
