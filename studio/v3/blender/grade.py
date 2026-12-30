"""Finishes the frames: glow, shafts of light through the blades, film curve, colour, grain. python grade.py IN OUT KIND WIDTH HEIGHT [ONE_OF_N I]"""
import sys, os, glob, json, math
import numpy as np, OpenEXR
from PIL import Image
def size(a, w, h, how=Image.BILINEAR): return np.stack([np.asarray(Image.fromarray(a[..., i]).resize((w, h), how)) for i in range(3)], -1)
def soft(a, k):
    """a wide, even glow: small and back again"""
    h, w = a.shape[:2]; n = max(2, int(w / k)); m = max(2, int(h / k)); return size(size(a, n, m, Image.BOX), w, h, Image.BICUBIC)
def rays(a, sx, sy, reach=.62, n=5):
    h, w = a.shape[:2]; Y, X = np.mgrid[0:h, 0:w].astype('f'); dx, dy = (sx * w - X), (sy * h - Y); out = a; step = reach
    for i in range(n):   # each pass doubles the length already gathered
        s = 0; m = 4
        for j in range(m):
            f = step * j / m; x = X + dx * f; y = Y + dy * f; into = np.clip(1 + np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / (.10 * w), 0, 1); x0, y0 = np.clip(x, 0, w - 1.01).astype(int), np.clip(y, 0, h - 1.01).astype(int); s = s + out[y0, x0] * into[..., None]   # nothing is known outside the frame
        out = s / m; step /= m
    return out
def curve(x):
    """black stays black, light rolls off slowly"""
    a, b, c, d, e = 2.51, .03, 2.43, .59, .14; return np.clip(x * (a * x + b) / (x * (c * x + d) + e), 0, 1)
def clear(a):
    """the last look: a clean step between dark and light, colour given back where it is thin, blue in the shade, gold in the light"""
    L = (a @ np.array((.25, .65, .10), 'f'))[..., None]; M = L + .16 * L * (1 - L) * (2 * L - .62); a = a * (np.maximum(M, 0) + .002) / (L + .002); hi, lo = a.max(-1, keepdims=True), a.min(-1, keepdims=True); thin = 1 - np.clip((hi - lo) / (hi + .02), 0, 1); a = M + (a - M) * (1.02 + .34 * thin)
    d = np.clip(1 - M / .42, 0, 1) ** 1.5; u = np.clip((M - .45) / .55, 0, 1); return np.clip(a + d * np.array((-.010, .001, .022)) + u * (1 - u) * np.array((.050, .012, -.050)), 0, 1)
smooth = lambda v: (lambda q: q * q * (3 - 2 * q))(min(max(v, 0), 1))
SHOT = lambda t: sum(t >= c - 1e-6 for c in (1.75, 4., 6., 8.))
def grade(src, dst, W, H, f, shot=None):
    a = np.maximum(OpenEXR.File(src).channels()['RGB' if 'RGB' in OpenEXR.File(src).channels() else 'RGBA'].pixels[..., :3].astype('f'), 0); a = np.minimum(np.nan_to_num(a), 40); t = f / 24; k = SHOT(t) if shot is None else shot; t = t if shot is None else 9; note = json.load(open(src[:-4] + '.json')); s = note['sun']; own = note.get('gain'); a = a * (own or (.80 if shot == 3 else 1.0 if shot == 9 else (1.15, .80, .68, .66, .66)[k]))
    gold = shot == 9 and 'corridor' not in src; h, w = a.shape[:2]; hot = np.minimum(np.maximum(a - .55, 0), 5)
    g = soft(hot, w / 90) * .20 + soft(hot, w / 28) * .10 + soft(hot, w / 9) * .05
    if gold: g = g + (soft(hot, w / 14) * .10 + soft(hot, w / 5) * .07) * np.array((1.10, .86, .66))   # the light spills, and it is gold
    if (k or own) and s[2] > 0 and -.9 < s[0] < 1.9:
        near = smooth(min(s[0] + .9, 1.9 - s[0]) / .8) * (smooth((min(f, 72 - f) - 5) / 4) if shot == 3 else 1)   # the shafts grow as the sun comes near, they never switch on
        q = size(np.minimum(np.maximum(a - .30, 0), 1.6), w // 3, h // 3); r = soft(rays(soft(q, 3), s[0], 1 - s[1]), 5); g = g + np.maximum(size(r, w, h, Image.BICUBIC), 0) * np.array((.24, .155, .085)) * near * (note['shaft'] if own else .9 if k == 4 else .35 if k == 3 else .6)
    a = a + np.maximum(g, 0); a = size(a, W, H, Image.LANCZOS) if (w, h) != (W, H) else a; a = np.maximum(a, 0)
    L = a @ np.array((.25, .65, .10), 'f'); a = a * (np.array((1.02, 1., .97)) * np.clip(L * 3, 0, 1)[..., None] + np.array((.92, 1., 1.14)) * (1 - np.clip(L * 3, 0, 1)[..., None])); y, x = np.mgrid[0:H, 0:W].astype('f'); v = ((x / W - .5) ** 2 + ((y / H - .5) * .9) ** 2); a = a * (1 - .75 * v)[..., None]
    fade = min(1, t / .5) if t < .5 else 1; L = (a @ np.array((.25, .65, .10), 'f'))[..., None]; w = np.clip((L - .35) / 2.4, 0, 1) ** .8 * (.46 if gold else .72); a = a * (1 - w) + L * np.array((1.06, 1., .90)) * w; a = a * np.array((1.02, .97, 1.06)); a = curve(a * .82 * fade) ** (1 / 2.2); m = np.random.default_rng(f).normal(0, 1, (H // 2 + 1, W // 2 + 1)).astype('f'); m = np.asarray(Image.fromarray(m).resize((W, H), Image.BICUBIC)); m = m * (0 if shot == 3 else .7 if shot == 9 else 1); g = a.mean(-1, keepdims=True); a = np.clip(g + (a - g) * (1.10 if shot is not None else 1.), 0, 1); a = clear(a) if gold else a; a = a + (m * .010 * (1 - .5 * a.mean(-1)))[..., None]
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(dst, quality=95, subsampling=0)
if __name__ == '__main__':
    v = sys.argv[1:]; os.makedirs(v[1], exist_ok=True); n, i = (int(v[5]), int(v[6])) if len(v) > 6 else (1, 0)
    for j, p in enumerate(sorted(q for q in glob.glob(f'{v[0]}/{v[2]}_*.exr') if '~' not in q)):
        d = f"{v[1]}/{os.path.basename(p)[:-4]}.jpg"
        if j % n == i and not os.path.exists(d): grade(p, d, int(v[3]), int(v[4]), int(p[-8:-4]), 3 if v[0].rstrip('/').endswith('year') else 9 if v[0].rstrip('/').endswith(('corridor', 'ages')) else None)
