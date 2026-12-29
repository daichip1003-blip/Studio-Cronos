"""The opening film. python film.py OUT tall|wide HEIGHT SAMPLES FIRST LAST [STEP]   -   24 frames a second, 252 frames, each written as light (EXR), finished by grade.py; what is there already is skipped.
0.0 a grain falls through the dark / 1.75 it grows while suns go round it: its shadow is the hand of a clock, the furrows its rings
4.0 low over the ripe field / 6.5 from above: the shadow of the mark sweeps a year over the land / 8.0 the sun comes up behind the grain"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *
CUT = [0, 1.75, 4.0, 6.5, 8.0, 10.5]
io = lambda x: x * x * (3 - 2 * x)
mixc = lambda a, b, t: tuple(lerp(p, q, t) for p, q in zip(a, b))
def person(mat, p, h=1.75):
    V, F = [], []; S = 20; P = [(0, .13), (.3, .12), (.52, .105), (.62, .092), (.74, .118), (.80, .126), (.832, .10), (.85, .045), (.87, .036), (.90, .050), (.945, .056), (.98, .040), (1., .0)]
    for z, r in P:
        for i in range(S): a = i / S * TAU; V.append((math.cos(a) * r * h, math.sin(a) * r * h * .72, z * h))
    for j in range(len(P) - 1):
        for i in range(S): k = (i + 1) % S; F.append((j * S + i, j * S + k, j * S + S + k, j * S + S + i))
    me = bpy.data.meshes.new('man'); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(mat); o = bpy.data.objects.new('man', me); bpy.context.collection.objects.link(o); o.location = p; return o
def cloth(t): return t.new('BsdfPrincipled', Base_Color=(.018, .015, .014), Roughness=.9).outputs[0]
def motes(n, box, r, seed, col=(1, .62, .25), e=3.):
    g = np.random.default_rng(seed); m = bpy.data.materials.new('mote'); m.use_nodes = True; t = T(m.node_tree); t.n.clear(); o = t.n.new('ShaderNodeOutputMaterial'); t.l.new(t.new('Emission', Color=col, Strength=e).outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'
    bm = bmesh.new()
    for i in range(n): bmesh.ops.create_icosphere(bm, subdivisions=2 if seed == 4 else 1, radius=r * g.uniform(.4, 1.3), matrix=__import__('mathutils').Matrix.Translation([g.uniform(-b, b) for b in box]))
    return obj('motes', bm, m)
WET = dict(low=(.0025, .003, .0045), high=(.001, .0015, .003), glow=(1., .5, .17), shade=(0, 0, 0), wide=.012, near=0., cloud=0., haze=-.0001)
class Shot:
    def __init__(s, k, tall):
        s.k, s.tall = k, tall; world(k in (2, 4)); s.c = camera((0, 0, 0), (0, 1, 0), 30); s.c.rotation_mode = 'QUATERNION'; sc = bpy.context.scene
        if k == 0:
            s.g = corn('seed', surface('corn', corn_mat), 1., 220, 200, 260); s.m = motes(260, (1.6, 2.6, 5.), .0045, 4)
            light('AREA', 150, (1.3, 2.3, 1.5), (0, 0, 0), .55, (1, .56, .20)); light('AREA', 46, (-1.7, 1.5, -.2), (0, 0, 0), .45, (.42, .60, 1)); light('AREA', 13, (-1.9, -1.3, 1.9), (0, 0, 0), .5, (1, .78, .52))
        if k == 1:
            ground(9, .30, 9, 1100, .062, None, 22); r = np.random.default_rng(5); p = Plant(); p.stalk(r, 0, 0, 1., True); me = p.mesh('one', surface('wheat', wheat)); s.g = bpy.data.objects.new('one', me); sc.collection.objects.link(s.g); s.m = motes(60, (1.6, 1.6, 1.2), .0035, 9)
        if k in (2, 4):
            ground(700, .6, 30, 240); s.R = 17.; s.L, s.g = mark(s.R, 12.2); W = surface('wheat', wheat); s.sweep = (-104, -70) if k == 2 else (-62, -56); w = (.62 if tall else 1.12)
            y0, y1 = s.sweep; ex = (3.5, 1.) if k == 2 else (0, 0); X = lambda P: np.abs(P[:, 0] - np.interp(P[:, 1], [y0, y1 + 20], ex)); fr = lambda P: (P[:, 1] > y0 - .5) & (X(P) < np.maximum(P[:, 1] - y0, P[:, 1] * 0) * w + 2.5)
            d = lambda P: np.maximum(np.where(P[:, 1] < y1, 0, P[:, 1] - y1), 0) if k == 2 else P[:, 1] - y0
            nf, md = (10, 34) if k == 4 else (6, 40); a = lambda P: fr(P) & (d(P) < nf); b = lambda P: fr(P) & (d(P) >= nf) & (d(P) < md); c = lambda P: fr(P) & (d(P) >= md)
            s.F = [Field(tufts(W, 5, 5, True, 1), rows(40, 120, .42, .19, 1, a)), Field(tufts(W, 5, 9, False, 2), rows(20, 125, .5, .27, 2, b)), Field(tufts(W, 4, 14, False, 3, .3), rows(3, 170, .9, .6, 3, c), 7)]
            print('tufts', [len(f.P) for f in s.F]); s.man = person(surface('cloth', cloth), (1.7 if tall else 2.6, -46 if k == 2 else -39, .3)); s.m = motes(260, (16, 26, 4), .018, 3, e=2.2); s.m.location = (0, y1 + 24, 3)
        if k == 3:
            ground(420, 2.4, 100, 480, .5); s.L, s.g = mark(17., 14.); s.F = [Field(tufts(surface('wheat', wheat), 5, 26, False, 3, .9), np.concatenate([rows(7 + j * 2.4, 7.2 + j * 2.4, 9, .95, j + 1, None, .32) for j in range(40)]), 5)]; s.F[0].size *= 1.7
    def pose(s, t):
        """t = seconds into the film. gives eye, aim, half height of view, roll, distance in focus, opening"""
        k, u, q = s.k, clamp((t - CUT[s.k]) / (CUT[s.k + 1] - CUT[s.k])), t - CUT[s.k]; tall = s.tall
        if k == 0:
            s.g.rotation_euler = (.30 + u * .45, .42 - u * .75, -.75 + u * .95); s.g.location = (0, 0, lerp(.55, -.35, io(u)) - 2.6 * max(0, u - .86) ** 2 * 40); s.m.location = (0, 0, lerp(-1.5, 2.4, u)); set_sky(**WET, ember=smooth(0, .8, u) * .012, sunx=0, suny=1, sunz=0)
            return (lerp(.35, -.12, u), lerp(-3.4, -2.75, u), .1), (0, 0, 0), .40 if tall else .30, lerp(.25, .02, u), 2.85, .55
        if k == 1:
            g = 1 - (1 - u) ** 2.2; s.g.scale = (1.9 - .3 * g,) * 2 + (max(g, .01),); s.g.location = (0, 0, -.05 + .05 * g); s.g.rotation_euler = (math.sin(q * 9) * .03 * (1 - u), 0, u * 1.2); a = -2.2 + u * TAU * 2.35; el = .56 + .10 * math.sin(a); day = .5 + .5 * math.sin(a * 1. + 1.)
            sun(a, el, lerp(9., 13., day), mixc((1, .42, .16), (1, .80, .52), day), .012); set_sky(low=(.08, .058, .046), high=(.040, .052, .085), glow=(1, .5, .2), wide=.03, near=0., haze=-.002, fill=5., ripe=smooth(.35, .95, u), cloud=0.)
            e = io(u); return (lerp(-.6, .15, e), lerp(-1.25, -2.4, e), lerp(1.0, 1.5, e)), (0, .05, lerp(.06, .42, e)), (.46 if tall else .33), lerp(.16, 0, e), 3.2, 4.
        if k in (2, 4): s.man.rotation_euler = (0, 0, .2)
        if k == 2:
            for f in s.F: f.pose(t * 1.3, .17, 1., 1.25)
            sun(.10, .125, 9., (1, .60, .28), .02, .34); set_sky(**{**GOLD, 'drift': t * .03, 'near': 4.}, ember=.5); y = lerp(*s.sweep, u * .72 + io(u) * .28)
            return (lerp(3.5, 1., io(u)), y, lerp(1.10, 1.75, io(u))), (lerp(-1., 0, u), 0, lerp(7.5, 11.5, io(u))), (.60 if tall else .36), lerp(-.07, .015, io(u)), 9, 3.2
        if k == 3:
            r = 7 + 96 * smooth(.42, 1.02, u); P = np.hypot(s.F[0].P[:, 0], s.F[0].P[:, 1]); s.F[0].pose(t * 1.5, .10, .35 + .65 * smooth(0, .35, u), 1., np.where(P < r - 6, np.where(P < 7, 1, .16), 1.) if u > .42 else None); a = -1.9 + u * 3.4
            sun(a, .40, 9., mixc((1, .72, .46), (1, .56, .26), u), .01); set_sky(low=(.12, .065, .032), high=(.03, .038, .06), glow=(1, .5, .2), wide=.10, near=0., haze=-.0006, ripe=smooth(.05, .42, u), cloud=0., ember=1.)
            e = io(u); return (lerp(-26, 6, u), lerp(-92, -80, e), lerp(118, 104, e)), (0, lerp(4, 0, u), 2), (.62 if tall else .42), lerp(.22, -.05, e), 140, 0
        up = io(clamp(q / 1.5)); e = lerp(-.012, .150, up)   # the sun climbs until it stands exactly behind the grain
        for f in s.F: f.pose(t * 1.1, .11, 1., 1.)
        for i, o in enumerate(s.L): o.rotation_euler = (0, (1 - (1 - clamp((q + .3) / 1.5)) ** 4 - 1) * (.9 + i * .9), 0)
        sun(0, e, lerp(.4, 12., up), mixc((1, .30, .12), (1, .62, .30), up), .02, lerp(.03, .36, up)); set_sky(low=mixc((.050, .016, .016), (.17, .062, .020), up), high=mixc((.005, .007, .017), (.010, .015, .030), up), glow=(1., lerp(.33, .46, up), .13), shade=(.013, .011, .017), wide=lerp(.16, .42, up), near=lerp(.1, 5., up), cloud=.95, haze=-.0007, drift=.3 + t * .02, ember=lerp(1.4, .5, up))
        y = lerp(-62, -56, 1 - (1 - u) ** 3); return (0, y, 1.32), (0, 0, 1.32 + 56 * (.12 if tall else .165)), (.62 if tall else .335), 0, 8, 3.2
def note(n, c, foc):
    """where the sun stands in the picture, for the shafts of light"""
    from bpy_extras.object_utils import world_to_camera_view as W2; import json
    l = bpy.data.objects.get('thesun'); p = W2(bpy.context.scene, c, c.matrix_world.translation - Vector(l['sky']) * -900) if l else (0, 0, -1)
    json.dump(dict(sun=[round(q, 5) for q in p]), open(n[:-4] + '.json', 'w'))
def film(out, kind, H, spp, a, b, step=1, W=None):
    tall = kind == 'tall'; W = W or (H // 2 if tall else H * 16 // 9); os.makedirs(out, exist_ok=True); cur = None; k0 = -1
    for f in range(a, b + 1, step):
        n = f'{out}/{kind}_{f:04d}.exr'
        if os.path.exists(n): continue
        t = f / 24; k = min(4, sum(t >= c - 1e-6 for c in CUT) - 1); t0 = time.time()
        if k != k0:
            SKY.clear(); sc = reset('CYCLES', W, H, spp); cy = sc.cycles; cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 3, 1, 2, 2; cy.adaptive_threshold = .04; sc.view_settings.look = 'AgX - High Contrast'; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .24 if k == 2 else .45; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'; sc.render.image_settings.exr_codec = 'DWAA'; cur = Shot(k, tall); k0 = k
        sc.cycles.seed = f; c = cur.c; c.animation_data_clear()
        for j in (-1, 1, 0):   # the camera's own way through this frame, for the blur
            eye, aim, tv, roll, foc, ap = cur.pose(min(max(t + j / 24, CUT[k]), CUT[k + 1])); look(c, eye, aim, roll); c.keyframe_insert('location', frame=10 + j); c.keyframe_insert('rotation_quaternion', frame=10 + j)
        c.data.lens = 12 / tv; dof = c.data.dof; dof.use_dof = ap > 0
        if ap: dof.focus_distance = foc; dof.aperture_fstop = ap
        sc.frame_set(10); note(n, c, foc); sc.render.filepath = n[:-4] + '~.exr'; bpy.ops.render.render(write_still=True); os.rename(n[:-4] + '~.exr', n); print('F', f, round(time.time() - t0, 1), flush=True)
if __name__ == '__main__': v = sys.argv[1:]; film(v[0], v[1], int(v[2]), int(v[3]), int(v[4]), int(v[5]), int(v[6]) if len(v) > 6 else 1)
