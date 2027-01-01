"""Lays the rendered part of each loop frame into the whole first one, soft at the edge. python lay.py IN OUT KIND"""
import sys, os, glob, shutil
import numpy as np, OpenEXR
i, o, k = sys.argv[1:4]; os.makedirs(o, exist_ok=True); rd = lambda p: (lambda c: c['RGB' if 'RGB' in c else 'RGBA'].pixels[..., :3].astype('f'))(OpenEXR.File(p).channels())
A = rd(f'{i}/{k}_loop_0000.exr'); H, W = A.shape[:2]; x0, x1, y0, y1 = map(float, open(f'{i}/{k}_box.txt').read().split()); e = .03 * min(H, W); X, Y = np.meshgrid(np.arange(W), np.arange(H)); up = lambda a: np.clip((a - 2) / e, 0, 1); edge = lambda a, lim, v: np.ones_like(v, 'f') if lim else up(v)
m = np.minimum(np.minimum(edge(0, x0 <= 0, X - x0 * W), edge(0, x1 >= 1, x1 * W - X)), np.minimum(edge(0, y1 >= 1, Y - (1 - y1) * H), edge(0, y0 <= 0, (1 - y0) * H - Y))); m = (m * m * (3 - 2 * m))[..., None].astype('f')
for p in sorted(glob.glob(f'{i}/{k}_*.exr')):
    if '~' in p: continue
    f = int(p[-8:-4]); n = f'{o}/{k}_{f + (25 if "loop" in p else 0):04d}.exr'
    if os.path.exists(n): continue
    a = rd(p); a = A * (1 - m) + a * m if 'loop' in p and f else a; OpenEXR.File({'compression': OpenEXR.ZIP_COMPRESSION, 'type': OpenEXR.scanlineimage}, {'RGB': a}).write(n); shutil.copy(p[:-4] + '.json', n[:-4] + '.json')
