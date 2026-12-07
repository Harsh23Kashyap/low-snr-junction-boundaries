"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    data = json.load(open(os.path.join(DIST, "data.json")))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    primary = json.load(open(os.path.join(PKG, "results", "primary.json")))
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs")
    if data["settings"] != primary["settings"]:
        problems.append("settings differ")
    cats, idx = primary["cohort"]["categories"], primary["cohort"]["eval_indices"]
    expect_ids = [f"{c}_{i:03d}" for c in cats for i in idx]
    if [c["id"] for c in data["cases"]] != expect_ids:
        problems.append("case list differs from the cohort")
    for k, case in enumerate(data["cases"]):
        for psnr, key, arms in (("0", "f0", ("foj", "gradient", "foj_no_bc")), ("8", "f8", ("foj", "gradient"))):
            for arm in arms:
                if abs(case[key][arm] - primary["by_psnr"][psnr][arm]["per_image_f"][k]) > 0.0005:
                    problems.append(f"{case['id']} {key} {arm} differs")
        p0 = primary["by_psnr"]["0"]
        if abs(case["diff0"] - (p0["foj"]["per_image_f"][k] - p0["gradient"]["per_image_f"][k])) > 0.0005:
            problems.append(f"{case['id']} diff0 differs")
        for m in case["maps"].values():
            if sha256(os.path.join(PKG, m["npy"])) != m["npy_sha256"]:
                problems.append(f"{m['npy']} hash differs")
            if not os.path.exists(os.path.join(DIST, m["png"])):
                problems.append(f"{m['png']} missing from dist")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['cases'])} cases, {len(data['claims'])} claims)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
