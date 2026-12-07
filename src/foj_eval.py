"""Noise, ground truth, methods and boundary F-score for the low-SNR boundary study."""
import os
import sys
from types import SimpleNamespace

import numpy as np
from PIL import Image
from scipy import ndimage
from skimage.morphology import skeletonize

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "..", "..", "cache", "papers", "foj", "foj_data")
FOJ_CODE = os.path.join(PKG, "private", "third_party", "fieldofjunctions")
CATEGORIES = ("blobs", "voronoi")
THRESHOLDS = np.linspace(0.02, 0.98, 49)


def crop_size(n, r=21, stride=3):
    return n - (n - r) % stride


def load_pair(category, index):
    """Clean image in [0, 1] and the released boundary ground truth, cropped so stride 3 tiles exactly."""
    img = np.asarray(Image.open(os.path.join(DATA, category, f"img_{index:03d}.png")).convert("L"), dtype=np.float64) / 255.0
    gt = np.asarray(Image.open(os.path.join(DATA, category, f"edges_{index:03d}.png")).convert("L")) > 127
    if img.shape != gt.shape:
        raise ValueError(f"{category}/{index}: image {img.shape} and edges {gt.shape} differ")
    s = crop_size(min(img.shape))
    return img[:s, :s], gt[:s, :s]


def add_noise(clean, psnr_db, seed):
    # PSNR with peak 1: sigma = 10^(-PSNR/20)
    sigma = 10.0 ** (-psnr_db / 20.0)
    rng = np.random.default_rng(seed)
    return clean + sigma * rng.standard_normal(clean.shape)


def normalise(m):
    m = m - m.min()
    peak = m.max()
    return m / peak if peak > 0 else m


def gradient_map(noisy, sigma):
    return normalise(ndimage.gaussian_gradient_magnitude(noisy, sigma))


def foj_opts(stride=3, lambda_boundary=0.5, refine_iters=1000):
    return SimpleNamespace(R=21, stride=stride, eta=0.01, delta=0.05, lr_angles=0.003, lr_x0y0=0.03,
                           lambda_boundary_final=lambda_boundary, lambda_color_final=0.1, nvals=31,
                           num_initialization_iters=30, num_refinement_iters=refine_iters,
                           greedy_step_every_iters=50, parallel_mode=True)


def foj_map(noisy, opts, seed):
    import torch
    if FOJ_CODE not in sys.path:
        sys.path.insert(0, FOJ_CODE)
    from field_of_junctions import FieldOfJunctions
    torch.manual_seed(seed)
    lo, hi = noisy.min(), noisy.max()
    img = ((noisy - lo) / (hi - lo)).astype(np.float32)[:, :, None]
    foj = FieldOfJunctions(img, opts)
    foj.optimize()
    params = torch.cat([foj.angles, foj.x0y0], dim=1)
    dists, _, _ = foj.get_dists_and_patches(params)
    bmap = foj.local2global(foj.dists2boundaries(dists))[0, 0].detach().cpu().numpy()
    return normalise(bmap.astype(np.float64))


def pr_counts(soft, gt, threshold, tol):
    det = skeletonize(soft >= threshold)
    if not gt.any():
        raise ValueError("empty ground truth")
    near_gt = ndimage.distance_transform_edt(~gt) <= tol
    tp_det = int((det & near_gt).sum())
    n_det = int(det.sum())
    if n_det:
        near_det = ndimage.distance_transform_edt(~det) <= tol
        tp_gt = int((gt & near_det).sum())
    else:
        tp_gt = 0
    return tp_det, n_det, tp_gt, int(gt.sum())


def fscore(counts):
    tp_det, n_det, tp_gt, n_gt = (sum(c[i] for c in counts) for i in range(4))
    p = tp_det / n_det if n_det else 0.0
    r = tp_gt / n_gt if n_gt else 0.0
    return 2 * p * r / (p + r) if p + r else 0.0, p, r


def best_threshold_f(maps_and_gts, tol):
    """Dataset-level F at the single best threshold (ODS style). Returns (f, threshold, p, r)."""
    best = (-1.0, None, 0.0, 0.0)
    for t in THRESHOLDS:
        f, p, r = fscore([pr_counts(m, g, t, tol) for m, g in maps_and_gts])
        if f > best[0]:
            best = (f, float(t), p, r)
    return best


def image_f(soft, gt, threshold, tol):
    return fscore([pr_counts(soft, gt, threshold, tol)])[0]
