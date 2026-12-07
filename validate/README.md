# validate

`validate_primary.py` recomputes every field of results/primary.json from the saved maps, the released images and PROTOCOL.md, without importing src/ or scripts/, and checks 5 planted corruptions are rejected. Needs the dataset in `../../cache/papers/foj/foj_data`.

Run from the package folder: `environment/.venv/bin/python -B validate/validate_primary.py results/primary.json results/runs/sealed-1 "$(mktemp -d)/primary-validation.json"`.
