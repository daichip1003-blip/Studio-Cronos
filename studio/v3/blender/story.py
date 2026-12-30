"""The opening tells one thing: a single seed, given time, becomes a world. python story.py OUT tall|wide HEIGHT SAMPLES FIRST LAST [STEP]   -   24 frames a second.
sow    0.00  a grain falls, lands in the ploughed earth and is covered
grow   1.75  on that very spot a plant grows; its shadow goes round on the furrows like the hand of a clock
ripen  4.50  we rise: ring after ring, that one plant becomes a field up to the horizon
reap   6.50  three sickles come up out of the earth (Gaia made the sickle of Cronos) and go round once like the hands of a clock; the field is cut
remain 8.50  night. one grain is left in the middle; the three blades stand up around it and are the mark
again  9.75  (film.py, its last shot) the sun comes up behind the grain, over a field that has grown again, and the name appears"""
import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *
from film import motes, cool, mixc, io
from mathutils import Quaternion, Matrix
CUT = [0, 1.75, 4.5, 6.5, 8.5, 9.75]; R, ZC, Z0 = 17., 12.2, -.043
def save(n, c, gain, shaft):
    from bpy_extras.object_utils import world_to_camera_view as W2
    l = bpy.data.objects['thesun']; p = W2(bpy.context.scene, c, c.matrix_world.translation - Vector(l['sky']) * -900); json.dump(dict(sun=[round(q, 5) for q in p], gain=round(gain, 4), shaft=round(shaft, 4)), open(n[:-4] + '.json', 'w'))
class Bits:
    """many small things that fly: one mesh, written anew for each picture"""
    def __init__(s, name, mat, n, seed, crumb=False):
        q = np.random.default_rng(seed); s.n = n; s.me = bpy.data.meshes.new(name); s.o = bpy.data.objects.new(name, s.me); bpy.context.collection.objects.link(s.o); s.me.materials.append(mat); T4 = np.array([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)], float) * .6; s.shape = np.stack([T4 @ np.linalg.qr(q.normal(size=(3, 3)))[0] * q.uniform(.6, 1.2, 3) for _ in range(n)]); s.q = q
        if crumb:   # seen from close by: uneven little lumps, not four-sided chips
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.5); V = np.array([v.co for v in bm.verts]); T = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); m = len(V); D = q.normal(size=(n, 5, 3)); D /= np.linalg.norm(D, axis=2, keepdims=True); s.shape = V * (1 + .5 * np.tanh(3 * np.einsum('vc,nkc->nvk', V * 2, D) - 1).mean(2))[..., None] * q.uniform(.6, 1.2, (n, 1, 3)) * 1.5
            s.me.from_pydata(np.zeros((n * m, 3)).tolist(), [], [[i * m + a for a in f] for i in range(n) for f in T]); s.me.polygons.foreach_set('use_smooth', [True] * len(s.me.polygons)); return
        s.me.from_pydata(np.zeros((n * 4, 3)).tolist(), [], [(i * 4 + a, i * 4 + b, i * 4 + c) for i in range(n) for a, b, c in ((0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2))])
    def put(s, P, size): s.me.vertices.foreach_set('co', (P[:, None] + s.shape * size[:, None, None]).astype('f').ravel()); s.me.update()
class Earth:
    """sow and grow: one place, one camera that only draws back"""
    def __init__(s, tall):
        s.tall = tall; world(True); s.c = camera((0, 0, 0), (0, 1, 0), 30); s.c.rotation_mode = 'QUATERNION'; ground(900, .42, 7, 1200, .085, None, 22); M = surface('crumb', soil); W = surface('wheat', wheat); r = np.random.default_rng(6); n = 70000; q = .012 + 6. * r.uniform(0, 1, n) ** 1.25; a = r.uniform(0, TAU, n)
        s.F = Field(clods(M), np.stack([np.cos(a) * q, np.sin(a) * q, np.cos(q / .42 * TAU) * -.041 - .002], 1), 6); z = .0072 / r.uniform(.035, 1, n) ** .80 * (1 + q * .35); s.F.size = np.where(q < .10, np.minimum(z, .013), np.minimum(z, .085)); s.F.pose(0, .35, 1., 1.)
        s.seed = corn('seed', surface('corn', corn_mat), .040, 160, 150, 200); m = 90; k = np.random.default_rng(3); s.top = Field(clods(M), np.zeros((m, 3)), 8); s.home = np.stack([k.normal(0, .017, m), k.normal(0, .013, m), k.uniform(-.004, .009, m) + Z0], 1); s.home[:, 2] -= (s.home[:, 0] ** 2 + s.home[:, 1] ** 2) * 9; s.top.size = k.uniform(.011, .024, m); s.start = k.uniform(.96, 1.42, m); s.dir = k.uniform(0, TAU, m)
        s.rows = Field(tufts(W, 6, 2, 2, 4, .05), rows(.84, 9, .42, .13, 5, None, .03), 12); s.rows.R = np.hypot(s.rows.P[:, 0], s.rows.P[:, 1]); s.rows.P[:, 2] = .02
        s.dust = Bits('dust', M, 170, 5, True); s.dv = np.stack([k.normal(0, .16, 170), k.normal(0, .16, 170), k.uniform(.15, .62, 170)], 1); s.ds = k.uniform(.0007, .0030, 170)
        s.me = bpy.data.meshes.new('one'); s.me.materials.append(W); s.g = bpy.data.objects.new('one', s.me); bpy.context.collection.objects.link(s.g)
        for z, k, lean in ((2.2, .84, .17), (4.1, .70, -.22)): o = bpy.data.objects.new('side', s.me); bpy.context.collection.objects.link(o); o.parent = s.g; o.rotation_euler = (lean, 0, z); o.scale = (k,) * 3   # one grain, three stems
        s.m = motes(70, (.7, 1., .5), .0011, 4); cool(.6)
    def pose(s, t):
        T0 = .92; f = min(1, t / T0); land = max(0., t - T0); z = Z0 + .008 + 1.15 * (1 - f ** 1.7) + (.016 * max(0, math.sin(min(1, land / .16) * math.pi)) if land else 0)
        s.seed.location = (0, 0, z - .007 * smooth(1.0, 1.4, t) - .05 * smooth(1.55, 1.8, t)); s.seed.rotation_euler = (lerp(.2, .18, f), lerp(-.5, 1.44, f), lerp(-1.3, .42, f)); live = lerp(.01, .035, smooth(T0, 1.25, t)) * (1 - smooth(1.45, 1.8, t))
        # the earth closes over it
        k = np.clip((t - s.start) / .34, 0, 1); far = (1 - k)[:, None]; away = np.stack([np.cos(s.dir), np.sin(s.dir), np.zeros(len(k))], 1); s.top.P = s.home + away * far * .050 + np.stack([0 * k, 0 * k, .030 * np.sin(k * math.pi)], 1); s.top.pose(0, .8, 1. if t > T0 else .001, 1.)
        q = land; P = s.dv * q * np.exp(-q * 1.2) * 1.0 + np.array((0, 0, Z0 + .006)); P[:, 2] -= 1.6 * q * q; s.dust.put(np.where(P[:, 2:] < Z0 - .006, (0, 0, -.5), P), s.ds if land else s.ds * .001)
        u = clamp((t - CUT[1]) / (CUT[2] - CUT[1])); g = 1 - (1 - u) ** 1.55; self_g = .03 + .95 * g * (.86 if s.tall else .74); p = Plant().grown(self_g); tallness = .015 + self_g ** 1.25; k = np.clip((t - 3.95 - (s.rows.R - .84) * .11) / .42, 0, 1); s.rows.pose(t * 1.3, .10, np.maximum(1 - (1 - k) ** 2, .001) * .80, 1.)
        if t > CUT[1] - .12: p.data(s.me); s.g.location = (0, 0, Z0 + lerp(-.03, .0, smooth(CUT[1] - .12, CUT[1] + .15, t)))
        else: s.g.location = (0, 0, -3)
        s.g.rotation_euler = (math.sin(t * 8) * .03 * (1 - u), math.sin(t * 5.7) * .025, .5 + u * .5); s.m.location = (0, .1, .4 + t * .05)
        # evening light while it falls; then the sun goes round twice, high enough that the shadow stays on the dial
        a = -.62 + (io(u) * .35 + u * .65) * TAU * 2.0; el = lerp(.62, .50, smooth(0, .25, u)); day = .5 + .5 * math.cos(a); dusk = 1 - .55 * smooth(1.2, 1.75, t) * (1 - smooth(0, .12, u)); sun(a, el, lerp(6.6, 7.5, day) * dusk, mixc((1, .76, .52), (1, .60, .30), day), .010, el)
        set_sky(low=mixc((.10, .072, .062), (.13, .052, .026), day), high=(.018, .022, .045), glow=(1, .44, .15), shade=(.02, .016, .022), wide=.26, near=2.4, haze=-.004, fill=1.9, ripe=smooth(.45, .95, u), cloud=.8, drift=t * .9, ember=live)
        e = io(u); w = smooth(.55, 1.55, t); D = lerp(.150, .235, w) if u <= 0 else .235 + max(0, tallness - .045) * (2.3 if s.tall else 1.95) + e * .25; up = lerp(.12, .86, smooth(.30, .98, t)) if u <= 0 else lerp(.86, .80, e); az = -.42 + .30 * e
        aim = Vector((0, 0, lerp(z, Z0 + .012, smooth(T0, 1.1, t)) if u <= 0 else Z0 + .012 + max(0, tallness - .045) * (.46 if s.tall else .50))); eye = aim + Vector((math.sin(az) * math.cos(up), -math.cos(az) * math.cos(up), math.sin(up))) * D
        if land and land < .35: eye.z += .0022 * math.sin(land * 60) * (1 - land / .35)
        return eye, aim, (.46 if s.tall else .33), lerp(.10, 0, w), D, lerp(1.6, 1.1, w) if u <= 0 else lerp(1.1, .9, u), lerp(1.12, 1.18, smooth(1.2, 2.2, t)), .5 * (1 - smooth(.6, 1.2, t))
class Clock:
    """ripen, reap, remain: the field is the dial, the sickles are the hands"""
    OFF = (19.5, 13.2, 8.4)
    def __init__(s, tall):
        s.tall = tall; world(True); G = 1.5; ground(6000, G, 120, 1000, .26, None, 14); s.c = camera((0, 0, 0), (0, 1, 0), 30); s.c.rotation_mode = 'QUATERNION'; s.L, s.g = mark(R, ZC); W = surface('wheat', wheat); hw = .62 if tall else 1.15
        for o in s.L: o.rotation_mode = 'QUATERNION'
        see = lambda P: (P[:, 1] > -100) & (np.abs(P[:, 0]) < (P[:, 1] + 118) * hw + 5); band = lambda r0, r1, gap, seed, L: np.concatenate([rows(r0 + q, r1, G, gap, seed + i, see, .10) for i, q in enumerate(L)])
        s.F = [Field(tufts(W, 7, 6, True, 1, .16), band(1.5, 13, .20, 1, (-.24, .02, .27)), 5), Field(tufts(W, 5, 9, False, 2, .22), band(13.5, 112, .46, 11, (-.24, .02, .27)), 6), Field(tufts(W, 5, 14, False, 3, .40), band(112.5, 236, .62, 21, (-.24, .02, .27)), 7), Field(tufts(W, 4, 20, False, 6, .8), band(237, 520, 1.9, 31, (-.2, .3)), 9)]; print('tufts', [len(f.P) for f in s.F], flush=True)
        for i, f in enumerate(s.F): f.size *= 1.12; f.R = np.hypot(f.P[:, 0], f.P[:, 1]); f.A = np.arctan2(f.P[:, 0], f.P[:, 1]) % TAU; f.late = np.random.default_rng(8 + i).uniform(0, .10, len(f.R))
        s.me = bpy.data.meshes.new('one'); s.me.materials.append(W); Plant().grown(1.).data(s.me); s.one = bpy.data.objects.new('one', s.me); bpy.context.collection.objects.link(s.one); s.one.scale = (1.15,) * 3
        q = np.random.default_rng(4); n = 5200; s.pr, s.pa = np.sqrt(q.uniform(.02, 1, n)) * 35, q.uniform(0, TAU, n); s.pv = np.stack([q.normal(0, 1.8, n), q.normal(0, 1.8, n), q.uniform(3., 9.5, n)], 1); s.ps = q.uniform(.06, .15, n); chaff = lambda t: t.new('BsdfPrincipled', Base_Color=(.95, .62, .20), Roughness=.5, Emission_Color=(1, .55, .16), Emission_Strength=1.6).outputs[0]; s.fly = Bits('fly', surface('chaff', chaff), n, 9); s.blue = cool(.4); s.m = motes(240, (30, 60, 9), .05, 3, e=2.2); s.m.location = (0, -30, 8)
    def lead(s, r, k=0):
        """how far before the hand's own line its cutting edge runs, at the distance r from the middle"""
        x = np.abs(r - s.OFF[k]); q = R * (1, .665, .40)[k]; return np.where(x < q, -np.sqrt(np.maximum(q * q * .62 - x * x * .5, 0)) , 0) / np.maximum(r, 3.) * .55
    def turn(s, t, k): return TAU * io(clamp((t - CUT[3] - .22 - .10 * k) / (1.62 - .06 * k)))
    def when(s, r, a):
        """the moment the big hand reaches a place"""
        w = np.clip((a - s.lead(r)) / TAU, 0, 1); T_ = np.linspace(0, 1, 400); return CUT[3] + .22 + 1.62 * np.interp(w, T_ * T_ * (3 - 2 * T_), T_)
    def pose(s, t):
        a, b = clamp((t - CUT[2]) / (CUT[3] - CUT[2])), clamp((t - CUT[3]) / (CUT[4] - CUT[3])); c = clamp((t - CUT[4]) / (CUT[5] - CUT[4])); front = 5.5 + 420 * clamp(a / .95) ** 2.1
        for f in s.F:
            g = np.clip((front - f.R * (1 + f.late)) / (3. + f.R * .16), 0, 1); g = 1 - (1 - g) ** 2; k = 1.
            if b > 0: w = s.when(f.R, f.A); k = np.where(f.R < 36.2, 1 - .87 * np.clip((t - w) / .10, 0, 1), 1.)
            f.pose(t * 1.4, .13, np.maximum(g, .001), 1.1, np.maximum(k, .001) if b > 0 else None)
        w = s.when(s.pr, s.pa); q = np.clip(t - w, 0, 2.2); P = np.stack([np.sin(s.pa) * s.pr, np.cos(s.pa) * s.pr, np.full(len(q), .9)], 1) + s.pv * q[:, None] * np.exp(-q * .5)[:, None]; v = np.stack([np.cos(s.pa), -np.sin(s.pa), 0 * q], 1) * (5 * q * np.exp(-q))[:, None]; P += v; P[:, 2] -= 6. * q * q; on = (t > w) & (P[:, 2] > .1); s.fly.put(np.where(on[:, None], P, (0, 0, -9)), s.ps)
        rise = io(clamp((t - CUT[3] + .30) / .75)); up = [io(clamp((t - CUT[4] - .05 - .09 * k) / .92)) for k in range(3)]
        for k, o in enumerate(s.L):
            th = -s.turn(t, k); off = s.OFF[k]; h = lerp(-3.2, 1.9 + .9 * k, rise); flat = Vector((-math.sin(th) * off, math.cos(th) * off, h)); e = up[k]; o.location = flat.lerp(Vector((0, 0, ZC)), e) + Vector((0, 0, 2.2 * math.sin(e * math.pi))); o.rotation_quaternion = (Matrix.Rotation(th, 3, 'Z') @ Matrix.Rotation(-math.pi / 2 * (1 - e), 3, 'X')).to_quaternion()
        gone = smooth(6.72, 6.95, t); s.one.location = (0, 0, -3 * gone); z = smooth(6.9, 7.5, t); e = io(clamp((t - CUT[4]) / 1.0)); s.g.scale = (lerp(.16, 1., e) * max(z, .001),) * 3; s.g.location = (0, 0, lerp(1.1, ZC, e)); s.g.rotation_euler = (0, 0, t * .8 * (1 - e))
        # the evening comes while the hands go round, then night
        v = clamp((t - CUT[2]) / (CUT[4] + .1 - CUT[2])); n = smooth(CUT[4] - .35, CUT[4] + .75, t); sun(lerp(-.62, .66, v), lerp(.30, .045, v ** 1.6), lerp(lerp(7.5, 14., smooth(0, .16, v)), .25, n), mixc((1, .64, .34), (1, .54, .25), v), .014, lerp(.46, .17, v))
        set_sky(low=mixc((.15, .070, .034), (.040, .014, .018), n), high=mixc((.018, .021, .044), (.006, .008, .020), n), glow=(1, lerp(.46, .33, v), .15), shade=(.014, .012, .018), wide=lerp(.34, .12, n), near=lerp(3.0, .1, n), cloud=.92, haze=-.0008, ripe=smooth(-1.2, .25, a), ember=lerp(.5, 2.4, max(z * .6, n)), fill=lerp(1.5, 1.2, n), drift=.6 + t * .10, boil=.5 + t * .05); s.blue.data.energy = lerp(.7, lerp(1.7, .30, io(c)), n)
        # we rise from the one plant, stand still over the dial, and come down before the mark
        far = 104 if s.tall else 84; D = 11. * (far / 11.) ** (io(a) * .6 + (1 - (1 - a) ** 1.7) * .4) if a < 1 else lerp(far, 66, io(c)); el = lerp(.80, 1.20, io(a)) if a < 1 else lerp(1.20, .045, io(c)); az = lerp(-.12, 0, a); aim = Vector((0, lerp(0, 2., io(a)) * (1 - io(c)), lerp(lerp(.34, 0, a), ZC * .78 if s.tall else ZC * .86, io(c)))); eye = aim + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * D; eye.z = max(eye.z, 1.6)
        return eye, aim, lerp(.46 if s.tall else .33, .60 if s.tall else .36, a), 0., D, lerp(.9, .10, smooth(0, .5, a)), lerp(lerp(1.0, 1.55, smooth(0, .35, a)), lerp(1.3, .74, io(c)), n), lerp(.7, .3, n)
def film(out, kind, H, spp, a, b, step=1):
    tall = kind == 'tall'; W = H // 2 if tall else H * 16 // 9; os.makedirs(out, exist_ok=True); cur = None; k0 = None
    for f in range(a, b + 1, step):
        n = f'{out}/{kind}_{f:04d}.exr'
        if os.path.exists(n): continue
        t = f / 24; K = Earth if t < CUT[2] - 1e-6 else Clock; t0 = time.time()
        if K is not k0:
            SKY.clear(); sc = reset('CYCLES', W, H, spp); cy = sc.cycles; cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 3, 1, 2, 2; cy.adaptive_threshold = .04; sc.view_settings.look = 'AgX - High Contrast'; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .40; r = sc.render.image_settings; r.file_format = 'OPEN_EXR'; r.color_depth = '16'; r.exr_codec = 'DWAA'; cur = K(tall); k0 = K; lo, hi = (0, CUT[2]) if K is Earth else (CUT[2], CUT[5])
        sc.cycles.seed = f; c = cur.c; mv = [c] + ([cur.seed] if K is Earth else cur.L + [cur.g]); [o.animation_data_clear() for o in mv]
        for j in (-1, 1, 0):   # the way of the camera, the grain and the blades through this frame, for the blur
            eye, aim, tv, roll, foc, ap, gain, shaft = cur.pose(min(max(t + j / 24, lo), hi)); look(c, eye, aim, roll)
            for o in mv: o.keyframe_insert('location', frame=10 + j); o.keyframe_insert('rotation_quaternion' if o.rotation_mode == 'QUATERNION' else 'rotation_euler', frame=10 + j)
        c.data.lens = 12 / tv; d = c.data.dof; d.use_dof = True; d.focus_distance = foc; d.aperture_fstop = ap; sc.frame_set(10); save(n, c, gain, shaft); sc.render.filepath = n[:-4] + '~.exr'; bpy.ops.render.render(write_still=True); os.rename(n[:-4] + '~.exr', n); print('F', f, round(time.time() - t0, 1), flush=True)
if __name__ == '__main__': v = sys.argv[1:]; film(v[0], v[1], int(v[2]), int(v[3]), int(v[4]), int(v[5]), int(v[6]) if len(v) > 6 else 1)
