# Paper selection

Speed-first rule for this study: at most 2 candidates, take the first that passes the feasibility gate. Candidate 1 passed with conditions, so candidate 2 was only checked for authorship listing and license and was not scored.

## Candidate 1: Field of Junctions: Extracting Boundary Structure at Low SNR

- Venue and year: ICCV 2021. arXiv 2011.13866v3 (2021-11-11).
- Authors: Dor Verbin, Todd Zickler. Both listed as Harvard University in the paper header. Zickler is last author; Verbin was his Ph.D. student (PhD 2022, per the lab people page).
- Open access: https://arxiv.org/abs/2011.13866
- Code: https://github.com/dorverbin/fieldofjunctions (commit 1b743a84ecb577117b3b672654404c04a6a1a24e). No LICENSE file on the default branch (raw LICENSE, LICENSE.md and LICENSE.txt all return 404). Code is used only in private/; public code must reimplement the mechanism.
- Data: synthetic dataset of 300 clean 151 x 151 grayscale PNGs (100 blobs, 100 squares, 100 voronoi junction images), http://vision.seas.harvard.edu/foj/dataset/foj_data.zip, 626,086 bytes, sha256 b946809aa35fd5db94a9d3a881b47388307b2d6febcdd545fb16e7a9419dbcc8. No license stated on the project page or in the archive. Used locally only; not redistributed. The archive holds only clean images, so noise is added locally and ground-truth boundaries are derived from the clean images (the paper used sub-pixel ground truth; this is a setting difference).

### Feasibility gate

- Authorship: pass (Zickler is an author; Harvard affiliation in the paper).
- Access: pass (arXiv PDF and LaTeX source).
- Artifact: conditional pass. PyTorch code installs from pip wheels; no license, so private use only.
- Data: pass. Public 626 KB download.
- Compute fit: conditional pass. The code falls back to CPU when CUDA is absent. The paper reports 110 seconds on an NVIDIA V100 for one 192 x 192 image at stride 1, R = 21, 1000 refinement iterations; the supplement says stride s > 1 cuts runtime with little loss at high and middle SNR. CPU runtime on this laptop is unmeasured. Conservative plan: stride 3, a subset of about 6 images at 2 noise levels (PSNR 8 dB and 0 dB), with a measured one-image preflight first. If one image takes more than 2 minutes at stride 3, drop to stride 4 or fewer refinement iterations and record the change.
- Scale: the effect is the F-score gap at high noise. Figure 7 shows it widest at 0 to 4 dB, so 2 noise levels on a few images should still show it.
- Free tools: pass (Python, PyTorch, NumPy, scikit-image for a classical baseline).

### Substance scores

- Scientific value: 24 of 30. A unified model for contours, corners and junctions that holds up at low SNR.
- Centrality: 22 of 25. Core of Zickler's shape and boundary work; 2-author paper with his student.
- Headroom: 14 of 20. Baselines in the paper are learned or BM3D-preprocessed detectors; a cheap classical baseline at matched noise is open.
- Scale invariance: 11 of 15. Stride and subset reduce cost; the supplement reports slow degradation with stride at high noise.
- Application and fit: 7 of 10. Classical CPU computational-imaging experiment with an accuracy result.
- Total: 78 of 100.

## Candidate 2: Multistable Shape from Shading Emerges from Patch Diffusion

- Venue and year: NeurIPS 2024 (lab publications page).
- Authors (publications page): Xinran Nicole Han, Todd Zickler, Ko Nishino. Affiliations not checked.
- Code: https://github.com/xrhan/mssfs, LICENSE.txt is MIT (Copyright 2024 Nicole Xinran Han).
- Not scored: candidate 1 passed first. It relies on diffusion-model sampling, which is a weaker CPU fit.

## Chosen paper

Chosen paper: Field of Junctions: Extracting Boundary Structure at Low SNR (Verbin and Zickler, ICCV 2021). It was the first candidate to pass the gate: pip-installable CPU code, a 626 KB public dataset, and an accuracy result (boundary F-score against PSNR) that should show at reduced scale. Open risk: CPU runtime is unmeasured, and the one-image preflight decides the final stride.
