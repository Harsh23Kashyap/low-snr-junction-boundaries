# Feasibility

## Tools

- Python 3.12 managed by uv 0.11.31; lockfile environment/uv.lock (sha256 1a2b10d936290316bc49f37b67047f6e1a5c724c18a66de49746629f2508b1eb).
- Pins: torch 2.5.1, numpy 2.1.3, scipy 1.14.1, scikit-image 0.24.0, pillow 11.0.0, pytest 8.3.3.
- Install command used: `cd environment && UV_CACHE_DIR=<repo>/cache/uv uv sync`.
- Machine: Apple M4 Pro, macOS 26.7.3, CPU only (no CUDA, so the released code picks the CPU device).

## Inputs

- Code: https://github.com/dorverbin/fieldofjunctions at commit 1b743a84ecb577117b3b672654404c04a6a1a24e, no license, cloned to private/third_party/fieldofjunctions (git metadata removed). Read before running: field_of_junctions.py (480 lines) and utils.py (55 lines) do tensor math only, no file, network or process calls. The public runner imports it from private/ at run time and copies none of it.
- Data: foj_data.zip, sha256 b946809aa35fd5db94a9d3a881b47388307b2d6febcdd545fb16e7a9419dbcc8, unpacked in the shared cache. Contents found: blobs (100 img, 100 edges, 100 junctions, 151 x 151), squares (100 img only, 55 x 55 RGB), voronoi (100 img, 100 edges, 100 junctions, 55 x 55). This corrects the earlier note of 300 images at 151 x 151. The study uses blobs and voronoi because they ship edge maps.

## Preflight results

- Timing: one 150 x 150 input, stride 3, R 21, 30 initialization and 100 refinement iterations: 139.7 s (1 run). The run read the edge map edges_000.png as input by mistake, so its F-score (0.564) is not a result; the timing holds for an input of that size.
- Development slice, Gaussian gradient, 10 images, 2-pixel tolerance, pooled F at the best threshold: 0 dB sigma 1, 2, 3 gave 0.288, 0.572, 0.720; 8 dB gave 0.688, 0.944, 0.980. Per-image standard deviation 0.031 to 0.084 (results/preflight/dev-gradient.json).
- Unit tests: 8 of 8 pass (`environment/.venv/bin/python -m pytest -q tests`).

## Settings forced by the machine

Stride 3 instead of 1, 100 refinement iterations instead of 1000, images cropped to 150 x 150 and 54 x 54 so stride 3 tiles exactly. Estimated sealed run cost: 120 field-of-junctions maps; about 60 at 150 x 150 near 140 s each is about 2.3 hours, plus the 54 x 54 maps (untimed, fewer patches).
