"""Check an exported case record against the shipped data: provenance, claim ids and every value.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
Exit 0 when the record matches, 1 with the reasons when it does not.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_data(path):
    if path:
        return json.load(open(path))
    for cand in (os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")):
        if os.path.exists(cand):
            return json.load(open(cand))
    raise SystemExit("no data.json found; pass its path as the second argument")


def check(rec, data):
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    for key in ("schema", "package_version", "data_sha256"):
        if rec.get(key) != data.get(key):
            problems.append(f"{key} differs from the shipped data")
    known = {c["id"] for c in data["claims"]}
    ids = rec.get("claim_ids") or []
    if not ids or any(i not in known for i in ids):
        problems.append(f"claim ids {ids} are empty or not in the data")
    cases = {c["id"]: c for c in data["cases"]}
    sel, cmp_ = rec.get("selected", {}), rec.get("compared_with", {})
    a, b = cases.get(sel.get("id")), cases.get(cmp_.get("id"))
    if a is None or b is None:
        problems.append("selected or compared case is not in the data")
        return problems
    for key in ("f0", "f8", "diff0", "diff8"):
        if sel.get(key) != a[key]:
            problems.append(f"selected {key} differs")
    if sel.get("map_npy") != a["maps"]["foj_0"]["npy"] or sel.get("map_sha256") != a["maps"]["foj_0"]["npy_sha256"]:
        problems.append("selected map path or hash differs")
    for key in ("f0", "diff0"):
        if cmp_.get(key) != b[key]:
            problems.append(f"compared {key} differs")
    if rec.get("settings") != data.get("settings"):
        problems.append("settings differ")
    return problems


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    rec = json.load(open(sys.argv[1]))
    problems = check(rec, load_data(sys.argv[2] if len(sys.argv) > 2 else None))
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", rec.get("selected", {}).get("id", "?"))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
