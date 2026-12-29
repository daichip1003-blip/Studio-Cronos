"""The opening film. python film.py OUT tall|wide HEIGHT SAMPLES FIRST LAST [STEP]   -   24 frames a second, 252 frames, each written as light (EXR), finished by grade.py; what is there already is skipped.
0.0 a grain falls through the dark / 1.75 it grows while suns go round it, its shadow is the hand of a clock / 4.0 between the ears, towards the mark
6.0 up along the blade while a day runs over it / 8.0 the sun comes up behind the grain"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *
CUT = [0, 1.75, 4.0, 6.0, 8.0, 10.5]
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
def motes(n, box, r, seed, col=(1, .62, .25), e=3., clear=None):
    """dust in the light. clear=(from, to, reach): none so near the camera's way that it would become a white ball"""
    g = np.random.default_rng(seed); m = bpy.data.materials.new('mote'); m.use_nodes = True; t = T(m.node_tree); t.n.clear(); o = t.n.new('ShaderNodeOutputMaterial'); t.l.new(t.new('Emission', Color=col, Strength=e).outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'
    bm = bmesh.new()
    for i in range(n):
        q, p = r * g.uniform(.4, 1.3), np.array([g.uniform(-b, b) for b in box])
        if clear: A, B = np.array(clear[0]), np.array(clear[1]); k = clamp((p - A) @ (B - A) / ((B - A) @ (B - A))); d = np.linalg.norm(p - A - (B - A) * k); print('mote', i, round(d, 2)) if d < clear[2] * 1.5 else 0
        if clear and d < clear[2]: continue
        bmesh.ops.create_icosphere(bm, subdivisions=2 if seed == 4 else 1, radius=q, matrix=__import__('mathutils').Matrix.Translation(p))
    return obj('motes', bm, m)
DUSK = dict(low=(.15, .055, .024), high=(.012, .014, .030), glow=(1., .42, .13), shade=(.016, .012, .018), wide=.34, near=3.4, cloud=.95, haze=-.0008)
def cool(e, az=2.6, el=.5):
    """the blue of the sky on the side away from the sun"""
    l = bpy.data.lights.new('cool', 'SUN'); l.energy, l.color, l.angle = e, (.50, .64, 1.), .6; o = bpy.data.objects.new('cool', l); bpy.context.collection.objects.link(o); d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))); o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); return o
WET = dict(low=(.0025, .003, .0045), high=(.001, .0015, .003), glow=(1., .5, .17), shade=(0, 0, 0), wide=.012, near=0., cloud=0., haze=-.0001)
class Shot:
    def __init__(s, k, tall):
        s.k, s.tall = k, tall; world(k > 0); s.c = camera((0, 0, 0), (0, 1, 0), 30); s.c.rotation_mode = 'QUATERNION'; sc = bpy.context.scene
        if k == 0:
            s.g = corn('seed', surface('corn', corn_mat), 1., 220, 200, 260); s.m = motes(260, (1.6, 2.6, 5.), .0045, 4)
            light('AREA', 150, (1.3, 2.3, 1.5), (0, 0, 0), .55, (1, .56, .20)); light('AREA', 46, (-1.7, 1.5, -.2), (0, 0, 0), .45, (.42, .60, 1)); light('AREA', 13, (-1.9, -1.3, 1.9), (0, 0, 0), .5, (1, .78, .52))
        if k == 1:
            ground(900, .42, 6, 1100, .050, None, 22); M = surface('crumb', soil); r = np.random.default_rng(6); n = 60000; R = .02 + 6. * r.uniform(0, 1, n) ** 1.25; a = r.uniform(0, TAU, n); s.F = [Field(clods(M), np.stack([np.cos(a) * R, np.sin(a) * R, np.cos(R / .42 * TAU) * -.024 - .002], 1), 6)]
            z = .0072 / r.uniform(.035, 1, n) ** .80 * (1 + R * .35); s.F[0].size = np.where(R < .10, np.minimum(z, .014), np.minimum(z, .085)); s.F[0].pose(0, .35, 1., 1.); s.me = bpy.data.meshes.new('one'); s.me.materials.append(surface('wheat', wheat)); s.g = bpy.data.objects.new('one', s.me); sc.collection.objects.link(s.g); s.m = motes(90, (.9, 1.2, .5), .0016, 4); s.m.location = (0, .2, .45); cool(.5)
        if k in (2, 3, 4):
            ground(6000, .6, 40, 240); s.L, s.g = mark(17., 12.2); W = surface('wheat', wheat); tall_w = .62 if tall else 1.15
            if k == 3: e0 = (-15.5, -12.6); ax = .16; p1 = e0; free = .0; near, mid = 6, 16; X = lambda P: np.abs(P[:, 0] - e0[0] - (P[:, 1] - e0[1]) * ax)
            elif k == 2: e0 = (2.2, -47.); p1 = (1.0, -36.); free = .17; near, mid = 6.5, 20; X = lambda P: np.abs(P[:, 0] - np.interp(P[:, 1], [e0[1], p1[1]], [e0[0], p1[0]]))
            else: e0 = (0., -61.); p1 = (0., -57.); free = .13 if tall else .36; near, mid = 6, 22; X = lambda P: np.abs(P[:, 0])
            out = 22 if k == 3 and not tall else 0   # the wide picture sees further to the left: the rings go on there, but none right before the lens
            on = lambda P, r: (np.hypot(P[:, 0], P[:, 1]) < r) | ((P[:, 0] < e0[0] - .55) & (np.hypot(P[:, 0] - e0[0], P[:, 1] - e0[1]) > 1.6))
            s.e0, s.p1 = e0, p1; d = lambda P: np.maximum(P[:, 1] - p1[1], 0); fr = lambda P: (P[:, 1] > e0[1] + .2) & (X(P) < (P[:, 1] - e0[1]) * tall_w * 1.05 + 1.2) & ((X(P) > free) | (P[:, 1] > p1[1] + 1.2)); r0 = max(1, -p1[1] - near - 3)
            s.F = [Field(tufts(W, 9, 4, 2, 1), rows(max(2, -p1[1] - near), -e0[1] + 6 + out, .34, .12 if k == 4 else .15, 1, lambda P: fr(P) & on(P, -e0[1] + 6) & (d(P) < near))), Field(tufts(W, 6, 7, True, 2), rows(max(2, -p1[1] - mid), -p1[1] + 4 + out, .46, .24, 2, lambda P: fr(P) & on(P, -p1[1] + 4) & (d(P) >= near) & (d(P) < mid))), Field(tufts(W, 5, 12, False, 3, .3), rows(3, 170, .8, .5, 3, lambda P: fr(P) & (d(P) >= mid)), 7)]
            print('tufts', [len(f.P) for f in s.F]); o_ = np.array((e0[0], p1[1] + 13, 2.6)); s.m = motes(320, (9, 14, 3), .006, 3, e=2.6, clear=((-15.5, -12.6, 1.06) - o_, (-14.6, -11.4, 4.6) - o_, 1.4) if k == 3 else None); s.m.location = (e0[0], p1[1] + 13, 2.6); s.cool = cool(.55 if k != 4 else .30)
            if k == 4: s.man = person(surface('cloth', cloth), (1.7 if tall else 2.6, -39, .3))
            if k == 3: light('AREA', 260, (-19, -11, 4.2), (-14, -3, 4), 2.5, (.55, .68, 1.)); s.a2 = light('AREA', 420, (-20, -10, 11), (-14, 0, 10), 4, (.55, .68, 1.))
    def pose(s, t):
        """t = seconds into the film. gives eye, aim, half height of view, roll, distance in focus, opening"""
        k, u, q = s.k, clamp((t - CUT[s.k]) / (CUT[s.k + 1] - CUT[s.k])), t - CUT[s.k]; tall = s.tall
        if k == 0:
            s.g.rotation_euler = (.30 + u * .45, .42 - u * .75, -.75 + u * .95); s.g.location = (0, 0, lerp(.55, -.35, io(u)) - 2.6 * max(0, u - .86) ** 2 * 40); s.m.location = (0, 0, lerp(-1.5, 2.4, u)); set_sky(**WET, ember=smooth(0, .8, u) * .012, sunx=0, suny=1, sunz=0)
            return (lerp(.35, -.12, u), lerp(-3.4, -2.75, u), .1), (0, 0, 0), .40 if tall else .30, lerp(.25, .02, u), 2.85, .55
        if k == 1:
            g = 1 - (1 - u) ** 1.7; p = Plant().grown(.04 + .96 * g * (.80 if tall else .66)); p.data(s.me); s.g.location = (0, 0, -.03); s.g.rotation_euler = (math.sin(q * 9) * .035 * (1 - u), math.sin(q * 6.1) * .03, .5 + u * .6); s.m.location = (0, .2, .45 + u * .05)
            a = -.55 + u * TAU * 2.0; c = math.cos(a); el = .30 + .16 * (.5 - .5 * c); day = .5 + .5 * c   # behind the plant it is evening, behind us it is noon
            sun(a, el, lerp(8., 5.5, day), mixc((1, .74, .50), (1, .56, .26), day), .012, el + .06); set_sky(low=mixc((.10, .075, .070), (.13, .052, .026), day), high=(.018, .022, .045), glow=(1, .44, .15), shade=(.02, .016, .022), wide=.26, near=2.4, haze=-.004, fill=2.4, ripe=smooth(.42, .95, u), cloud=.8, drift=u * 3.)
            e = io(u); top = .015 + (.04 + .96 * g * (.80 if tall else .66)) ** 1.25; return (lerp(-.30, -.62, e), lerp(-.62, -1.50, e), lerp(.11, .30, e)), (lerp(.02, .04, e), 0, lerp(.055, top * .60, e)), (.44 if tall else .32), lerp(.10, -.01, e), math.hypot(lerp(.30, .62, e), lerp(.62, 1.50, e)), 1.6
        if k == 2:
            for f in s.F: f.pose(t * 1.4, .15, 1., 1.2)
            sun(.16, .10, 11., (1, .57, .24), .02, .30); set_sky(**{**DUSK, 'drift': .4 + t * .03}, ember=.12); e = lerp(u, io(u), .45); y = lerp(s.e0[1], s.p1[1], e); x = lerp(s.e0[0], s.p1[0], e)
            return (x, y, lerp(.94, 1.12, io(u)) + math.sin(t * 7) * .006), (lerp(-1.6, -.6, io(u)), 0, lerp(7.5, 13.6, io(u))), (.52 if tall else .37), lerp(-.06, .02, io(u)), 2.6, 1.8
        if k == 3:
            for f in s.F: f.pose(2.2 + q * 2.2, .12, 1., 1.1)
            e = io(u) * .75 + u * .25; az = lerp(-.62, .30, e); sun(az, lerp(.10, .17, math.sin(math.pi * u)), 10.5, mixc((1, .60, .30), (1, .52, .20), u), .02, lerp(.26, .42, math.sin(math.pi * u))); set_sky(**{**DUSK, 'drift': .8 + q * .55, 'boil': .6 + q * .12}, ember=.15)
            s.a2.data.energy = 700 * e; return (lerp(-15.5, -14.6, e), lerp(-12.6, -11.4, e), lerp(1.06, 4.6, e)), (lerp(-13.2, -11.6, e), 0, lerp(3.7, 11.2, e)), (.50 if tall else .37), lerp(.05, -.05, e), lerp(1.8, 9.5, smooth(.25, .8, u)), 2.4
        up = io(clamp(q / 1.5)); e = lerp(-.012, .163 if tall else .175, up)   # the sun climbs until it stands exactly behind the grain
        for f in s.F: f.pose(t * 1.2, .12, 1., 1.1)
        for i, o in enumerate(s.L): o.rotation_euler = (0, (1 - (1 - clamp((q + .3) / 1.5)) ** 4 - 1) * (.9 + i * .9), 0)
        sun(0, e, lerp(.3, 11., up), mixc((1, .30, .12), (1, .60, .28), up), .02 if tall else .09, lerp(.03, .34, up)); set_sky(**{**DUSK, 'low': mixc((.040, .014, .018), (.15, .055, .026), up), 'high': mixc((.006, .008, .020), (.013, .015, .036), up), 'glow': (1., lerp(.33, .44, up), .14), 'wide': lerp(.12, .30, up), 'near': lerp(.1, 4.2, up), 'drift': .3 + t * .03, 'haze': -.0006}, ember=lerp(1.3, .12, up))
        y = lerp(-61, -57, 1 - (1 - u) ** 3); return (0, y, 1.10), (0, 0, 1.10 + 57 * (.135 if tall else .165)), (.62 if tall else .335), 0, 3.4, 2.4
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
            SKY.clear(); sc = reset('CYCLES', W, H, spp); cy = sc.cycles; cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 3, 1, 2, 2; cy.adaptive_threshold = .04; sc.view_settings.look = 'AgX - High Contrast'; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .40; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'; sc.render.image_settings.exr_codec = 'DWAA'; cur = Shot(k, tall); k0 = k
        sc.cycles.seed = f; c = cur.c; c.animation_data_clear()
        for j in (-1, 1, 0):   # the camera's own way through this frame, for the blur
            eye, aim, tv, roll, foc, ap = cur.pose(min(max(t + j / 24, CUT[k]), CUT[k + 1])); look(c, eye, aim, roll); c.keyframe_insert('location', frame=10 + j); c.keyframe_insert('rotation_quaternion', frame=10 + j)
        c.data.lens = 12 / tv; dof = c.data.dof; dof.use_dof = ap > 0
        if ap: dof.focus_distance = foc; dof.aperture_fstop = ap
        sc.frame_set(10); note(n, c, foc); sc.render.filepath = n[:-4] + '~.exr'; bpy.ops.render.render(write_still=True); os.rename(n[:-4] + '~.exr', n); print('F', f, round(time.time() - t0, 1), flush=True)
if __name__ == '__main__': v = sys.argv[1:]; film(v[0], v[1], int(v[2]), int(v[3]), int(v[4]), int(v[5]), int(v[6]) if len(v) > 6 else 1)
