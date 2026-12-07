# Environment

Fresh machine setup, from the package folder:

1. Install uv (0.11 or later) and let it fetch Python 3.12.
2. `cd environment && uv sync` installs the pinned packages from uv.lock into environment/.venv.
3. Download http://vision.seas.harvard.edu/foj/dataset/foj_data.zip, check sha256 b946809aa35fd5db94a9d3a881b47388307b2d6febcdd545fb16e7a9419dbcc8, and unzip it to ../../cache/papers/foj/foj_data.
4. Clone https://github.com/dorverbin/fieldofjunctions at commit 1b743a84ecb577117b3b672654404c04a6a1a24e into private/third_party/fieldofjunctions. It has no license; keep it private.
5. `environment/.venv/bin/python -m pytest -q tests`.

CPU only. No credentials are needed or read.
