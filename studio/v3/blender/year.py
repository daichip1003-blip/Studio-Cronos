"""One year of the field, as single pictures the finger turns. python year.py OUT tall|wide HEIGHT SAMPLES FIRST LAST [STEP]  -  72 pictures, the last leads back into the first.
0 night, bare earth / .12 first light, sprouts / .4 green / .62 gold / .70-.88 the harvest comes out from the middle, ring by ring / .95 night. The shadow of the mark goes round once, as on a sundial."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *
from film import note, cool
N = 72
def key(u, *p):
    for (a, x), (b, y) in zip(p, p[1:]):
        if a <= u <= b: k = smooth(a, b, u); return tuple(lerp(i, j, k) for i, j in zip(x, y)) if isinstance(x, tuple) else lerp(x, y, k)
def main(out, kind, H, spp, a, b, step=1):
    tall = kind == 'tall'; os.makedirs(out, exist_ok=True); sc = reset('CYCLES', H // 2 if tall else H * 16 // 9, H, spp); cy = sc.cycles; cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 3, 1, 2, 2; cy.adaptive_threshold = .03
    sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'; sc.render.image_settings.exr_codec = 'DWAA'; world(True); G = 1.5; ground(6000, G, 90, 900, .26, None, 14); mark(17., 14.); c = camera((0, 0, 0), (0, 1, 0), 30); W = surface('wheat', wheat); eye = np.array((-4.5, -64., 8.5)); hw = .66 if tall else 1.25
    see = lambda P: (P[:, 1] > eye[1] + 6) & (np.abs(P[:, 0] - eye[0] - (P[:, 1] - eye[1]) * .068) < (P[:, 1] - eye[1]) * hw + 3); far = lambda P: np.hypot(P[:, 0] - eye[0], P[:, 1] - eye[1])
    band = lambda r0, r1, gap, seed, keep: np.concatenate([rows(r0 + q, r1, G, gap, seed + i, lambda P: see(P) & keep(P), .10) for i, q in enumerate((-.24, .02, .27))])   # three lines of wheat on the back of each furrow, bare earth between
    F = [Field(tufts(W, 7, 6, True, 1, .16), band(12, 75, .20, 1, lambda P: far(P) < 26), 5), Field(tufts(W, 5, 9, False, 2, .20), band(3, 90, .30, 11, lambda P: (far(P) >= 26) & (far(P) < 62)), 6), Field(tufts(W, 5, 16, False, 3, .45), band(3, 330, 1.0, 21, lambda P: far(P) >= 62), 7)]; print('tufts', [len(f.P) for f in F], flush=True); M = surface('crumb', soil); q = np.random.default_rng(4); P = np.stack([q.uniform(-30, 26, 90000), q.uniform(-60, -22, 90000), np.zeros(90000)], 1); P = P[see(P)]; P[:, 2] = np.cos(np.hypot(P[:, 0], P[:, 1]) / G * TAU) * -.13; C = Field(clods(M), P, 9); C.size = np.minimum(.035 / q.uniform(.05, 1, len(P)) ** .7, .30); C.pose(0, .3, 1., 1.); blue = cool(.5)
    for f in F: f.size *= 1.12; f.R = np.hypot(f.P[:, 0], f.P[:, 1]); f.late = np.random.default_rng(8).uniform(0, .06, len(f.R))
    for i in range(a, b + 1, step):
        n = f'{out}/{kind}_{i:04d}.exr'
        if os.path.exists(n): continue
        u = i / N; t0 = time.time(); r = 95 * clamp((u - .69) / .21) ** 1.3
        for f in F: g = np.clip((u - .09 - f.late - f.R * .0004) / .26, 0, 1); g = g ** 1.2; cut = np.where(f.R < r, .14, 1.) * (1 if u < .93 else 1 - smooth(.93, .985, u)); f.pose(u * TAU * 3, .10, np.maximum(g, .001), 1., np.maximum(cut, .001))
        day = key(u, (0, .0), (.13, .75), (.4, 1.), (.62, .9), (.84, .5), (1, .0)); v = clamp((u - .07) / .86); az = lerp(-1.25, 1.25, v) if .07 < u < .93 else .5; high = math.sin(math.pi * v) ** .8; turn = smooth(0, .035, min(abs(u - .07), abs(u - .93)))
        sun(az, lerp(.035, .44, high) if .07 < u < .93 else .5, lerp(1.1, 10., smooth(0, .45, day)) * turn, key(u, (0, (.42, .56, 1.)), (.12, (1, .60, .36)), (.38, (1, .76, .48)), (.60, (1, .66, .34)), (.84, (1, .44, .17)), (1, (.42, .56, 1.))), .015, lerp(.17, .50, high) if .07 < u < .93 else .55)
        set_sky(low=key(u, (0, (.010, .013, .026)), (.14, (.12, .055, .036)), (.4, (.12, .082, .055)), (.62, (.15, .070, .030)), (.84, (.14, .042, .024)), (1, (.010, .013, .026))), high=key(u, (0, (.003, .005, .014)), (.16, (.020, .020, .044)), (.4, (.020, .032, .060)), (.62, (.018, .020, .042)), (.84, (.012, .010, .028)), (1, (.003, .005, .014))), glow=key(u, (0, (.30, .42, .9)), (.12, (1, .44, .16)), (.4, (1, .58, .27)), (.62, (1, .46, .15)), (.84, (1, .34, .10)), (1, (.30, .42, .9))), shade=(.012, .011, .018), wide=lerp(.06, .34, day) * (.35 + .65 * turn), near=lerp(.5, 3., day) * turn, cloud=.92, haze=-.0016, ripe=smooth(.46, .62, u), ember=key(u, (0, 4.), (.14, .25), (.8, .2), (1, 4.)), fill=1.5, drift=u * 2.4 - (2.4 if u > .97 else 0) * 0, boil=.5 + .4 * math.sin(u * TAU)); blue.data.energy = lerp(.18, .75, day)
        look(c, Vector(eye), Vector((0, 0, 10.5 if tall else 9.5)), .0); c.data.lens = 12 / (.60 if tall else .36); c.data.dof.use_dof = True; c.data.dof.focus_distance = 46; c.data.dof.aperture_fstop = .30; note(n, c, 0); sc.cycles.seed = i; sc.render.filepath = n[:-4] + '~.exr'; bpy.ops.render.render(write_still=True); os.rename(n[:-4] + '~.exr', n); print('F', i, round(time.time() - t0, 1), flush=True)
v = sys.argv[1:]; main(v[0], v[1], int(v[2]), int(v[3]), int(v[4]), int(v[5]), int(v[6]) if len(v) > 6 else 1)
