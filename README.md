# Field of junctions at 0 dB: a sealed rerun against a tuned gradient

An independent study of "Field of Junctions: Extracting Boundary Structure at Low SNR" (Dor Verbin and Todd Zickler, ICCV 2021, arXiv 2011.13866v3); not affiliated with or endorsed by its authors.

Built by Harsh Kashyap.

## Question

At 0 dB PSNR, does the field of junctions find boundaries better than a Gaussian-gradient detector tuned on a separate development slice, when both are scored the same way on the paper's released synthetic images?

## Finding

On 40 released images (20 blobs, 20 voronoi) at 0 dB, the mean paired per-image boundary F difference (field of junctions minus tuned gradient) is 0.045, 95% bootstrap interval 0.021 to 0.070. The field of junctions won on 27 of 40 images and lost on 13. The lower bound is above 0, so the target written in PROTOCOL.md before the run is met.

Control beside it, pooled F over the same 40 images: field of junctions 0.777, tuned gradient (sigma 3) 0.726, field of junctions with the boundary consistency weight set to 0 at 0.696. Most of the gain is precision (0.893 against 0.778); recall is close (0.687 against 0.680).

At 8 dB the difference is 0.024 (0.008 to 0.040, 27 of 40 wins).

## What was reproduced, extended and built

- Reproduced: the paper's field-of-junctions boundary maps on the released images, at reduced settings. On a 10-image development slice the pooled F is 0.784 at 0 dB, inside the tolerance written before the run; the paper's Figure 7 shows about 0.75 (read by eye).
- Extended and measured: a tuned gradient control, a lambda_B 0 ablation (0.071 lower per-image F, 33 of 40 losses for the ablation), and an 8 dB secondary contrast.
- Built: a static site (website/) with a 40-frame bench of our saved maps, a compare view and a per-case export with a checker.

## Evidence labels

- Primary result: actual local execution, with separately implemented local validation (validate/validate_primary.py recomputed every field of results/primary.json to within 1e-9 and rejected 5 of 5 planted corruptions).
- Protocol: locally frozen (results/freeze.json, 7 files).
- Clean rerun: partial. The gradient control reran in full (100 of 100 image scores matched); 4 of 150 field-of-junctions maps reran and matched bit for bit; 146 are unrun.
- Site: locally QA checked. Hosted site: awaiting deployment.

## Install and run

From this folder, CPU only, no credentials:

1. Environment: `cd environment && uv sync` (Python 3.12, torch 2.5.1 CPU, pinned in uv.lock).
2. Data: download http://vision.seas.harvard.edu/foj/dataset/foj_data.zip, check sha256 b946809aa35fd5db94a9d3a881b47388307b2d6febcdd545fb16e7a9419dbcc8, unzip to `../../cache/papers/foj/foj_data`. The images are not redistributed here.
3. Upstream code: clone https://github.com/dorverbin/fieldofjunctions at commit 1b743a84ecb577117b3b672654404c04a6a1a24e into `private/third_party/fieldofjunctions`. It has no license, so it is not included.
4. Tests: `environment/.venv/bin/python -B -m pytest -q tests` (8 tests).
5. Validator: `environment/.venv/bin/python -B validate/validate_primary.py results/primary.json results/runs/sealed-1 "$(mktemp -d)/primary-validation.json"`.
6. Full run (about 3 CPU hours): `environment/.venv/bin/python scripts/run_study.py`. Clean rerun of chosen maps: `environment/.venv/bin/python -B scripts/rerun_clean.py <new run dir> <map names>`.
7. Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (binds 127.0.0.1).

## Limits

- Pixel edge maps with a 2-pixel tolerance, not the paper's sub-pixel metric.
- Stride 3 and 100 refinement iterations, not stride 1 and 1000.
- Blobs and voronoi only; the squares images have no released edge maps.
- The control is a Gaussian gradient, not gPb, HED or Ofir et al., so this says nothing about the paper's ordering against those detectors.
- One noise draw per image and one torch seed. At 8 dB the blobs difference is only 0.004.

## Licenses and credits

Our code and text: MIT (LICENSE). The paper, the released dataset and the upstream code belong to their authors; the dataset and code carry no license, so neither is copied here. See DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
