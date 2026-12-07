"""One-image CPU timing preflight for the field of junctions at stride 3.

The logged run (results/preflight/timing-r100.log) used an earlier loader that read blobs/edges_000.png,
the released edge map, as the input image; its timing holds for a 150 x 150 input, its F-score does not.
"""
import json
import sys
import time

sys.path.insert(0, "src")
import foj_eval as fe

refine = int(sys.argv[1])
clean, gt = fe.load_pair("blobs", 0)
noisy = fe.add_noise(clean, 0.0, seed=12345)
t0 = time.time()
m = fe.foj_map(noisy, fe.foj_opts(stride=3, refine_iters=refine), seed=0)
dt = time.time() - t0
f = max(fe.image_f(m, gt, t, 2) for t in fe.THRESHOLDS)
print(json.dumps({"image": "blobs/img_000.png", "psnr_db": 0, "stride": 3, "refine_iters": refine, "seconds": round(dt, 1), "oracle_f_tol2": round(f, 3)}))
