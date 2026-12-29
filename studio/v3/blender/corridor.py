"""The corridor of Project 02: an old school at night, the eye near the floor, a chair that faces us. python corridor.py OUT tall|wide HEIGHT SAMPLES"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *
from common import box
out, kind, H, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); tall = kind == 'tall'
sc = reset('CYCLES', int(H * (.72 if tall else 16 / 9)), H, spp); cy = sc.cycles; cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.volume_bounces = 7, 3, 4, 0; cy.volume_step_rate = 4; cy.adaptive_threshold = .015
w = sc.world; w.use_nodes = True; w.node_tree.nodes.clear(); t = T(w.node_tree); o = t.n.new('ShaderNodeOutputWorld'); t.l.new(t.new('Background', Color=(.012, .022, .040), Strength=.35).outputs[0], o.inputs[0])
def mat(name, make):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = T(m.node_tree); t.n.clear(); o = t.n.new('ShaderNodeOutputMaterial'); t.l.new(make(t), o.inputs[0]); return m
def pos(t): return t.n.new('ShaderNodeNewGeometry').outputs['Position']
def bumped(t, h, d, s=1.): b = t.n.new('ShaderNodeBump'); t.put(b.inputs['Strength'], s); t.put(b.inputs['Distance'], d); t.put(b.inputs['Height'], h); return b.outputs[0]
def boards(t):
    """old floor boards: every one its own tone, worn in the middle, wax and dust, wet where nobody spilled anything"""
    p = pos(t); s = t.n.new('ShaderNodeSeparateXYZ'); t.put(s.inputs[0], p); x = t.math('DIVIDE', s.outputs[0], .092); k = t.math('FLOOR', x); fx = t.math('SUBTRACT', x, k); wn = t.n.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '1D'; t.put(wn.inputs['W'], k); r = wn.outputs['Value']
    y = t.math('DIVIDE', t.math('ADD', s.outputs[1], t.math('MULTIPLY', r, 7.)), 1.82); ky = t.math('FLOOR', y); fy = t.math('SUBTRACT', y, ky); wn2 = t.n.new('ShaderNodeTexWhiteNoise'); c = t.n.new('ShaderNodeCombineXYZ'); t.put(c.inputs[0], k); t.put(c.inputs[1], ky); t.put(wn2.inputs['Vector'], c.outputs[0]); r2 = wn2.outputs['Value']
    gx = t.math('MINIMUM', fx, t.math('SUBTRACT', 1., fx)); gy = t.math('MULTIPLY', t.math('MINIMUM', fy, t.math('SUBTRACT', 1., fy)), 20.); gap = t.ramp(t.math('MINIMUM', gx, gy), .0, .045); off = t.n.new('ShaderNodeCombineXYZ'); t.put(off.inputs[0], t.math('MULTIPLY', r2, 40.)); q = t.vec('ADD', p, off.outputs[0]); g = t.noise(t.vec('MULTIPLY', q, (1, .055, 1)), 58., 8, .66, .8); big = t.noise(p, .9, 6, .6); scr = t.noise(t.vec('MULTIPLY', p, (1, .18, 1)), 75., 5, .75)
    col = t.mix(g, (.035, .017, .008), (.20, .105, .048)); col = t.mix(t.math('MULTIPLY', r2, .55), col, (.055, .030, .016)); col = t.mix(t.ramp(big, .50, .70, 0., .55), col, (.17, .145, .115)); col = t.mix(gap, (.004, .003, .002), col)
    wet = t.ramp(t.noise(p, .62, 5, .55, .4), .52, .60); rough = t.math('ADD', t.ramp(scr, .35, .65, .24, .46), t.ramp(big, .4, .7, 0., .18)); rough = t.math('ADD', t.math('MULTIPLY', rough, t.math('SUBTRACT', 1., wet)), t.math('MULTIPLY', wet, .05)); h = t.math('ADD', t.math('MULTIPLY', gap, 1.), t.math('ADD', t.math('MULTIPLY', g, .28), t.math('MULTIPLY', r2, .35)))
    b = t.new('BsdfPrincipled', Base_Color=col, Roughness=rough); t.l.new(bumped(t, t.math('MULTIPLY', h, t.math('SUBTRACT', 1., t.math('MULTIPLY', wet, .8))), .004), b.inputs['Normal']); return b.outputs[0]
def plaster(top):
    def f(t):
        p = pos(t); s = t.n.new('ShaderNodeSeparateXYZ'); t.put(s.inputs[0], p); n = t.noise(p, 1.3, 9, .62); f_ = t.noise(p, 22., 6, .6); run = t.noise(t.vec('MULTIPLY', p, (1, 1, .07)), 4.5, 6, .6, .6); peel = t.ramp(t.noise(p, 1.9, 9, .66, .3), .575, .59); base = (.32, .32, .27) if top else (.045, .10, .085)
        col = t.mix(t.ramp(run, .46, .70), base, tuple(v * .28 for v in base)); col = t.mix(t.ramp(n, .45, .75, 0., .6), col, (.10, .075, .048)); col = t.mix(peel, col, (.17, .145, .115)); b = t.new('BsdfPrincipled', Base_Color=col, Roughness=.86 if top else t.ramp(f_, .3, .7, .30, .55)); t.l.new(bumped(t, t.math('ADD', t.math('MULTIPLY', f_, .3), t.math('SUBTRACT', n, t.math('MULTIPLY', peel, .9))), .010), b.inputs['Normal']); return b.outputs[0]
    return f
def timber(c0=(.05, .022, .010), c1=(.19, .095, .042), long_=(1, 1, .06), sc_=40.):
    def f(t):
        co = t.n.new('ShaderNodeTexCoord').outputs['Object']; g = t.noise(t.vec('MULTIPLY', co, long_), sc_, 8, .64, .7); d = t.noise(co, 6., 6, .6); col = t.mix(g, c0, c1); col = t.mix(t.ramp(d, .52, .72, 0., .7), col, (.20, .17, .13)); b = t.new('BsdfPrincipled', Base_Color=col, Roughness=t.ramp(d, .35, .65, .30, .62)); t.l.new(bumped(t, g, .0012, .8), b.inputs['Normal']); return b.outputs[0]
    return f
def steel(t):
    co = t.n.new('ShaderNodeTexCoord').outputs['Object']; n = t.noise(co, 30., 7, .65); f_ = t.noise(co, 180., 4, .6); rust = t.ramp(n, .53, .62); col = t.mix(rust, (.34, .36, .36), (.16, .058, .022)); b = t.new('BsdfPrincipled', Base_Color=col, Metallic=t.math('SUBTRACT', .95, t.math('MULTIPLY', rust, .8)), Roughness=t.math('ADD', t.math('MULTIPLY', rust, .45), t.ramp(f_, .3, .7, .20, .36))); t.l.new(bumped(t, t.math('ADD', rust, t.math('MULTIPLY', f_, .3)), .0006), b.inputs['Normal']); return b.outputs[0]
def glass(t):
    p = pos(t); n = t.noise(p, 2.2, 8, .65); s = t.noise(p, 14., 5, .6); tr = t.new('BsdfTransparent', Color=(.82, .92, .95)); gl = t.new('BsdfGlossy', Color=(.8, .9, 1.), Roughness=.06); d = t.new('BsdfDiffuse', Color=(.30, .32, .30)); m = t.n.new('ShaderNodeMixShader'); t.put(m.inputs[0], .10); t.l.new(tr.outputs[0], m.inputs[1]); t.l.new(gl.outputs[0], m.inputs[2]); m2 = t.n.new('ShaderNodeMixShader'); t.put(m2.inputs[0], t.math('MULTIPLY', t.ramp(t.math('ADD', t.math('MULTIPLY', n, .7), t.math('MULTIPLY', s, .3)), .42, .68), .55)); t.l.new(m.outputs[0], m2.inputs[1]); t.l.new(d.outputs[0], m2.inputs[2]); return m2.outputs[0]
glow = lambda c, e: (lambda t: t.new('Emission', Color=c, Strength=e).outputs[0])
black = lambda t: t.new('BsdfPrincipled', Base_Color=(.006, .006, .007), Roughness=.85).outputs[0]
FL, UP, LOW, CE, TI, TIH, ST, GL, BK = mat('floor', boards), mat('up', plaster(True)), mat('low', plaster(False)), mat('ce', plaster(True)), mat('ti', timber()), mat('tih', timber(long_=(1, .06, 1))), mat('st', steel), mat('gl', glass), mat('bk', black); PLY = mat('ply', timber((.13, .065, .028), (.42, .255, .12), (.10, 1, 1), 60.))
L = 40.; X = 1.55
box('floor', FL, (2 * X + .1, L, .1), (0, L / 2 - 4, -.05)); box('ceil', CE, (2 * X + .1, L, .1), (0, L / 2 - 4, 2.80)); box('end', UP, (2 * X, .1, 2.8), (0, 29, 1.4))
for y0, y1 in ((-4, 36),): box('lw', LOW, (.1, y1 - y0, .98), (-X - .05, (y0 + y1) / 2, .49)); box('lu', UP, (.1, y1 - y0, 1.8), (-X - .05, (y0 + y1) / 2, 1.88)); box('rw', LOW, (.1, y1 - y0, .84), (X + .05, (y0 + y1) / 2, .42)); box('rt', UP, (.1, y1 - y0, .42), (X + .05, (y0 + y1) / 2, 2.6)); box('sill', TIH, (.22, y1 - y0, .05), (X + .02, (y0 + y1) / 2, .865), bevel=.006); box('rail', TIH, (.05, y1 - y0, .09), (-X + .02, (y0 + y1) / 2, 1.0), bevel=.006); box('skl', TIH, (.03, y1 - y0, .12), (-X + .01, (y0 + y1) / 2, .06), bevel=.004); box('skr', TIH, (.03, y1 - y0, .12), (X - .01, (y0 + y1) / 2, .06), bevel=.004)
for i in range(17):   # old sashes: two lights wide, three high; here and there a pane is gone
    y = -4 + i * 1.9; box('post', TI, (.16, .13, 1.55), (X + .03, y, 1.65), bevel=.006)
    for j in (0, 1):
        a = y + .065 + j * .885; m = a + .4425; xx = X + .02 + j * .035
        for z in (.915, 1.42, 1.90, 2.365): box('h', TIH, (.030, .885, .042), (xx, m, z), bevel=.003)
        for yy in (a + .02, a + .865, m): box('v', TI, (.030, .034 if yy != m else .022, 1.45), (xx, yy, 1.64), bevel=.003)
        if (i * 2 + j) not in (5, 11, 16): box('g', GL, (.003, .84, 1.42), (xx, m, 1.64))
for i in range(6):   # sliding doors of the rooms; the nearest stands open a hand wide
    y = 1.6 + i * 4.6
    for j, off in ((0, 0), (1, -.17 if i == 0 else 0)):
        yy = y + j * .9 + off; box('door', TI, (.035, .90, 1.95), (-X + .045 + j * .04, yy, .985), bevel=.004); box('pane', GL, (.012, .56, .55), (-X + .067 + j * .04, yy, 1.45)); box('mold', TI, (.02, .66, .05), (-X + .072 + j * .04, yy, 1.15), bevel=.004)
    box('gap', BK, (.02, 1.85, 1.95), (-X + .012, y + .45, .985)); box('lintel', TIH, (.12, 2.05, .11), (-X + .05, y + .45, 2.02), bevel=.006); s_ = box('plate', PLY, (.36, .022, .15), (-X + .24, y - .55, 2.22), bevel=.004)
for y in (3.4, 9.2, 15., 20.8): r = .10 if y == 3.4 else 0; box('case', ST, (.20, 1.24, .05), (0, y, 2.66 - r), (r, r * .8, 0), .008); box('tube', BK if y != 20.8 else mat('on', glow((1, .66, .30), 34)), (.036, 1.16, .036), (0, y, 2.61 - r), (r, r * .8, 0))
light('AREA', 95, (0, 20.8, 2.55), (0, 20.8, 0), 1., (1, .62, .28)); lamp = box('alarm', mat('alarm', glow((1, .035, .012), 22)), (.09, .11, .11), (-X + .05, 8.4, 2.18), bevel=.03); light('POINT', 5., (-X + .18, 8.4, 2.18), size=.05, color=(1, .05, .015)); box('hose', mat('hose', lambda t: t.new('BsdfPrincipled', Base_Color=(.32, .018, .012), Roughness=.35).outputs[0]), (.09, .75, 1.0), (-X + .04, 8.4, 1.5), bevel=.01)
# the moon comes in through the windows and lies on the boards
box('night', mat('night', lambda t: t.new('Emission', Color=(.10, .20, .36), Strength=t.ramp(t.noise(t.vec('MULTIPLY', pos(t), (1, 1, .6)), .5, 7, .62), .38, .62, .06, .45)).outputs[0]), (.02, 60, 14), (9, 16, 4)).visible_shadow = False
light('AREA', 15, (1.25, 3.7, 1.9), (.1, 2.2, .55), .35, (.50, .72, 1.)); light('AREA', 5, (-1.2, 3.4, .9), (.1, 2.2, .6), .3, (1, .50, .22))
d = bpy.data.lights.new('moon', 'SUN'); d.energy, d.color, d.angle = 15., (.50, .72, 1.), .010; mo = bpy.data.objects.new('moon', d); bpy.context.collection.objects.link(mo); mo.rotation_euler = Vector((-1., -.62, -.86)).to_track_quat('-Z', 'Y').to_euler()
v = bpy.data.materials.new('air'); v.use_nodes = True; t = T(v.node_tree); t.n.clear(); o = t.n.new('ShaderNodeOutputMaterial'); p = pos(t); vs = t.new('VolumeScatter', Color=(.86, .92, 1.), Anisotropy=.45); t.put(vs.inputs['Density'], t.math('MULTIPLY', t.ramp(t.noise(p, .8, 3, .5), .30, .72, .35, 1.6), .015)); t.l.new(vs.outputs[0], o.inputs['Volume']); box('air', v, (2 * X - .02, 33, 2.72), (0, 12.4, 1.375))
def tube(P, r, m, k=20):
    """a bent steel tube through the points"""
    c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth, c.bevel_resolution, c.resolution_u = r, 8, k; s = c.splines.new('POLY'); Q = []
    for i, p in enumerate(P):
        p = Vector(p)
        if 0 < i < len(P) - 1: a, b = Vector(P[i - 1]), Vector(P[i + 1]); q = .055; A, B = p + (a - p).normalized() * q, p + (b - p).normalized() * q; Q += [A * (1 - u) ** 2 + p * 2 * u * (1 - u) + B * u * u for u in np.linspace(0, 1, 9)]
        else: Q.append(p)
    s.points.add(len(Q) - 1)
    for a, b in zip(s.points, Q): a.co = (*b, 1)
    s.use_smooth = True; c.materials.append(m); o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o); return o
def sheet(m, w_, h_, th, bend, nx=40, ny=24, rnd=.045):
    """bent plywood with round corners, in the x-y plane, curved in z"""
    bm = bmesh.new(); G = [[bm.verts.new((0, 0, 0)) for _ in range(ny + 1)] for _ in range(nx + 1)]
    for i in range(nx + 1):
        for j in range(ny + 1):
            x, y = (i / nx * 2 - 1), (j / ny * 2 - 1); ax, ay = w_ / 2, h_ / 2; px, py = x * ax, y * ay; cx, cy_ = max(0, abs(px) - (ax - rnd)), max(0, abs(py) - (ay - rnd)); l = math.hypot(cx, cy_); m_ = max(cx, cy_)
            if l > 0 and m_ > 0: k = m_ / l; px = math.copysign(ax - rnd + cx * k, px) if cx else px; py = math.copysign(ay - rnd + cy_ * k, py) if cy_ else py
            G[i][j].co = (px, py, bend(px / ax, py / ay))
    for i in range(nx):
        for j in range(ny): f = bm.faces.new((G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1])); f.smooth = True
    o = obj('ply', bm, m); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = th; s.offset = 0; b = o.modifiers.new('b', 'BEVEL'); b.width, b.segments, b.limit_method = .003, 3, 'ANGLE'; return o
def chair(p, yaw):
    """an old school chair. its front looks along -y"""
    e = bpy.data.objects.new('chair', None); bpy.context.collection.objects.link(e); e.location, e.rotation_euler = p, (0, 0, yaw); K = []
    for x in (-.18, .18): K += [tube([(x, -.19, .012), (x * .96, -.165, .43), (x * .96, .15, .42), (x * .96, .175, .60), (x * .94, .225, .80)], .0112, ST), tube([(x, .235, .012), (x * .97, .155, .40)], .0112, ST), tube([(x, -.186, .115), (x, .218, .115)], .008, ST), box('cap', BK, (.034, .034, .024), (x, -.19, .012), bevel=.006), box('cap', BK, (.034, .034, .024), (x, .235, .012), bevel=.006)]
    K += [tube([(-.173, -.165, .405), (.173, -.165, .405)], .009, ST), tube([(-.173, .14, .405), (.173, .14, .405)], .009, ST), tube([(-.18, .218, .115), (.18, .218, .115)], .008, ST)]
    s = sheet(PLY, .40, .385, .011, lambda x, y: -.012 * (1 - x * x) * (1 - .4 * y * y) - .020 * max(0, -y - .55) ** 2 * 3 + .010 * max(0, y - .4)); s.location = (0, -.015, .447); K.append(s)
    b = sheet(PLY, .385, .185, .010, lambda x, y: .022 * (1 - x * x) + .004 * y); b.location = (0, .196, .735); b.rotation_euler = (math.pi / 2 - .16, 0, 0); K.append(b)
    for x in (-.17, .17):
        for z in (.70, .77): bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=.0065); r_ = obj('rivet', bm, ST); r_.location = (x, .176 + (z - .70) * .16, z); r_.scale = (1, .5, 1); K.append(r_)
    for o in K: o.parent = e
C = (.10, 2.35, 0) if tall else (.16, 2.05, 0); chair(C, -.34)
g = np.random.default_rng(11); PA = mat('paper', lambda t: t.new('BsdfPrincipled', Base_Color=t.mix(t.ramp(t.noise(pos(t), 9., 6, .6), .45, .7), (.42, .40, .34), (.20, .165, .11)), Roughness=.8).outputs[0])
for i in range(11): q = sheet(PA, .21, .297, .0004, (lambda a, b_, c_: lambda x, y: .012 * abs(x) ** 2 * a + .014 * b_ * max(0, y) ** 2 + .004 * math.sin(y * 3 + c_))(*g.uniform(.1, 1.2, 3)), 14, 18, .002); q.location = (g.uniform(-1.2, 1.2), g.uniform(1.0, 9), .006 + i * .0004); q.rotation_euler = (0, 0, g.uniform(0, 6))
def lathe(m, P, at, sy=1.):
    V, F = [], []; S = 40
    for z, r in P: V += [(math.cos(i / S * TAU) * r * (1 + .05 * math.sin(i * 1.7 + z * 9) * (z < .9)), math.sin(i / S * TAU) * r * sy, z) for i in range(S)]
    for j in range(len(P) - 1): F += [(j * S + i, j * S + (i + 1) % S, j * S + S + (i + 1) % S, j * S + S + i) for i in range(S)]
    me = bpy.data.meshes.new('l'); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(m); o = bpy.data.objects.new('l', me); bpy.context.collection.objects.link(o); o.location = at; return o
Q = (-.52, 16.2, 0)   # far down, in front of the only light: somebody
lathe(BK, [(.36, .25), (.5, .24), (.75, .19), (.95, .135), (1.05, .128), (1.18, .155), (1.30, .165), (1.345, .13), (1.37, .055), (1.40, .05)], Q, .66); lathe(BK, [(1.02, .06), (1.08, .115), (1.25, .125), (1.38, .108), (1.46, .102), (1.54, .10), (1.60, .078), (1.635, .03), (1.64, .001)], Q, .92)
for x in (-.065, .065): lathe(BK, [(0, .045), (.05, .04), (.2, .05), (.45, .055)], (Q[0] + x, Q[1], 0))
for x in (-1, 1): a = tube([(Q[0] + x * .155, Q[1], 1.30), (Q[0] + x * .20, Q[1], 1.02), (Q[0] + x * .185, Q[1], .74)], .033, BK)
bm = bmesh.new(); g = np.random.default_rng(3)
for i in range(700): bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.0011 * g.uniform(.4, 1.6), matrix=__import__('mathutils').Matrix.Translation((g.uniform(-1.4, 1.4), .5 + 5 * g.uniform(0, 1) ** 1.3, g.uniform(.05, 2.2))))
obj('dust', bm, mat('dust', lambda t: t.new('BsdfPrincipled', Base_Color=(.9, .9, .9), Roughness=1.).outputs[0]))
eye = Vector((-.20, .05, .46)); c = camera((0, 0, 0), (0, 1, 0), 30); look(c, eye, Vector((.03, 6, .98 if tall else .74)), .025); c.data.lens = 12 / (.46 if tall else .30); c.data.dof.use_dof = True; c.data.dof.focus_distance = (Vector((C[0], C[1] - .15, .5)) - eye).length; c.data.dof.aperture_fstop = 1.1
sc.render.image_settings.file_format = 'OPEN_EXR'; os.makedirs(out, exist_ok=True); sc.render.filepath = f'{out}/{kind}_0240.exr'; import json; json.dump(dict(sun=[0, 0, -1]), open(f'{out}/{kind}_0240.json', 'w')); bpy.ops.render.render(write_still=True)
