# scripts

Run from the package folder with `environment/.venv/bin/python`. The field-of-junctions jobs need the upstream code in `private/third_party/fieldofjunctions` and the dataset in `../../cache/papers/foj/foj_data` (see environment/README.md).

- `run_study.py`: the sealed run (150 map jobs, about 3 CPU hours); writes results/primary.json.
- `foj_map_job.py`: one field-of-junctions map; refuses to overwrite.
- `rerun_clean.py <run_dir> [map names]`: clean rerun into a new directory.
- `dev_baseline_check.py`: development-slice F from the saved maps (written after the run).
- `dev_gradient_baseline.py`, `power_check.py`, `preflight_timing.py`: preflight checks before the seal.
