"""What stands close to the lens in ages.py: earth with water in it, a wet shoot, meadow flowers, a paper light, the forged sickle and the sheaf. Close things need true shape: every petal, rib and crumb is there."""
from world import *
def glass(t): return t.new('BsdfPrincipled', Base_Color=(1, 1, 1), Roughness=.0, IOR=1.33, Transmission_Weight=1.).outputs[0]
def loose(name, make):
    """a material without the air in it, for things an arm's length away"""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = T(m.node_tree); t.n.clear(); o = t.n.new('ShaderNodeOutputMaterial'); t.l.new(make(t), o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
def raw(name, V, F, mat, smooth_=True, tone=None):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(V).tolist(), [], [tuple(f) for f in F]); me.materials.append(mat); me.polygons.foreach_set('use_smooth', [smooth_] * len(me.polygons))
    if tone is not None: a = me.attributes.new('tone', 'FLOAT', 'POINT'); a.data.foreach_set('value', tone)
    return me
def put(me, at=(0, 0, 0), turn=(0, 0, 0), k=1.):
    o = bpy.data.objects.new(me.name, me); bpy.context.collection.objects.link(o); o.location, o.rotation_euler, o.scale = at, turn, (k,) * 3; return o
def wetearth(t):
    """dark, crumbly, with stones in it; where it is low it is wet and shines"""
    p = t.n.new('ShaderNodeNewGeometry').outputs['Position']; n = t.noise(p, 3.1, 9, .66); f = t.noise(p, 38., 9, .72); g = t.noise(p, 210., 6, .7); a = t.n.new('ShaderNodeAttribute'); a.attribute_name = 'tone'; wet = a.outputs['Fac']
    c = t.mix(t.ramp(n, .32, .68), (.040, .027, .019), (.150, .105, .070)); c = t.mix(t.ramp(f, .42, .66, 0., .75), c, (.215, .160, .112)); c = t.mix(t.ramp(g, .30, .52, .65, 0.), c, (.012, .009, .007)); c = t.mix(t.math('MULTIPLY', wet, .72), c, (.014, .010, .008))
    b = t.n.new('ShaderNodeBump'); t.put(b.inputs['Strength'], .85); t.put(b.inputs['Distance'], .006); t.put(b.inputs['Height'], t.math('ADD', f, t.math('MULTIPLY', g, .35))); r = t.math('SUBTRACT', t.ramp(f, .3, .7, .95, .66), t.math('MULTIPLY', wet, .50)); q = t.new('BsdfPrincipled', Base_Color=c, Roughness=r); q.inputs['Specular IOR Level'].default_value = .45; t.l.new(b.outputs[0], q.inputs['Normal']); return q.outputs[0]
def drops(P, R, mat):
    """dew: each drop sits a little flat"""
    bm = bmesh.new()
    for p, r in zip(P, R): bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1., matrix=__import__('mathutils').Matrix.Translation(p) @ __import__('mathutils').Matrix.Diagonal((r, r, r * .86, 1)))
    me = bpy.data.meshes.new('dew'); bm.to_mesh(me); bm.free(); me.materials.append(mat); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return put(me)
def youngskin(t):
    """skin of a seedling: cells, pale veins, the sun going through it, a stem still red from the dark"""
    A = lambda n: (lambda k: (setattr(k, 'attribute_name', n), k.outputs['Fac'])[1])(t.n.new('ShaderNodeAttribute')); co = t.n.new('ShaderNodeTexCoord').outputs['Object']; tone, vein, red = A('tone'), A('vein'), A('red'); n = t.noise(co, 420., 6, .65); m = t.noise(co, 95., 5, .6, .5); cell = t.noise(co, 2600., 2, .5)
    c = t.mix(t.math('ADD', tone, t.math('MULTIPLY', t.math('SUBTRACT', m, .5), .9)), (.050, .155, .014), (.27, .50, .055)); c = t.mix(t.math('MULTIPLY', vein, .62), c, (.46, .62, .20)); c = t.mix(t.math('MULTIPLY', t.ramp(n, .52, .75), .35), c, (.36, .44, .09)); c = t.mix(t.math('MULTIPLY', red, t.ramp(m, .25, .7, .55, 1.)), c, (.34, .085, .060))
    b = t.n.new('ShaderNodeBump'); t.put(b.inputs['Strength'], .55); t.put(b.inputs['Distance'], .00022); t.put(b.inputs['Height'], t.math('ADD', t.math('ADD', n, t.math('MULTIPLY', cell, .45)), t.math('MULTIPLY', vein, -.9))); d = t.new('BsdfPrincipled', Base_Color=c, Roughness=t.math('ADD', .34, t.math('MULTIPLY', n, .25)), Subsurface_Weight=.25, Subsurface_Radius=(.0012, .0022, .0005), Subsurface_Scale=1.); d.inputs['Specular IOR Level'].default_value = .38; t.l.new(b.outputs[0], d.inputs['Normal'])
    tr = t.new('BsdfTranslucent', Color=t.mix(t.math('MULTIPLY', vein, .55), c, (.10, .20, .02))); t.l.new(b.outputs[0], tr.inputs['Normal']); x = t.n.new('ShaderNodeMixShader'); t.put(x.inputs[0], .46); t.l.new(d.outputs[0], x.inputs[1]); t.l.new(tr.outputs[0], x.inputs[2]); return x.outputs[0]
def down(P, N, seed=5, l=(.0007, .0017), r=.000016, name='down'):
    """the fine hair of young plants: it catches the light from behind"""
    q = np.random.default_rng(seed); c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth, c.bevel_resolution = r, 1; c.materials.append(loose('down', lambda t: (lambda d, tr, m: (t.put(m.inputs[0], .6), t.l.new(d.outputs[0], m.inputs[1]), t.l.new(tr.outputs[0], m.inputs[2]), m.outputs[0])[-1])(t.new('BsdfPrincipled', Base_Color=(.80, .82, .68), Roughness=.35), t.new('BsdfTranslucent', Color=(.85, .88, .70)), t.n.new('ShaderNodeMixShader'))))
    for p, n in zip(P, N):
        k = q.uniform(*l); n = np.asarray(n) + q.normal(0, .28, 3); n /= np.linalg.norm(n); s_ = c.splines.new('POLY'); s_.points.add(3)
        for j, a in enumerate((0, .4, .75, 1.)): w = np.asarray(p) + n * k * a + np.array((0, 0, -.22 * k * a * a)); s_.points[j].co = (*w, 1); s_.points[j].radius = 1 - .8 * a
    return put(c)
# ---------- the shoot: two seed leaves, a stem, the first true leaves still folded
def seedling(mat, h=.062, seed=3):
    r = np.random.default_rng(seed); V, F, C, E, B, HP, HN = [], [], [], [], [], [], []
    def tube(P, R, k=20, tone=(.2, .7)):
        b = len(V); n = len(P)
        for j in range(n):
            f = P[min(j + 1, n - 1)] - P[max(j - 1, 0)]; f = f / np.linalg.norm(f); u = np.cross(f, (0, 1, .1)); u /= np.linalg.norm(u); v = np.cross(f, u)
            for i in range(k): a = i / k * TAU; V.append(P[j] + (u * math.cos(a) + v * math.sin(a)) * R[j]); C.append(lerp(*tone, j / (n - 1))); E.append(.10 * max(0, math.sin(a * 5))); B.append(max(0, 1 - j / (n - 1) * 1.7) ** 1.2 * .85)
        F.extend((b + j * k + i, b + j * k + (i + 1) % k, b + j * k + k + (i + 1) % k, b + j * k + k + i) for j in range(n - 1) for i in range(k))
    stem = lambda u: np.array((.010 * math.sin(u * 2.6) - .004 * u, .004 * math.sin(u * 3), h * u)); tube([stem(u) for u in np.linspace(0, 1, 40)], [lerp(.0021, .00125, u) for u in np.linspace(0, 1, 40)])
    def leaf(p, az, L, W, rise, droop, fold, tone, tip=2.4, wav=.0):
        """a real leaf: a middle rib, veins pressed in, an edge that is never straight"""
        n, m = 110, 55; b = len(V); d = np.array((math.cos(az), math.sin(az), 0.)); e = np.array((-d[1], d[0], 0.)); up = np.array((0, 0, 1.)); c = np.array(p); th = rise; rib = []
        for j in range(n + 1): rib.append((c.copy(), th)); c = c + (d * math.cos(th) + up * math.sin(th)) * L / n; th -= droop / n * (.5 + 1.4 * j / n)
        for j, (c, th) in enumerate(rib):
            u = j / n; w = W * (math.sin(math.pi * min(1, u ** .62 * .97 + .03)) ** .8) * (1 - .25 * u ** tip) + .0004; nrm = -d * math.sin(th) + up * math.cos(th)
            for i in range(m):
                s_ = i / (m - 1) * 2 - 1; lift = fold * abs(s_) ** 1.25 * w - .00035 * math.exp(-(s_ / .07) ** 2) - .00022 * math.sin((u * 13 - abs(s_) * 3.2) * TAU / 2) ** 8 * (1 - abs(s_)) + wav * w * math.sin(u * 17 + s_ * 2) * abs(s_) ** 3; ve = max(math.exp(-(s_ / .055) ** 2), max(0, math.sin((u * 13 - abs(s_) * 3.2) * TAU / 2)) ** 26 * (1 - abs(s_)) ** .7 * .8 if u > .06 else 0); V.append(c + e * s_ * w * (1 + .018 * math.sin(u * 41 + s_ * 3)) + nrm * (lift + .00016 * math.sin(u * 29 + s_ * 5 + az))); C.append(tone + .22 * abs(s_)); E.append(ve); B.append(.0); (r.random() < (.9 if i in (0, m - 1) else .20)) and (HP.append(V[-1]), HN.append((e * s_ * 1.3 - nrm * .5 + d * .3) if i in (0, m - 1) else -nrm + d * .2))
        F.extend((b + j * m + i, b + j * m + i + 1, b + (j + 1) * m + i + 1, b + (j + 1) * m + i) for j in range(n) for i in range(m - 1)); return rib
    top = stem(.97); L = [leaf(top, .25, .036, .0098, .62, .95, .34, .40), leaf(top, .25 + math.pi * .94, .034, .0094, .74, 1.15, .36, .36), leaf(stem(1.), 1.35, .020, .0052, 1.22, .55, .95, .62, 1.6, .10), leaf(stem(1.), 1.35 + math.pi, .015, .0040, 1.32, .35, 1.1, .70, 1.6, .10)]
    me = raw('seedling', V, F, mat, True, C); D, R = [], []
    for k_, Q in (('vein', E), ('red', B)): me.attributes.new(k_, 'FLOAT', 'POINT').data.foreach_set('value', np.array(Q, 'f'))
    for u, a in zip(r.uniform(.04, .97, 1500), r.uniform(0, TAU, 1500)): q_ = np.array((math.cos(a), math.sin(a), .10)); HP.append(stem(u) + q_ * lerp(.0020, .0012, u) * (1, 1, 0)); HN.append(q_)
    me['down'] = 1; seedling.hair = (HP, HN)
    for rib, W in zip(L[:2], (.0098, .0094)):   # dew where the leaf bends and at its tip
        for j, s_, q in ((107, 0, .00165), (79, .55, .0009), (64, -.35, .0012), (48, .25, .0007), (38, -.6, .00085), (88, -.5, .0006)): c, th = rib[j]; D.append(tuple(c + np.array((0, 0, q * (.80 if j < 107 else -.75) + .30 * abs(s_) ** 1.25 * W)) + np.array((-.24, .97, 0)) * s_ * W * .8)); R.append(q)
    for rib, W in zip(L[:2], (.0098, .0094)):   # and the breath of the night, too fine to be drops yet
        for _ in range(130): j = int(r.integers(4, 108)); s_ = r.uniform(-.92, .92); u = j / 110; c, th = rib[j]; q = min(.00042, .00009 / r.uniform(.14, 1) ** .9); w = W * (math.sin(math.pi * min(1, u ** .62 * .97 + .03)) ** .8) * (1 - .25 * u ** 2.4); a_ = .25 if rib is L[0] else .25 + math.pi * .94; D.append(tuple(c + np.array((-math.sin(a_), math.cos(a_), 0)) * s_ * w + np.array((0, 0, .35 * abs(s_) ** 1.25 * w + q * .55)))); R.append(q)
    for u, q in ((.55, .0008), (.33, .0010)): D.append(tuple(stem(u) + (.0022, -.0012, 0))); R.append(q)
    return me, D, R
# ---------- the meadow
def blades(mat, n=8, count=16, h=.30, seed=1, w=.0030, seg=11):
    """grass as it is near: folded along the middle, bending under its own weight"""
    L = []
    for k in range(n):
        r = np.random.default_rng(900 + seed * 31 + k); V, F, C = [], [], []
        for i in range(count):
            a, H, W, lean = r.uniform(0, TAU), h * r.uniform(.45, 1.15), w * r.uniform(.7, 1.35), r.uniform(.10, .75); d = np.array((math.cos(a), math.sin(a), 0)); e = np.array((-d[1], d[0], 0)); c = np.array((r.normal(0, .035), r.normal(0, .035), -.01)); th = math.pi / 2 - lean * .35; b = len(V); tw = r.uniform(-.8, .8); q = r.uniform(0, .5); brk = r.uniform(.4, 2.0)
            for j in range(seg + 1): u = j / seg; ww = W * (1 - u ** 2.2) + .00012; g = e * math.cos(tw * u) + np.array((0, 0, 1)) * math.sin(tw * u); nn = np.cross(d, g); V += [c - g * ww + nn * ww * .5, c.copy(), c + g * ww + nn * ww * .5]; C += [q + .5 * u, q * .5 + .25 * u, q + .5 * u]; c = c + (d * math.cos(th) + np.array((0, 0, 1)) * math.sin(th)) * H / seg; th -= lean * brk * u * 2.2 / seg
            F += [(b + j * 3 + i_, b + j * 3 + i_ + 1, b + j * 3 + 4 + i_, b + j * 3 + 3 + i_) for j in range(seg) for i_ in (0, 1)]
        L.append(raw('blades%d_%d' % (seed, k), V, F, mat, True, np.clip(C, 0, 1)))
    return L
def bloom(stem, petal, heart, seed, kind='daisy'):
    """one flower: daisy, with a full ring of petals and a heart of many small ones; or poppy, four wide thin cups"""
    r = np.random.default_rng(seed); V, F, C, M = [], [], [], []; H = r.uniform(.24, .40); bend = r.uniform(-.05, .05, 2); f = lambda u: np.array((bend[0] * u * u, bend[1] * u * u, H * u))
    def grid(n, m, fn, mat, tone): b = len(V); [(V.append(fn(j / n, i / (m - 1) * 2 - 1)), C.append(tone(j / n, i / (m - 1) * 2 - 1))) for j in range(n + 1) for i in range(m)]; q = [(b + j * m + i, b + j * m + i + 1, b + (j + 1) * m + i + 1, b + (j + 1) * m + i) for j in range(n) for i in range(m - 1)]; F.extend(q); M.extend([mat] * len(q))
    grid(18, 9, lambda u, s_: f(u) + np.array((math.cos(s_ * math.pi), math.sin(s_ * math.pi), 0)) * lerp(.0022, .0014, u), 0, lambda u, s_: .3 + .3 * u)
    top = f(1.); tilt = np.array((r.uniform(-.35, .35), r.uniform(-.55, .05), 1.)); tilt /= np.linalg.norm(tilt); X = np.cross(tilt, (0, 1, .2)); X /= np.linalg.norm(X); Y = np.cross(tilt, X)
    if kind == 'daisy':
        N = r.integers(17, 23)
        for i in range(N):
            a = i / N * TAU + r.normal(0, .06); L = .017 * r.uniform(.88, 1.1); d = X * math.cos(a) + Y * math.sin(a); e = -X * math.sin(a) + Y * math.cos(a); up = r.uniform(-.15, .30); z = r.uniform(0, .0012)
            grid(9, 5, lambda u, s_: top + tilt * (z + L * u * up - .010 * u * u * L / .017 * .3) + d * (.0042 + L * u) + e * s_ * .0026 * (math.sin(math.pi * min(1, .22 + u * .74)) ** .7) + tilt * .0007 * s_ * s_, 1, lambda u, s_: .55 + .45 * u)
        for i in range(90): rr = .0056 * math.sqrt((i + .5) / 90); a = i * 2.39996; c = top + X * math.cos(a) * rr + Y * math.sin(a) * rr + tilt * (.0034 - rr * rr * 60); b = len(V); V.extend([c + tilt * .0010, *[c + (X * math.cos(q) + Y * math.sin(q)) * .00062 for q in (0, 1.57, 3.14, 4.71)]]); C.extend([1, .4, .4, .4, .4]); F.extend([(b, b + 1, b + 2), (b, b + 2, b + 3), (b, b + 3, b + 4), (b, b + 4, b + 1)]); M.extend([2] * 4)
    else:
        for i in range(4):
            a = i * TAU / 4 + r.normal(0, .1); L = .031 * (1 if i % 2 else 1.1); d = X * math.cos(a) + Y * math.sin(a); e = -X * math.sin(a) + Y * math.cos(a); ph = r.uniform(0, 6)
            grid(14, 15, lambda u, s_: top + d * L * math.sin(u * 1.35) * .92 + tilt * L * (1 - math.cos(u * 1.35)) * .95 + e * s_ * L * .78 * math.sin(math.pi * min(1, .08 + u * .60)) + (tilt + d * .5) * .0022 * u * u * math.sin(s_ * 9 + ph + u * 3) + (tilt * .6 - d * .3) * L * .25 * s_ * s_ * u, 1, lambda u, s_: .15 + .85 * u)
        grid(6, 9, lambda u, s_: top + tilt * u * .008 + (X * math.cos(s_ * math.pi) + Y * math.sin(s_ * math.pi)) * .0036 * math.sin(math.pi * min(1, .25 + .72 * u)), 2, lambda u, s_: .2)
    me = bpy.data.meshes.new('bloom%d' % seed); me.from_pydata([tuple(v) for v in V], [], F); a = me.attributes.new('tone', 'FLOAT', 'POINT'); a.data.foreach_set('value', C); [me.materials.append(m) for m in (stem, petal, heart)]; me.polygons.foreach_set('material_index', M); me.polygons.foreach_set('use_smooth', [True] * len(F)); return me
# ---------- a light of paper
def paper(t, e=1.35):
    """thin paper pulled over rings: fibres, folds, brighter near the flame, nothing written on it"""
    co = t.n.new('ShaderNodeTexCoord').outputs['Object']; sep = t.n.new('ShaderNodeSeparateXYZ'); t.put(sep.inputs[0], co); z = sep.outputs[2]; f = t.noise(t.vec('MULTIPLY', co, (1, 1, 2.6)), 26., 8, .7, .8); g = t.noise(co, 5., 5, .6, .4); fib = t.ramp(f, .40, .68); heat = t.math('ADD', t.math('MULTIPLY', t.math('EXPONENT', t.math('MULTIPLY', z, -3.0)), 1.), .16)
    a = t.n.new('ShaderNodeAttribute'); a.attribute_name = 'tone'; ink = t.math('MULTIPLY', a.outputs['Fac'], t.ramp(f, .30, .46, .55, 1.)); s_ = t.math('MULTIPLY', t.math('MULTIPLY', heat, t.math('ADD', t.math('MULTIPLY', fib, .55), t.math('ADD', t.math('MULTIPLY', g, .55), .42))), t.math('SUBTRACT', 1., t.math('MULTIPLY', ink, .93)))
    col = t.mix(t.math('MINIMUM', heat, 1.), (1, .17, .026), (1, .42, .10)); em = t.new('Emission', Color=col, Strength=t.math('MULTIPLY', t.math('MULTIPLY', s_, val(t, 'lamp', 1.)), e)); b = t.n.new('ShaderNodeBump'); t.put(b.inputs['Strength'], .7); t.put(b.inputs['Distance'], .006); t.put(b.inputs['Height'], t.math('ADD', f, g)); d = t.new('BsdfPrincipled', Base_Color=t.mix(ink, (.62, .50, .36), (.03, .02, .016)), Roughness=.7); t.l.new(b.outputs[0], d.inputs['Normal']); ad = t.n.new('ShaderNodeAddShader'); t.l.new(em.outputs[0], ad.inputs[0]); t.l.new(d.outputs[0], ad.inputs[1]); return ad.outputs[0]
def lantern(h=.62, r0=.20, S=220, N=150, mat=None):
    """made like a sail between seven thin rings; the paper sinks a little between them"""
    prof = lambda u: r0 * (.62 + .50 * math.sin(math.pi * (.06 + u * .62)) ** 1.1) * math.sqrt(max(0, 1 - max(0, (u - .62) / .385) ** 2.6)); q = np.random.default_rng(4); ph = q.uniform(0, TAU, 5); V, C = [], []
    for j in range(N + 1):
        u = j / N; sag = abs(math.sin(u * 7 * math.pi)) ** .8; r = prof(u) * (1 - .035 * sag)
        for i in range(S):
            a = i / S * TAU; k = r * (1 + .012 * sag * math.sin(a * 9 + ph[0] + u * 4) + .008 * sag * math.sin(a * 23 + ph[1] + u * 11)); V.append((math.cos(a) * k, math.sin(a) * k, u * h)); ink = 0.   # plain paper: no emblem in the picture
            C.append(ink)
    F = [(j * S + i, j * S + (i + 1) % S, j * S + S + (i + 1) % S, j * S + S + i) for j in range(N) for i in range(S)]; me = raw('lantern', V, F, mat or loose('paper1', paper), True, C); V, F = [], []
    for j in range(8):   # the rings
        u = j / 7; r = prof(u) * 1.004; b = len(V); n, k = 120, 8; V += [(math.cos(i / n * TAU) * (r + .0024 * math.cos(m / k * TAU)), math.sin(i / n * TAU) * (r + .0024 * math.cos(m / k * TAU)), u * h + .0024 * math.sin(m / k * TAU)) for i in range(n) for m in range(k)]; F += [(b + i * k + m, b + (i + 1) % n * k + m, b + (i + 1) % n * k + (m + 1) % k, b + i * k + (m + 1) % k) for i in range(n) for m in range(k)]
    return me, raw('rings', V, F, loose('cane', lambda t: t.new('BsdfPrincipled', Base_Color=(.10, .050, .022), Roughness=.6).outputs[0]))
# ---------- harvest
def hook(mat, wood, k=.0205):
    """a hand sickle of the same iron as the mark. made as large as the mark and then scaled down, so the hammer marks keep their size"""
    A, B = sickle(17., .235, .52, 420); n = len(A); V = []; th = 17 * .045
    for i in range(n): e = min(1., math.sin(math.pi * i / (n - 1)) * 3.0) ** .6; m = (A[i][0] * .74 + B[i][0] * .26, A[i][1] * .74 + B[i][1] * .26); V += [(A[i][0], -th * e * .6, A[i][1]), (m[0], -th * e, m[1]), (B[i][0], 0, B[i][1]), (m[0], th * e, m[1]), (A[i][0], th * e * .6, A[i][1])]
    F = [(i * 5 + a, i * 5 + b, i * 5 + 5 + b, i * 5 + 5 + a) for i in range(n - 1) for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 0))]; blade = put(raw('hook', V, F, mat, False)); e = blade.modifiers.new('e', 'BEVEL'); e.width = .10; e.segments = 3; e.limit_method = 'ANGLE'; e.angle_limit = .4; blade.scale = (k,) * 3
    x, z = A[-1]; S, P = 28, [(-1.6, .0), (-1.5, .55), (-.2, .62), (.0, .78), (.5, .80), (.9, .72), (2.5, .86), (4.6, .98), (6.6, .82), (7.6, .95), (8.1, .80), (8.3, 0.)]; V = [(r * math.cos(i / S * TAU), r * math.sin(i / S * TAU) * .86, u) for u, r in P for i in range(S)]; F = [(j * S + i, j * S + (i + 1) % S, j * S + S + (i + 1) % S, j * S + S + i) for j in range(len(P) - 1) for i in range(S)]; g = put(raw('grip', V, F, wood)); g.parent = blade; g.location = (x, 0, z); g.rotation_euler = (0, math.atan2(A[-1][0] - A[-14][0], A[-1][1] - A[-14][1]) + .30, 0); e = g.modifiers.new('s', 'SUBSURF'); e.levels = e.render_levels = 2; return blade
def oldwood(t):
    co = t.n.new('ShaderNodeTexCoord').outputs['Object']; n = t.noise(t.vec('MULTIPLY', co, (1, 1, .10)), 3.2, 9, .65, .8); f = t.noise(t.vec('MULTIPLY', co, (1, 1, .05)), 16., 6, .7); b = t.n.new('ShaderNodeBump'); t.put(b.inputs['Strength'], .6); t.put(b.inputs['Distance'], .12); t.put(b.inputs['Height'], t.math('ADD', n, f)); p = t.new('BsdfPrincipled', Base_Color=t.mix(t.ramp(n, .3, .7), (.055, .026, .012), (.24, .125, .058)), Roughness=t.ramp(f, .3, .7, .34, .62)); t.l.new(b.outputs[0], p.inputs['Normal']); return p.outputs[0]
def sheaf(W, n=150, seed=5, tie=.42, spread=.34, h=1.0):
    """stalks gathered and bound: narrow at the band, open like a cup above it"""
    r = np.random.default_rng(seed); L = []
    for k in range(10): p = Plant(); p.stalk(np.random.default_rng(300 + k), 0, 0, h, 2); L.append(p.mesh('ear%d' % k, W))
    E = bpy.data.objects.new('sheaf', None); bpy.context.collection.objects.link(E)
    for i in range(n):
        a, q = r.uniform(0, TAU), math.sqrt(r.uniform(0, 1)); o = put(L[i % 10]); d = np.array((math.cos(a + .25), math.sin(a + .25), 0)); c = np.array((math.cos(a), math.sin(a), 0)) * q * .062; t = d * q * spread + r.normal(0, .035, 3) * (1, 1, 0); t = t + (0, 0, 1); t /= np.linalg.norm(t); o.location = c - t * tie * r.uniform(.92, 1.06); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = __import__('mathutils').Quaternion((0, 0, 1), r.uniform(0, TAU)) if False else Vector(t).to_track_quat('Z', 'Y') @ __import__('mathutils').Quaternion((0, 0, 1), r.uniform(0, TAU)); o.scale = (r.uniform(.9, 1.08),) * 3; o.parent = E
    V, F, S = [], [], 64
    for b_ in range(7):   # the band, twisted straw
        for i in range(S + 1): a = i / S * TAU; R_ = .070 + .002 * math.sin(a * 7 + b_); k = len(V); V += [(math.cos(a) * (R_ + .0032 * math.cos(m * TAU / 6)), math.sin(a) * (R_ + .0032 * math.cos(m * TAU / 6)), (b_ - 3) * .0056 + .0032 * math.sin(m * TAU / 6) + .004 * math.sin(a * 2)) for m in range(6)]; F += [(k + m, k + (m + 1) % 6, k + 6 + (m + 1) % 6, k + 6 + m) for m in range(6)] if i < S else []
    o = put(raw('band', V, F, W, True, [.7] * len(V))); o.parent = E; return E
