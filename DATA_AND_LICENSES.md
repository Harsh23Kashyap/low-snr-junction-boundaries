# Data and licenses

| Item | Source | License | In this package |
|---|---|---|---|
| Paper, arXiv 2011.13866v3 | https://arxiv.org/abs/2011.13866 | arXiv distribution | Cited only; PDF kept out of public files |
| Synthetic dataset foj_data.zip (626,086 bytes, sha256 b946809aa35fd5db94a9d3a881b47388307b2d6febcdd545fb16e7a9419dbcc8) | http://vision.seas.harvard.edu/foj/dataset/foj_data.zip | None stated | Not redistributed; download step in environment/README.md |
| Field of junctions code, commit 1b743a84ecb577117b3b672654404c04a6a1a24e | https://github.com/dorverbin/fieldofjunctions | None (no license file) | Not included; cloned privately for the runs |
| Saved boundary maps and scores (results/runs/sealed-1, results/*.json) | Our runs | MIT | Included |
| Our code (src/, scripts/, tests/, validate/, website/) | This package | MIT (LICENSE) | Included |
| Python dependencies | PyPI, pinned in environment/uv.lock | BSD-3-Clause and MIT, see THIRD_PARTY_NOTICES.md | Not included |

The saved maps are outputs of the upstream code applied to the released images. They contain no image pixels from the dataset, but they are derived from it; if the authors object, remove results/runs/ and the site's map PNGs.
