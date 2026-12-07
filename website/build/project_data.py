"""Write public/data.json and public/maps/*.png from validated results only.

Fails if the validation did not pass, if results/primary.json or any saved map changed after it, or if a map is missing.
Standard library only, so the build needs no numpy: the .npy reader handles the one format the runner writes.
"""
import ast
import hashlib
import json
import os
import struct
import zlib

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PUBLIC = os.path.join(os.path.dirname(__file__), "..", "public")
OUT = os.path.join(PUBLIC, "data.json")
MAPS = os.path.join(PKG, "results", "runs", "sealed-1", "maps")
PAPER_RGB = (244, 242, 238)
INK_RGB = (29, 25, 87)


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def read_npy(path):
    raw = open(path, "rb").read()
    assert raw[:6] == b"\x93NUMPY", f"{path} is not .npy"
    major = raw[6]
    hlen = struct.unpack("<H", raw[8:10])[0] if major == 1 else struct.unpack("<I", raw[8:12])[0]
    start = 10 if major == 1 else 12
    header = ast.literal_eval(raw[start:start + hlen].decode("latin1"))
    assert header["descr"] == "<f8" and not header["fortran_order"], f"{path}: unexpected {header}"
    h, w = header["shape"]
    body = raw[start + hlen:]
    vals = struct.unpack(f"<{h * w}d", body[:8 * h * w])
    return h, w, vals


def write_png(path, h, w, vals):
    rows = bytearray()
    for y in range(h):
        rows.append(0)
        for x in range(w):
            v = min(1.0, max(0.0, vals[y * w + x]))
            rows.extend(round(p + (i - p) * v) for p, i in zip(PAPER_RGB, INK_RGB))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def maps_dir_hash():
    digest = hashlib.sha256()
    for f in sorted(os.listdir(MAPS)):
        digest.update(f.encode() + sha256(os.path.join(MAPS, f)).encode())
    return digest.hexdigest()


def check_validation():
    rec = json.load(open(os.path.join(PKG, "results", "primary-validation.json")))
    assert rec["passed"] is True, "primary validation did not pass"
    for rel, digest in rec["inputs"].items():
        if rel.endswith("(sha256 over sorted name+file hashes)"):
            assert maps_dir_hash() == digest, "saved maps changed after validation"
        else:
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after validation"
    return rec


def r3(x):
    return round(x, 3)


def build_cases(primary):
    cats = primary["cohort"]["categories"]
    idx = primary["cohort"]["eval_indices"]
    p0, p8 = primary["by_psnr"]["0"], primary["by_psnr"]["8"]
    os.makedirs(os.path.join(PUBLIC, "maps"), exist_ok=True)
    cases = []
    for k, (cat, i) in enumerate((c, i) for c in cats for i in idx):
        cid = f"{cat}_{i:03d}"
        maps = {}
        for key, stem in (("foj_0", f"foj_{cid}_psnr0"), ("no_bc_0", f"foj_no_bc_{cid}_psnr0"), ("foj_8", f"foj_{cid}_psnr8")):
            src = os.path.join(MAPS, stem + ".npy")
            h, w, vals = read_npy(src)
            write_png(os.path.join(PUBLIC, "maps", stem + ".png"), h, w, vals)
            maps[key] = {"png": f"maps/{stem}.png", "npy": f"results/runs/sealed-1/maps/{stem}.npy", "npy_sha256": sha256(src), "size": [h, w]}
        f0 = {arm: p0[arm]["per_image_f"][k] for arm in ("foj", "gradient", "foj_no_bc")}
        f8 = {arm: p8[arm]["per_image_f"][k] for arm in ("foj", "gradient")}
        cases.append({
            "id": cid, "category": cat, "position": k,
            "f0": {a: r3(v) for a, v in f0.items()}, "f8": {a: r3(v) for a, v in f8.items()},
            "diff0": r3(f0["foj"] - f0["gradient"]), "diff0_no_bc": r3(f0["foj"] - f0["foj_no_bc"]),
            "diff8": r3(f8["foj"] - f8["gradient"]), "maps": maps,
        })
    return cases


def main():
    rec = check_validation()
    primary = json.load(open(os.path.join(PKG, "results", "primary.json")))
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
        "validation": {"validator": rec["validator"], "passed": rec["passed"], "inputs": rec["inputs"]},
        "settings": primary["settings"],
        "thresholds": {p: {a: r3(primary["by_psnr"][p][a]["dev_threshold"]) for a in primary["by_psnr"][p] if "dev_threshold" in primary["by_psnr"][p][a]} for p in ("0", "8")},
        "cases": build_cases(primary),
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), "with", len(data["cases"]), "cases")


if __name__ == "__main__":
    main()
