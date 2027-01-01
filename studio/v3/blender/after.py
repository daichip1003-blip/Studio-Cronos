"""What follows the opening film: the camera comes to rest and the seedling goes on moving for as long as somebody looks.
python after.py OUT KIND HEIGHT SAMPLES PARTS I
bridge_0000..0024: the camera of the last shot slows down and stops. loop_0000..0191: 8 s of wind, seen from there; it begins and ends at rest, so it runs round without a seam.
Only the plants move in the loop: loop_0000 is the whole picture, of the others only the part with the plants is rendered and laid into it (the noise is the same in all of them)."""
import sys, os, math, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; from ages import *
N = 192; W = TAU / N
CALM, TIPS = .045, .10   # hardly at all: a leaf goes two or three points of a phone in eight seconds, seen only by whoever looks for it
def rest(o):
    L = [o] + list(o.children); R = []
    for q in L:
        if q.type == 'MESH': a = q.data.vertices
        elif q.type == 'CURVE':   # the fine hair goes with the skin it stands on
            a = [p.points for p in q.data.splines]; v = np.empty((len(a), 16), 'f')
            for i, p in enumerate(a): p.foreach_get('co', v[i])
            R.append((q, a, v.reshape(-1, 4)[:, :3].copy())); continue
        else: print('left alone', q.name, q.type); continue
        v = np.empty(len(a) * 3, 'f'); a.foreach_get('co', v); R.append((q, a, v.reshape(-1, 3)))
    return R
def wind(t, ph):
    """periodic, and at t=0 both where it was and still: each pair of waves starts with the same speed and takes it away from the other"""
    return (math.sin(t) - .5 * math.sin(2 * t)) * .62 * (1 + .25 * math.cos(ph)) + (math.sin(3 * t) / 3 - math.sin(5 * t) / 5) * 1.05 * math.cos(ph + .5) + (math.sin(2 * t) / 2 - math.sin(4 * t) / 4) * .5 * math.sin(ph)
def sway(R, f, ph, k):
    """a breath of wind: the stem leans from its foot, the leaves follow a little later and lift at their tips"""
    t = f * W; lean = lambda d: wind(t + d, ph) - wind(d, ph); trem = lambda p: (math.sin(4 * t + p) - math.sin(p)) * .5 - (math.sin(8 * t + p) - math.sin(p)) * .25
    for q, a, v in R:
        h = .062; u = np.clip(v[:, 2] / h, 0, 1.4); r = np.clip((np.hypot(v[:, 0] - .005 * u, v[:, 1]) - .003) / .026, 0, 1.6); side = np.sign(v[:, 0]); b = np.array([lean(-.5 * x) for x in (0, .5, 1)]); far = np.interp(r, (0, .8, 1.6), b); far = far * CALM; x = u ** 1.7 * .019 * k * far; y = u ** 1.7 * .0040 * CALM * k * wind(t, ph + 2)
        flap = np.where(side > 0, trem(ph), trem(ph + 1.9)) * .0034 * TIPS * k * r ** 1.5 * (u > .5); w = v.astype('f8'); w[:, 0] += x; w[:, 1] += y; w[:, 2] += flap - x * x / (2 * h) - side * r * .0016 * k * far; 
        if q.type == 'MESH': a.foreach_set('co', w.ravel().astype('f')); q.data.update(); continue
        w = np.concatenate([w, np.ones((len(w), 1))], 1).reshape(len(a), 16).astype('f')
        for i, p in enumerate(a): p.foreach_set('co', w[i])
        q.data.update_tag()
def seen(c, S):
    """the part of the picture the plants can reach, with room for their blur and their shade"""
    from bpy_extras.object_utils import world_to_camera_view as W2
    P = [W2(bpy.context.scene, c, q.matrix_world @ Vector(v[i].tolist())) for R in S for q, a, v in R for i in range(0, len(v), 97)]; x, y = [p[0] for p in P], [p[1] for p in P]; return max(0, min(x) - .05), min(1, max(x) + .05), max(0, min(y) - .035), min(1, max(y) + .05)
if __name__ == '__main__':
    out, kind, H, spp, parts, me = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7]); tall = kind == 'tall'; os.makedirs(out, exist_ok=True); B = 25
    L = [('bridge', f) for f in range(B)] + [('loop', f) for f in range(N)]; L = [L[int(x)] for x in sys.argv[7].split(',')] if len(sys.argv) > 7 else L[me::parts]; L = [x for x in L if not os.path.exists(f'{out}/{kind}_{x[0]}_{x[1]:04d}.exr')]
    sc = setup(H // 2 if tall else H * 16 // 9, H, spp, False); sc.cycles.adaptive_threshold = .03; sc.render.use_persistent_data = True; V = Valley('birth', tall, reel='last'); n = REEL['last'][0]; S = [rest(V.shoot)] + [rest(o) for o in bpy.data.objects if o.type == 'MESH' and o != V.shoot and o.parent is None and .005 < o.location.y < .7 and .5 < o.scale.x < .9]
    still = 1 + B / 2 / (n - 1); go = lambda f: 1 + (f + 1 - (f + 1) ** 2 / (2 * B)) / (n - 1)
    eye, aim, tv, roll, foc, ap, gain = V.pose((n - 1) / 24 * .6, still); look(V.c, eye, aim, roll); V.c.data.lens = 12 / tv; bpy.context.view_layer.update(); box = seen(V.c, S); print('plants', len(S), 'box', [round(x, 3) for x in box], flush=True); r = sc.render
    for what, f in L:
        t0 = time.time(); sc.cycles.adaptive_threshold = .022 if what == 'loop' else .03; sc.cycles.seed = 7 if what == 'loop' else f; part = what == 'loop' and f > 0; r.use_border = part; r.use_crop_to_border = False
        if part: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = box
        for i, R in enumerate(S): sway(R, f if what == 'loop' else 0, 1.3 * i, 1. if i == 0 else 1.2)
        shoot(sc, V, f'{out}/{kind}_{what}_{f:04d}.exr', lambda j: ((n - 1) / 24 * .6, still if what == 'loop' else go(f))); print('F', what, f, round(time.time() - t0, 1), flush=True)
    if me == 0: open(f'{out}/{kind}_box.txt', 'w').write(' '.join(map(str, box)))
