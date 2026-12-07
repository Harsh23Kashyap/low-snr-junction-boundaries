"""Independent validator for results/primary.json.

Recomputes every reported number from the saved field-of-junctions maps, the released
images and PROTOCOL.md. Does not import anything from src/ or scripts/.
Usage: python validate/validate_primary.py <results.json> <run_dir> <out.json>
"""
import copy
import gzip
import hashlib
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage
from skimage.morphology import skeletonize

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "..", "..", "cache", "papers", "foj", "foj_data")
DATA_ZIP_SHA = "b946809aa35fd5db94a9d3a881b47388307b2d6febcdd545fb16e7a9419dbcc8"
CATS = ["blobs", "voronoi"]
DEV = list(range(0, 5))
EVAL = list(range(50, 70))
GRID = [0.02 + 0.02 * k for k in range(49)]
TOL = 2
SIGMA = 3.0
ARMS = {0: ["gradient", "foj", "foj_no_bc"], 8: ["gradient", "foj"]}
LAMBDA = {"foj": 0.5, "foj_no_bc": 0.0}
ABS = 1e-9


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load(cat, i):
    img = np.asarray(Image.open(os.path.join(DATA, cat, f"img_{i:03d}.png")).convert("L"), dtype=np.float64) / 255.0
    gt = np.asarray(Image.open(os.path.join(DATA, cat, f"edges_{i:03d}.png")).convert("L")) > 127
    # PROTOCOL.md: blobs 151 -> 150, voronoi 55 -> 54 (top-left kept)
    side = {"blobs": 150, "voronoi": 54}[cat]
    return img[:side, :side], gt[:side, :side]


def seed(ci, psnr, i):
    return 100000 * ci + 1000 * psnr + i


def to_unit(m):
    m = m - m.min()
    return m / m.max() if m.max() > 0 else m


def gradient(cat, ci, i, psnr):
    clean, gt = load(cat, i)
    noisy = clean + 10.0 ** (-psnr / 20.0) * np.random.default_rng(seed(ci, psnr, i)).standard_normal(clean.shape)
    return to_unit(ndimage.gaussian_gradient_magnitude(noisy, SIGMA)), gt


def counts(soft, gt, t):
    det = skeletonize(soft >= t)
    hit_det = int((det & (ndimage.distance_transform_edt(~gt) <= TOL)).sum())
    hit_gt = int((gt & (ndimage.distance_transform_edt(~det) <= TOL)).sum()) if det.any() else 0
    return np.array([hit_det, int(det.sum()), hit_gt, int(gt.sum())])


def prf(c):
    p = c[0] / c[1] if c[1] else 0.0
    r = c[2] / c[3] if c[3] else 0.0
    return (2 * p * r / (p + r) if p + r else 0.0), p, r


def maps_for(arm, psnr, idx, run_dir):
    out = []
    for ci, cat in enumerate(CATS):
        for i in idx:
            if arm == "gradient":
                out.append(gradient(cat, ci, i, psnr))
            else:
                out.append((np.load(os.path.join(run_dir, "maps", f"{arm}_{cat}_{i:03d}_psnr{psnr}.npy")), load(cat, i)[1]))
    return out


def recompute(run_dir):
    rec = {}
    for psnr, arms in ARMS.items():
        block = {}
        for arm in arms:
            dev = maps_for(arm, psnr, DEV, run_dir)
            best_f, best_t = -1.0, None
            for t in GRID:
                f = prf(sum(counts(m, g, t) for m, g in dev))[0]
                if f > best_f:
                    best_f, best_t = f, t
            ev = maps_for(arm, psnr, EVAL, run_dir)
            per = [counts(m, g, best_t) for m, g in ev]
            f, p, r = prf(sum(per))
            block[arm] = {"dev_threshold": best_t, "pooled_f": f, "precision": p, "recall": r,
                          "per_image_f": [prf(c)[0] for c in per]}
        for name, x, y in (("foj_minus_gradient", "foj", "gradient"), ("foj_minus_no_bc", "foj", "foj_no_bc")):
            if y not in block:
                continue
            d = np.array(block[x]["per_image_f"]) - np.array(block[y]["per_image_f"])
            boots = np.random.default_rng(20261202).choice(d, size=(10000, d.size), replace=True).mean(axis=1)
            block[name] = {"n": int(d.size), "mean": float(d.mean()),
                           "ci95": [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))],
                           "wins": int((d > 0).sum()), "losses": int((d < 0).sum())}
        rec[str(psnr)] = block
    return rec


def compare(reported, mine):
    """Return a list of (name, ok, detail) comparing a reported record against the recomputation."""
    out = []
    coh = reported.get("cohort", {})
    out.append(("cohort membership", coh.get("categories") == CATS and coh.get("dev_indices") == DEV
                and coh.get("eval_indices") == EVAL, str(coh)))
    out.append(("dev and eval disjoint", not set(coh.get("dev_indices", [])) & set(coh.get("eval_indices", [])), ""))
    st = reported.get("settings", {})
    out.append(("settings", st.get("sigma") == SIGMA and st.get("tolerance_px") == TOL
                and st.get("refine_iters") == 100 and st.get("stride") == 3, str(st)))
    rb = reported.get("by_psnr", {})
    out.append(("psnr blocks and arms", sorted(rb) == sorted(mine)
                and all(set(rb[p]) == set(mine[p]) for p in mine if p in rb), str({p: sorted(v) for p, v in rb.items()})))
    for p, block in mine.items():
        for arm, vals in block.items():
            got = rb.get(p, {}).get(arm, {})
            for key, want in vals.items():
                have = got.get(key)
                if isinstance(want, list):
                    ok = isinstance(have, list) and len(have) == len(want) and all(abs(a - b) <= ABS for a, b in zip(have, want))
                elif isinstance(want, int) and not isinstance(want, bool):
                    ok = have == want
                else:
                    ok = have is not None and abs(have - want) <= ABS
                out.append((f"{p} dB {arm}.{key}", ok, f"reported {have if not isinstance(have, list) else len(have)}; "
                             f"recomputed {want if not isinstance(want, list) else len(want)}"))
        if "foj_minus_gradient" in block:
            c = block["foj_minus_gradient"]
            out.append((f"{p} dB wins + losses <= n", c["wins"] + c["losses"] <= c["n"], ""))
            d = np.array(block["foj"]["per_image_f"]) - np.array(block["gradient"]["per_image_f"])
            out.append((f"{p} dB mean equals mean of per-image differences", abs(d.mean() - c["mean"]) <= ABS, ""))
    return out


def run_artifacts(run_dir):
    out = []
    names = sorted(f[:-4] for f in os.listdir(os.path.join(run_dir, "maps")) if f.endswith(".npy"))
    expect = sorted(f"{arm}_{cat}_{i:03d}_psnr{p}" for p, arms in ARMS.items() for arm in arms if arm != "gradient"
                    for cat in CATS for i in DEV + EVAL)
    out.append(("150 expected maps present, no extras", names == expect, f"{len(names)} maps, {len(expect)} expected"))
    prog = [json.loads(line) for line in open(os.path.join(run_dir, "progress.jsonl"))]
    out.append(("progress log: one success per map", sorted(r["map"] for r in prog) == expect
                and all(r["returncode"] == 0 for r in prog), f"{len(prog)} lines"))
    bad = []
    for n in expect:
        with gzip.open(os.path.join(run_dir, "receipts", n + ".json.gz"), "rt") as f:
            r = json.load(f)
        cmd = r["cmd"]
        arm = "foj_no_bc" if n.startswith("foj_no_bc_") else "foj"
        cat, i, p = n[len(arm) + 1:].split("_")
        ci, i, p = CATS.index(cat), int(i), int(p[4:])
        arg = dict(zip(cmd[2::2], cmd[3::2]))
        if (r["returncode"] != 0 or arg.get("--category") != cat or int(arg.get("--index", -1)) != i
                or float(arg.get("--psnr", -1)) != p or int(arg.get("--noise-seed", -1)) != seed(ci, p, i)
                or float(arg.get("--lambda-boundary", -1)) != LAMBDA[arm] or arg.get("--refine-iters") != "100"
                or not arg.get("--out", "").endswith(f"/maps/{n}.npy")):
            bad.append(n)
        m = np.load(os.path.join(run_dir, "maps", n + ".npy"))
        side = 150 if cat == "blobs" else 54
        if m.shape != (side, side) or not np.isfinite(m).all() or m.min() != 0 or abs(m.max() - 1) > 1e-12:
            bad.append(n + " (map shape or range)")
    out.append(("receipts match file names, seed rule, lambda_B, iterations; maps in [0, 1]", not bad, ", ".join(bad[:5])))
    return out


def corruptions(reported):
    def swap(r):
        r["by_psnr"]["0"]["foj"]["per_image_f"][0], r["by_psnr"]["0"]["foj"]["per_image_f"][1] = \
            r["by_psnr"]["0"]["foj"]["per_image_f"][1], r["by_psnr"]["0"]["foj"]["per_image_f"][0]

    def score(r):
        r["by_psnr"]["0"]["foj_minus_gradient"]["mean"] += 0.001

    def member(r):
        r["cohort"]["eval_indices"][0] = 4

    def flip(r):
        b = r["by_psnr"]["0"]
        b["foj"], b["gradient"] = b["gradient"], b["foj"]

    def count(r):
        r["by_psnr"]["0"]["foj_minus_gradient"]["wins"] += 1

    return [("reorder two per-image scores", swap), ("change the primary mean by 0.001", score),
            ("replace an evaluation image with a development image", member),
            ("swap method labels foj and gradient", flip), ("change the win count", count)]


def main(results_path, run_dir, out_path):
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    reported = json.load(open(results_path))
    mine = recompute(run_dir)
    checks = []
    zp = os.path.join(DATA, "..", "foj_data.zip")
    checks.append(("dataset zip sha256", os.path.exists(zp) and sha256(zp) == DATA_ZIP_SHA, ""))
    checks += run_artifacts(run_dir)
    checks += compare(reported, mine)
    ctests = []
    for name, fn in corruptions(reported):
        bad = copy.deepcopy(reported)
        fn(bad)
        ctests.append({"name": name, "rejected": not all(ok for _, ok, _ in compare(bad, mine))})
    maps_hash = hashlib.sha256()
    for f in sorted(os.listdir(os.path.join(run_dir, "maps"))):
        maps_hash.update(f.encode() + sha256(os.path.join(run_dir, "maps", f)).encode())
    rec = {"validator": "validate/validate_primary.py",
           "inputs": {os.path.relpath(results_path, PKG): sha256(results_path),
                      os.path.relpath(run_dir, PKG) + "/maps (sha256 over sorted name+file hashes)": maps_hash.hexdigest()},
           "passed": all(ok for _, ok, _ in checks) and all(t["rejected"] for t in ctests),
           "checks": [{"name": n, "ok": bool(ok), "detail": d} for n, ok, d in checks],
           "corruption_tests": ctests,
           "recomputed": {"primary_endpoint": mine["0"]["foj_minus_gradient"]["mean"],
                          "primary_ci95": mine["0"]["foj_minus_gradient"]["ci95"],
                          "primary_wins_losses": [mine["0"]["foj_minus_gradient"]["wins"], mine["0"]["foj_minus_gradient"]["losses"]],
                          "mechanism_mean": mine["0"]["foj_minus_no_bc"]["mean"],
                          "secondary_8db_mean": mine["8"]["foj_minus_gradient"]["mean"]}}
    with open(out_path, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"passed": rec["passed"], "failed": [c["name"] for c in rec["checks"] if not c["ok"]],
                      "corruptions": ctests, "recomputed": rec["recomputed"]}, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
