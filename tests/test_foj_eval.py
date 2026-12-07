import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import foj_eval as fe


def test_noise_level_matches_psnr():
    x = fe.add_noise(np.zeros((400, 400)), 8.0, seed=1)
    psnr = 10 * np.log10(1.0 / np.mean(x ** 2))
    assert abs(psnr - 8.0) < 0.1


def test_perfect_map_scores_one():
    gt = np.zeros((50, 50), dtype=bool)
    gt[25, 5:45] = True
    assert fe.image_f(gt.astype(float), gt, 0.5, 2) == pytest.approx(1.0)


def test_empty_map_scores_zero():
    gt = np.zeros((50, 50), dtype=bool)
    gt[25, 5:45] = True
    assert fe.image_f(np.zeros((50, 50)), gt, 0.5, 2) == 0.0


def test_shift_within_tolerance_counts():
    gt = np.zeros((50, 50), dtype=bool)
    gt[25, 5:45] = True
    det = np.zeros((50, 50))
    det[27, 5:45] = 1.0
    assert fe.image_f(det, gt, 0.5, 2) == pytest.approx(1.0)
    assert fe.image_f(det, gt, 0.5, 1) == 0.0


def test_crop_tiles_stride_three():
    for n in (151, 55):
        assert (fe.crop_size(n) - 21) % 3 == 0


def test_loader_shapes_match():
    for cat in fe.CATEGORIES:
        img, gt = fe.load_pair(cat, 0)
        assert img.shape == gt.shape and gt.any()


def test_runner_refuses_without_valid_seal(tmp_path, monkeypatch):
    import run_study
    from prt import integrity
    monkeypatch.setattr(integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    with pytest.raises(SystemExit, match="seal check failed"):
        run_study.main(["--run-dir", str(tmp_path)])


def test_runner_refuses_to_overwrite(tmp_path, monkeypatch):
    import run_study
    from prt import integrity
    monkeypatch.setattr(integrity, "check_seal", lambda pkg: [])
    monkeypatch.setattr(run_study.os.path, "exists", lambda p: p.endswith("primary.json") or os.path.isdir(p))
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        run_study.main(["--run-dir", str(tmp_path)])
