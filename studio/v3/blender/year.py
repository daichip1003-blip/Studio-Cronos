"""One year of the field from above, as single pictures the finger turns. python year.py OUT tall|wide HEIGHT SAMPLES FIRST LAST [STEP]  -  72 pictures, the last leads back into the first.
0 night, bare earth / .12 first light, sprouts / .4 green / .62 gold / .7-.86 the harvest goes out from the middle in rings / .95 night. The shadow of the mark goes round once, as on a sundial."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *
from film import note
N = 72
def key(u, *p):
    for (a, x), (b, y) in zip(p, p[1:]):
        if a <= u <= b: k = smooth(a, b, u); return tuple(lerp(i, j, k) for i, j in zip(x, y)) if isinstance(x, tuple) else lerp(x, y, k)
def main(out, kind, H, spp, a, b, step=1):
    tall = kind == 'tall'; os.makedirs(out, exist_ok=True); sc = reset('CYCLES', H // 2 if tall else H * 16 // 9, H, spp); cy = sc.cycles; cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces = 3, 1, 2; cy.adaptive_threshold = .04
    sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'; sc.render.image_settings.exr_codec = 'DWAA'
    world(False); ground(420, 2.4, 110, 720, .5, None, 10); mark(17., 14.); F = Field(tufts(surface('wheat', wheat), 5, 26, False, 3, .9), np.concatenate([rows(3 + j * 2.4, 3.2 + j * 2.4, 9, .85, j + 1, None, .30) for j in range(46)]), 5); F.size *= 1.75; R = np.hypot(F.P[:, 0], F.P[:, 1]); late = np.random.default_rng(8).uniform(0, .07, len(R)); c = camera((0, 0, 0), (0, 1, 0), 30)
    for i in range(a, b + 1, step):
        n = f'{out}/{kind}_{i:04d}.exr'
        if os.path.exists(n): continue
        u = i / N; t0 = time.time(); g = np.clip((u - .10 - late - R * .0006) / .22, 0, 1); g = g * g * (3 - 2 * g); r = 150 * clamp((u - .69) / .20); cut = np.where(R < r, .13, 1.) * (1 if u < .93 else 1 - smooth(.93, .985, u)); F.pose(u * TAU * 3, .07, np.maximum(g, .001), .8, np.maximum(cut, .001))
        day = key(u, (0, .10), (.12, .75), (.4, 1.), (.62, 1.), (.84, .62), (1, .10)); az = -2.75 + u * TAU
        sun(az, lerp(.30, .52, day), 11. * day, key(u, (0, (.42, .56, 1.)), (.12, (1, .62, .36)), (.38, (1, .86, .66)), (.60, (1, .72, .42)), (.84, (1, .46, .18)), (1, (.42, .56, 1.))), .012)
        set_sky(low=key(u, (0, (.012, .018, .034)), (.14, (.11, .065, .045)), (.4, (.075, .085, .085)), (.62, (.12, .065, .030)), (.84, (.13, .045, .022)), (1, (.012, .018, .034))), high=(.02, .03, .055), glow=(1, .5, .2), wide=.06 * day, near=0., cloud=0., haze=-.0006, ripe=smooth(.47, .62, u), ember=key(u, (0, 9.), (.14, 1.2), (.8, 1.), (1, 9.)), fill=2.2)
        look(c, Vector((-14, -88, 112)), Vector((0, 3 if tall else 5, 3)), .06); c.data.lens = 12 / (.60 if tall else .40); note(n, c, 0); sc.cycles.seed = i; sc.render.filepath = n[:-4] + '~.exr'; bpy.ops.render.render(write_still=True); os.rename(n[:-4] + '~.exr', n); print('F', i, round(time.time() - t0, 1), flush=True)
v = sys.argv[1:]; main(v[0], v[1], int(v[2]), int(v[3]), int(v[4]), int(v[5]), int(v[6]) if len(v) > 6 else 1)
