"""One valley, seen from one place, through its ages. python ages.py still OUT tall|wide HEIGHT SAMPLES AGE...   or   python ages.py film OUT tall|wide HEIGHT SAMPLES birth|town FIRST LAST
1 birth   bare rock and water, the first shoot            4 field   furrows, wheat, a village by the river
2 spread  grass learns the wind, trees become a forest    5 make    night, a town, and lights that people let go up
3 notice  someone sees what a fallen seed does            6 hand on the harvest, a grain goes from one hand to the next
(7, beyond time, is the year of the mark: year.py)  Everything is made here by numbers, like the rest."""
import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *
from film import motes, cool, mixc, io
from near import *
WATER = -15.3
# ---------- numbers for land
_t = np.random.default_rng(11).uniform(-1, 1, (256, 256))
def vn(x, y):
    i, j = np.floor(x).astype(int), np.floor(y).astype(int); f, g = x - i, y - j; f, g = f * f * f * (f * (f * 6 - 15) + 10), g * g * g * (g * (g * 6 - 15) + 10); q = lambda a, b: _t[a & 255, b & 255]
    return (q(i, j) * (1 - f) + q(i + 1, j) * f) * (1 - g) + (q(i, j + 1) * (1 - f) + q(i + 1, j + 1) * f) * g
def fbm(x, y, n=5, r=.5, ridge=False):
    s = a = 0.; k = 1.
    for i in range(n): v = vn(x * 2 ** i + 17.3 * i, y * 2 ** i - 9.1 * i); v = (1 - np.abs(v)) ** 2 * 2 - 1 if ridge else v; s = s + v * k; a += k; k *= r
    return s / a
sm = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
river = lambda y: -9 * np.cos(2.3 * np.log1p(np.maximum(y, 0) / 30)) * (1 + np.maximum(y, 0) / 130) + np.maximum(y, 0) * .05
wide = lambda y: 4.5 + np.maximum(y - 40, 0) * .045
def land(x, y):
    """a ledge at our feet, the valley with its river, hills on both sides"""
    z = -14 * sm(3.4, 40, y + 1.6 * vn(x / 9, y * 0 + 3.)) + .10 * fbm(x / 1.7, y / 1.7, 4) + .5 * fbm(x / 14, y / 14, 4) * sm(3, 14, np.hypot(x, y - 2)); d = np.abs(x - river(y)); side = sm(26 + y * .16, 150 + y * .75, d); z = z + side * (46 + y * .10) * (1 + .55 * fbm(x / 130, y / 130, 5)) + 1.4 * fbm(x / 40, y / 40, 4) * sm(20, 60, y)
    return z - (3.2 * np.exp(-(d / wide(y)) ** 4) + .9 * np.exp(-(d / (wide(y) * 2.2)) ** 2)) * sm(20, 44, y)
def mesh(name, V, F, mat, col=None, smooth_=True):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(V).tolist(), [], np.asarray(F).tolist() if len(F) else []); me.materials.append(mat)
    if smooth_: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if col is not None: a = me.attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([col, np.ones((len(col), 1))], 1).astype('f').ravel())
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def sheet(n, m): I = np.arange(n * m).reshape(n, m); return np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
# ---------- stuffs
def painted(rough=.9, bump=.5, scale=9.):
    def f(t):
        a = t.n.new('ShaderNodeAttribute'); a.attribute_name = 'col'; p = t.n.new('ShaderNodeNewGeometry').outputs['Position']; n = t.noise(p, scale, 8, .68); m = t.noise(p, scale * .13, 6, .6); c = t.mix(t.ramp(n, .3, .7, .55, 0.), a.outputs['Color'], (.012, .010, .009)); c = t.mix(t.ramp(m, .4, .65, 0., .35), c, a.outputs['Color'])
        b = t.n.new('ShaderNodeBump'); t.put(b.inputs['Strength'], bump); t.put(b.inputs['Distance'], .35 / scale); t.put(b.inputs['Height'], n); q = t.new('BsdfPrincipled', Base_Color=c, Roughness=rough); t.l.new(b.outputs[0], q.inputs['Normal']); return q.outputs[0]
    return f
def water(t):
    p = t.n.new('ShaderNodeNewGeometry').outputs['Position']; n = t.noise(t.vec('MULTIPLY', p, (.5, 1.4, 1)), .9, 5, .55); b = t.n.new('ShaderNodeBump'); t.put(b.inputs['Strength'], .10); t.put(b.inputs['Distance'], .22); t.put(b.inputs['Height'], n); q = t.new('BsdfPrincipled', Base_Color=(.010, .018, .020), Roughness=.06); q.inputs['Specular IOR Level'].default_value = .9; t.l.new(b.outputs[0], q.inputs['Normal']); return q.outputs[0]
def leafy(a, b, far=(.10, .11, .02)):
    """light goes through leaves"""
    def f(t):
        k = t.n.new('ShaderNodeAttribute'); k.attribute_name = 'tone'; oi = t.n.new('ShaderNodeObjectInfo').outputs['Random']; c = t.mix(k.outputs['Fac'], a, b); c = t.mix(t.math('MULTIPLY', oi, .5), c, far); d = t.new('BsdfPrincipled', Base_Color=c, Roughness=.5); d.inputs['Specular IOR Level'].default_value = .25; tr = t.new('BsdfTranslucent', Color=c); m = t.n.new('ShaderNodeMixShader'); t.put(m.inputs[0], .5); t.l.new(d.outputs[0], m.inputs[1]); t.l.new(tr.outputs[0], m.inputs[2]); return m.outputs[0]
    return f
def linen(c):
    def f(t):
        n = t.noise(t.n.new('ShaderNodeTexCoord').outputs['Object'], 7., 7, .62, .5); w = t.noise(t.n.new('ShaderNodeTexCoord').outputs['Object'], 240., 3, .6); b = t.n.new('ShaderNodeBump'); t.put(b.inputs['Strength'], .7); t.put(b.inputs['Distance'], .022); t.put(b.inputs['Height'], t.math('ADD', n, t.math('MULTIPLY', w, .05))); k = t.mix(t.ramp(n, .3, .7), tuple(q * .72 for q in c), c); d = t.new('BsdfPrincipled', Base_Color=k, Roughness=.9, Sheen_Weight=.6, Sheen_Roughness=.45); t.l.new(b.outputs[0], d.inputs['Normal']); tr = t.new('BsdfTranslucent', Color=k); m = t.n.new('ShaderNodeMixShader'); t.put(m.inputs[0], .34); t.l.new(d.outputs[0], m.inputs[1]); t.l.new(tr.outputs[0], m.inputs[2]); return m.outputs[0]
    return f
plain = lambda c, r=.85: lambda t: t.new('BsdfPrincipled', Base_Color=c, Roughness=r).outputs[0]
def lit(name, col, e, key='lamp'):
    """gives light of its own; how much is one number for all of them"""
    return surface(name, lambda t: (lambda n: (t.put(n.inputs['Strength'], t.math('MULTIPLY', val(t, key, 1.), e)), n.outputs[0])[1])(t.new('Emission', Color=col)), .6)
# ---------- growing things
def grass(mat, n=6, blades=22, h=.34, seed=2, w=.0045):
    L = []
    for k in range(n):
        r = np.random.default_rng(seed * 50 + k); p = Plant()
        for i in range(blades): p.leaf((r.normal(0, .07), r.normal(0, .07), 0), r.uniform(0, TAU), h * r.uniform(.25, .6), w * r.uniform(.8, 1.5), r.uniform(1.8, 5.5), r.uniform(0, 1))
        L.append(p.mesh('grass%d_%d' % (seed, k), mat))
    return L
def flowers(mat, n=3):
    L = []
    for k in range(n):
        r = np.random.default_rng(70 + k); p = Plant()
        for i in range(4):
            x, y, h = r.normal(0, .09), r.normal(0, .09), r.uniform(.22, .40)
            for j in range(5): p.leaf((x, y, h), j / 5 * TAU + r.uniform(0, .3), .020, .009, .6, r.uniform(.4, 1))
        L.append(p.mesh('flower%d' % k, mat))
    return L
def tree(bark, leaf, seed, H=9., leaves=5200, slim=False):
    """a trunk that forks and forks; the leaves sit in clouds at the ends"""
    r = np.random.default_rng(seed); p = Plant(); E = []
    def limb(a, d, L, R, k):
        P = [a]; q = d.copy()
        for i in range(4): q = q + r.normal(0, .13, 3) + np.array((0, 0, .06)); q /= np.linalg.norm(q); P.append(P[-1] + q * L / 4)
        p.tube([tuple(v) for v in P], [R * (1 - .42 * i / 4) for i in range(5)], (0, .3), 7 if k < 2 else 4)
        if k >= (2 if slim else 3) or L < .5: E.append((P[-1], L)); return
        if k: E.append((P[3], L * .8))
        for i in range(r.integers(3, 5)): v = q + r.normal(0, .62, 3) * (np.array((1, 1, .55))); v /= np.linalg.norm(v); limb(P[-1 if i < 2 else 3], v, L * r.uniform(.58, .80), R * .52, k + 1)
    limb(np.zeros(3), np.array((r.normal(0, .06), r.normal(0, .06), 1.)), H * .30, H * .026, 0); me = p.mesh('wood%d' % seed, bark); nb = len(p.F)
    c = np.array([e[0] for e in E]); L = np.array([e[1] for e in E]); i = r.integers(0, len(E), leaves); v = r.normal(0, 1, (leaves, 3)); v /= np.linalg.norm(v, axis=1, keepdims=True); C = c[i] + v * (L[i] * .62 * r.uniform(.35, 1., leaves) ** .5)[:, None] * np.array((1.15, 1.15, .75)); s = H * .0135 * r.uniform(.7, 1.4, leaves) * (5200 / leaves) ** .5; u = r.normal(0, 1, (leaves, 3)); u /= np.linalg.norm(u, axis=1, keepdims=True); w = np.cross(u, r.normal(0, 1, (leaves, 3))); w /= np.linalg.norm(w, axis=1, keepdims=True)
    V = np.stack([C - u * s[:, None], C + w * s[:, None] * .55, C + u * s[:, None], C - w * s[:, None] * .55], 1).reshape(-1, 3); b = len(p.V); V = np.concatenate([np.array(p.V), V]); F = p.F + (np.arange(leaves * 4).reshape(-1, 4) + b).tolist(); tone = p.C + np.repeat(np.clip(.25 + .75 * (C[:, 2] / H - .3) + r.normal(0, .16, leaves), 0, 1), 4).tolist()
    me = bpy.data.meshes.new('tree%d' % seed); me.from_pydata(V.tolist(), [], F); a = me.attributes.new('tone', 'FLOAT', 'POINT'); a.data.foreach_set('value', tone); me.materials.append(bark); me.materials.append(leaf); me.polygons.foreach_set('material_index', [0] * nb + [1] * leaves); me.update(); return me
# ---------- what people make
def person(mat, at, pose='stand', h=1.7, turn=0., robe=None):
    """a body out of round drops, for a figure against the light. pose gives the hands and the bend"""
    mb = bpy.data.metaballs.new('p'); mb.resolution = mb.render_resolution = .028; mb.threshold = .12; o = bpy.data.objects.new('p', mb); bpy.context.collection.objects.link(o)
    def drop(p, r): e = mb.elements.new(); e.co = p; e.radius = r * 1.34
    def bone(a, b, ra, rb, n=9): [drop(np.array(a) * (1 - i / (n - 1)) + np.array(b) * i / (n - 1), lerp(ra, rb, i / (n - 1))) for i in range(n)]
    J = dict(hip=(0, 0, .92), neck=(.01, 0, 1.43), head=(.03, 0, 1.60), lk=(.03, .09, .48), lf=(-.02, .10, .05), rk=(.05, -.09, .48), rf=(.04, -.11, .05), le=(.02, .25, 1.16), lh=(.10, .26, .92), re=(.03, -.25, 1.16), rh=(.12, -.25, .92))
    if pose == 'kneel': J.update(hip=(-.16, 0, .46), neck=(.16, 0, .92), head=(.27, 0, 1.05), lk=(.22, .10, .42), lf=(.16, .11, .05), rk=(.06, -.10, .08), rf=(-.36, -.10, .06), le=(.36, .17, .70), lh=(.56, .06, .44), re=(.34, -.17, .70), rh=(.55, -.05, .40))
    if pose == 'give': J.update(neck=(.09, 0, 1.40), head=(.17, 0, 1.55), le=(.26, .20, 1.16), lh=(.50, .06, 1.02), re=(-.06, -.26, 1.15), rh=(-.10, -.30, .88))
    if pose == 'take': J.update(neck=(.04, 0, 1.42), head=(.05, 0, 1.60), le=(.24, .20, 1.24), lh=(.46, .05, 1.36), re=(.24, -.20, 1.24), rh=(.46, -.05, 1.35))
    if pose == 'lift': J.update(neck=(.02, 0, 1.43), head=(.035, 0, 1.605), le=(.20, .20, 1.22), lh=(.36, .10, 1.44), re=(.02, -.25, 1.15), rh=(.10, -.24, .91), lk=(.08, .09, .49), lf=(.10, .10, .05), rk=(-.02, -.09, .48), rf=(-.12, -.10, .06))
    if pose == 'walk': J.update(lk=(.16, .09, .50), lf=(.22, .10, .07), rk=(-.06, -.09, .48), rf=(-.30, -.10, .10), le=(-.10, .27, 1.17), lh=(-.02, .34, .96), re=(.12, -.28, 1.18), rh=(.26, -.33, 1.00))
    if pose == 'look': J.update(head=(-.01, 0, 1.61), re=(.20, -.24, 1.30), rh=(.40, -.20, 1.52))
    bone(J['hip'], J['neck'], .150, .118); bone((np.array(J['neck']) + (0, .15, -.05)), (np.array(J['neck']) + (0, -.15, -.05)), .075, .075, 5); drop(J['head'], .080); drop(np.array(J['head']) + (.012, 0, -.045), .058); drop(np.array(J['head']) + (-.030, 0, .030), .086); [drop(np.array(J['head']) + q, k) for q, k in (((-.075, 0, .0), .060), ((-.095, 0, -.06), .050), ((-.10, 0, -.13), .042), ((-.10, 0, -.20), .032))][:0 if h < 1.3 else 9]; bone(J['neck'], np.array(J['head']) + (0, 0, -.06), .046, .044, 4)
    for k, y in (('l', .085), ('r', -.085)): bone(np.array(J['hip']) + (0, y, -.04), J[k + 'k'], .10, .066); bone(J[k + 'k'], J[k + 'f'], .064, .042); bone(J[k + 'f'], np.array(J[k + 'f']) + (.13, 0, -.015), .045, .035, 4); bone(np.array(J['neck']) + (0, y * 2.05, -.04), J[k + 'e'], .058, .046, 7); bone(J[k + 'e'], J[k + 'h'], .044, .034, 7); bone(J[k + 'h'], np.array(J[k + 'h']) + (np.array(J[k + 'h']) - np.array(J[k + 'e'])) * .22, .030, .022, 4)
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(mat); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); b = bpy.data.objects.new('body', me); bpy.context.collection.objects.link(b); k = h / 1.72; b.scale = (k,) * 3; b.location = at; b.rotation_euler = (0, 0, turn)
    if robe:   # a tunic to the knee, open folds
        S = 40; A, Z = np.array(J['neck']), np.array(J['hip']); low = Z + (np.array(J['lk']) + np.array(J['rk']) - 2 * Z) * .55; P = []
        for u, r in ((-.02, .10), (.05, .190), (.16, .205), (.40, .178), (.60, .176), (.78, .215), (1., .262)):
            c = A + (Z - A) * u / .62 if u < .62 else Z + (low - Z) * (u - .62) / .38
            for i in range(S): a = i / S * TAU; f = 1 + .05 * u * math.sin(a * 9 + 1) + .03 * u * math.sin(a * 5); P.append((c[0] + math.cos(a) * r * .80 * f, c[1] + math.sin(a) * r * f, c[2] - .03 * u * math.sin(a * 4)))
        F = [(j * S + i, j * S + (i + 1) % S, j * S + S + (i + 1) % S, j * S + S + i) for j in range(6) for i in range(S)]; q = mesh('tunic', P, F, robe); q.parent = b; m = q.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = 2
    b['lh'] = J['lh']; return b
def house(wall, roof, win, w, d, h, r, seed, floors=1, flat=False):
    """walls, a roof that reaches over them, windows with light behind them"""
    g = np.random.default_rng(seed); V, F, M = [], [], []
    def quad(a, b, c, e, m): k = len(V); V.extend([a, b, c, e]); F.append((k, k + 1, k + 2, k + 3)); M.append(m)
    def block(x0, x1, y0, y1, z0, z1, m): quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), m); quad((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), m); quad((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1), m); quad((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1), m); quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), m)
    x, y = w / 2, d / 2; block(-x, x, -y, y, -2.5, h, 0)
    if flat: block(-x - .15, x + .15, -y - .15, y + .15, h, h + .35, 1); block(-x * .5, x * .5, -y * .5, y * .5, h + .3, h + r, 0); block(-x * .56, x * .56, -y * .56, y * .56, h + r, h + r + .3, 1)
    else:
        o = .35; quad((-x - o, -y - o, h - .15), (x + o, -y - o, h - .15), (x + o, 0, h + r), (-x - o, 0, h + r), 1); quad((x + o, y + o, h - .15), (-x - o, y + o, h - .15), (-x - o, 0, h + r), (x + o, 0, h + r), 1)
        for s in (-1, 1): k = len(V); V.extend([(s * x, -y, h), (s * x, y, h), (s * x, 0, h + r * .93)]); F.append((k, k + 1, k + 2)); M.append(0)
    for f in range(floors):
        z = h * (f + .55) / floors
        for (n, ax) in ((max(1, int(w / 1.5)), 0), (max(1, int(d / 1.5)), 1)):
            for i in range(n):
                for s in (-1, 1):
                    if g.random() < .56: continue
                    c = ((i + .5) / n - .5) * (w if ax == 0 else d); a, b = .19, .34
                    if ax == 0: Y = s * (y + .02); quad((c - a, Y, z - b), (c + a, Y, z - b), (c + a, Y, z + b), (c - a, Y, z + b), 2)
                    else: X = s * (x + .02); quad((X, c - a, z - b), (X, c + a, z - b), (X, c + a, z + b), (X, c - a, z + b), 2)
    me = bpy.data.meshes.new('house%d' % seed); me.from_pydata(V, [], F)
    for m in (wall, roof, win): me.materials.append(m)
    me.polygons.foreach_set('material_index', M); me.update(); return me
class Stand:
    """houses, sheaves: things put down once, each one its own object"""
    def __init__(s, L, P, Y, S=None): s.o = [bpy.data.objects.new('h', L[i % len(L)]) for i in range(len(P))]; [bpy.context.collection.objects.link(o) for o in s.o]; [(setattr(o, 'location', p), setattr(o, 'rotation_euler', (0, 0, y)), setattr(o, 'scale', (1 if S is None else S[i],) * 3)) for i, (o, p, y) in enumerate(zip(s.o, P, Y))]
# ---------- the valley at one age
STATE = {   # what stands there
    'birth':  dict(grass=0, trees=0, bare=1.),
    'spread': dict(grass=1, trees=1, bare=0., flowers=1),
    'notice': dict(grass=1, trees=1, bare=0., wild=1, camp=1),
    'field':  dict(grass=1, trees=.45, bare=0., crop=1, village=1),
    'make':   dict(grass=1, trees=.30, bare=0., town=1),
    'hand':   dict(grass=1, trees=.40, bare=0., crop=1, village=1, cut=1)}
EYE = {   # where we stand, where we look (at y = 0), half height of the view, what is sharp, how far the rest melts
    'birth':  (.03, -.335, .083, .004, .058, .31, .02, .335, .085),
    'spread': (-.012, -.36, .252, .010, .272, .30, .0, .350, .050),
    'notice': (.015, -.34, .078, .000, .073, .31, .0, .335, .050),
    'field':  (0, -3.75, 1.40, 0, 1.34, .50, 0, .93, .021),
    'make':   (0, -2.45, 1.16, .02, 1.34, .52, 0, 1.62, .034),
    'hand':   (0, -2.55, .62, 0, .80, .50, 0, 1.50, .030)}
LIGHT = {   # az, el of the sun, strength, colour; then the sky
    'birth':  (-.165, .165, 13., (1, .62, .34), dict(low=(.17, .105, .080), high=(.026, .046, .090), glow=(1, .56, .28), shade=(.034, .040, .056), wide=.34, near=2.2, cloud=.9, haze=-.0011, fill=2.4, drift=1.2), 1.25),
    'spread': (-.10, .22, 13., (1, .80, .52), dict(low=(.34, .27, .17), high=(.050, .120, .25), glow=(1, .72, .40), shade=(.12, .13, .14), wide=.36, near=2.4, cloud=.6, haze=-.0010, fill=1.8, drift=3.1), 1.0),
    'notice': (.30, .17, 12., (1, .66, .34), dict(low=(.27, .150, .070), high=(.035, .060, .115), glow=(1, .60, .26), shade=(.040, .036, .044), wide=.40, near=3.0, cloud=.85, haze=-.0008, fill=2.2, drift=.4), 1.12),
    'field':  (-.34, .13, 10., (1, .77, .48), dict(low=(.30, .215, .120), high=(.040, .085, .175), glow=(1, .68, .34), shade=(.07, .07, .08), wide=.38, near=2.2, cloud=.8, haze=-.0011, fill=1.7, drift=5.2), 1.0),
    'make':   (2.6, .50, .35, (.55, .68, 1), dict(low=(.030, .034, .062), high=(.005, .009, .024), glow=(.55, .40, .42), shade=(.006, .008, .014), wide=.02, near=0., cloud=.55, haze=-.0010, fill=1.6, drift=2.3), 1.55),
    'hand':   (.20, .085, 10.5, (1, .50, .20), dict(low=(.24, .085, .034), high=(.022, .024, .058), glow=(1, .44, .15), shade=(.022, .018, .026), wide=.42, near=4.0, cloud=.95, haze=-.0008, fill=2.4, drift=.9), 1.30)}
# the opening film: seven shots, about two seconds each. frames; how the eye and the point it looks at travel; how much wider a tall (1:2) and a wide (16:9) frame look; where they look higher or lower
REEL = {
    'birth':  (48, (-.030, .000, -.012), (.020, .070, .006), (0, 0, .004), 1.30, 1.28, .010, .016),
    'spread': (40, (-.030, -.030, -.020), (.016, .026, .008), (.006, 0, .004), 1.32, 1.15, .012, .010),
    'notice': (42, (-.030, -.012, .004), (.022, .016, -.004), (0, 0, .002), 1.42, 1.40, .014, .022),
    'field':  (42, (-.022, -.10, .05), (.004, .00, .00), (0, 0, 0), 1.24, 1.08, .0, .0),
    'make':   (48, (-.05, -.02, -.10), (.05, .10, .05), (0, 0, .10), 1.22, 1.12, .0, .0),
    'hand':   (46, (-.09, -.06, .03), (.05, .06, -.01), (0, 0, 0), 1.34, 1.36, .0, -.046),
    'last':   (54, (.006, .020, .000), (.0, -.060, .010), (0, 0, -.010), 1.42, 1.40, -.022, .008)}
ORDER = list(REEL)
class Valley:
    def __init__(s, age, tall, grow=False, reel=None):
        s.reel = reel; s.age, s.tall, s.grow = age, tall, grow; q = STATE[age]; world(True); s.c = camera((0, 0, 0), (0, 1, 0), 30); s.c.rotation_mode = 'QUATERNION'; g = np.random.default_rng(3); s.F = []; s.T = []
        A, D = np.meshgrid(np.linspace(-.95, .95, 620), np.concatenate([np.linspace(.35, 9, 230), np.geomspace(9.05, 1500, 420)])); X, Y = np.sin(A) * D, np.cos(A) * D - 9; Z = land(X, Y) - {'birth': .35, 'notice': .35, 'hand': .35}.get(age, 0.) * sm(1.62, 1.2, np.hypot(X, Y)); d = np.abs(X - river(Y)); n1, n2 = fbm(X / 22, Y / 22, 5), fbm(X / 3, Y / 3, 4)
        rock = np.stack([.105 + .035 * n1, .092 + .03 * n1, .084 + .03 * n1], -1) * (1 + .5 * n2[..., None]); green = np.stack([.060 + .030 * n1, .098 + .030 * n1, .022 + .01 * n1], -1) * (1 + .3 * n2[..., None]); wet = np.exp(-(d / (wide(Y) * 1.5)) ** 2) * sm(30, 50, Y); C = rock * q['bare'] + green * (1 - q['bare'])
        if q.get('crop') or q.get('town'):   # strips of field between the river and the hills, each its own colour and its own way of furrows
            fl = sm(150, 95, np.abs(X - river(Y)) - Y * .12) * sm(34, 50, Y) * sm(900, 500, Y); u, v = X * .92 + Y * .38, Y * .92 - X * .38; ci, cj = np.floor(u / 26 + .3 * vn(v / 90, v * 0)).astype(int), np.floor(v / 46).astype(int); h = _t[ci & 255, cj & 255] * .5 + .5; fur = .5 + .5 * np.sin(np.where(_t[cj & 255, ci & 255] > 0, u, v) * 2.6); edge = np.minimum(np.abs(u / 26 % 1 - .5), np.abs(v / 46 % 1 - .5) + .1); S = np.array([(.38, .25, .060), (.30, .20, .055), (.12, .15, .035), (.10, .070, .045), (.42, .30, .085)])[np.clip((h * 5).astype(int), 0, 4)] * (.62 + .5 * fur[..., None]); fl = fl * (.35 if q.get('town') else 1.) * (edge < .47); C = C * (1 - fl[..., None]) + S * fl[..., None]
        C = np.clip(C * (1 - .55 * wet[..., None]), .004, 1); s.earth = mesh('land', np.stack([X, Y, Z], -1).reshape(-1, 3), sheet(*X.shape), surface('land', painted(.92, .8, 7.)), C.reshape(-1, 3))
        w = mesh('water', [(-900, 18, WATER), (900, 18, WATER), (900, 1500, WATER), (-900, 1500, WATER)], [(0, 1, 2, 3)], surface('water', water)); s.hills()
        s.z0 = float(land(np.array(0.), np.array(0.))); s.at = lambda x, y: float(land(np.array(float(x)), np.array(float(y)))); W = s.W = surface('wheat', wheat); s.near = {}
        if q['grass']: s.meadow(q, g)
        if q['trees']: s.wood(q, g)
        if q.get('village') or q.get('town'): s.homes(q, g)
        getattr(s, 'at_' + age)(np.random.default_rng(17)); s.m = motes(110, (1.3, 2.2, .7), .0011, 4, e={'birth': .8, 'make': .0, 'spread': 1.6}.get(age, 2.2), col=(1, .74, .44)); s.m.location = (0, -.6, s.z0 + .75); s.blue = cool(.35)
    def patch(s, R=1.7, deep=.030, wet=.40):
        """the earth right before us, true to the crumb; water stands where it is lowest"""
        r = np.concatenate([np.arange(.003, .60, .0011), np.geomspace(.601, R, 420)]); a = np.linspace(0, TAU, 1500, endpoint=False); rr, aa = np.meshgrid(r, a, indexing='ij'); x, y = np.cos(aa) * rr, np.sin(aa) * rr; m = deep * fbm(x / .30 + 3, y / .30, 4) + deep * .55 * fbm(x / .075, y / .075, 5, .55) + deep * .22 * fbm(x / .016, y / .016, 4, .6, True); m += .010 * np.exp(-(rr / .035) ** 2) - deep * wet * .1; z = land(x, y) * 1. + m; n, k = rr.shape; low = np.clip((-m - deep * (1 - wet) * .55) / (deep * .28), 0, 1)
        I = np.arange(n * k).reshape(n, k); F = np.stack([I[:-1], I[1:], np.roll(I, -1, 1)[1:], np.roll(I, -1, 1)[:-1]], -1).reshape(-1, 4); me = raw('patch', np.stack([x, y, z], -1).reshape(-1, 3), [], loose('earth', wetearth)); me.clear_geometry(); me.from_pydata(np.stack([x, y, z], -1).reshape(-1, 3).tolist(), [], F.tolist()); q = me.attributes.new('tone', 'FLOAT', 'POINT'); q.data.foreach_set('value', low.astype('f').ravel()); me.polygons.foreach_set('use_smooth', [True] * len(F)); put(me); s.micro = lambda X, Y: float(np.interp(math.hypot(X, Y), r, z[:, int((math.atan2(Y, X) % TAU) / TAU * k) % k]))
        return deep * (1 - wet) * .55
    def crumbs(s, n, R, k=1., seed=6):
        g = np.random.default_rng(seed); r, a = .012 + R * g.uniform(0, 1, n) ** 1.1, g.uniform(0, TAU, n); P = np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a], 1); P[:, 2] = [s.micro(x, y) - .0005 for x, y, _ in P]; f = Field(clods(loose('crumb', wetearth), 9), P, 5); f.size = np.minimum(.0030 / g.uniform(.04, 1, n) ** .72, .034) * k; f.pose(0, .5, 1., 1.)
    def ears(s, P, seed, kind=2, k=1., n=9, per=4, spread=.06): f = Field(tufts(s.W, n, per, kind, seed, spread), P, seed); f.size *= k; s.F.append(f); return f
    def at_birth(s, g):
        h = s.patch(); mesh('pool', [(-1.2, -1.2, s.z0 - h), (1.2, -1.2, s.z0 - h), (1.2, 1.2, s.z0 - h), (-1.2, 1.2, s.z0 - h)], [(0, 1, 2, 3)], loose('pool', lambda t: t.new('BsdfPrincipled', Base_Color=(.012, .010, .009), Roughness=.015, IOR=1.33).outputs[0])); s.crumbs(26000, 1.1)
        L = loose('young', youngskin); me, D, R = seedling(L); o = put(me, (0, 0, s.micro(.001, 0) - .004), (0, 0, .35), 1.); s.shoot = o; y = down(*seedling.hair); y.parent = o; m = o.modifiers.new('thick', 'SOLIDIFY'); m.thickness, m.offset = .00034, -1; d = drops(D, R, loose('dew', glass)); d.parent = o; d.visible_shadow = False
        for x, y, t, k in ((-.135, .20, 2.2, .72), (.19, .31, .9, .62), (.05, .62, 4., .8), (-.34, .55, 1., .7)): b = put(seedling(L, .050, 7)[0], (x, y, s.micro(x, y) - .003), (0, 0, t), k)
    def at_spread(s, g):
        """one flower, close, the morning sun coming through it; behind it the others, and the first wheat, wild"""
        st = loose('stem', youngskin); S_ = loose('silk', silk); K = loose('dark', plain((.012, .006, .016), .6)); M = (S_, st, K); G = s.G
        def stand(me, hair, at, t, k, fine=True):
            o = put(me, (*at, s.at(*at) - .004), (0, 0, t), k)
            if fine: h = down(*hair, l=(.0016, .0046), r=.000022, name='down'); h.parent = o
            return o
        s.shoot = stand(*poppy(M, .262, 3, .047, 1.0, (.10, -.16)), (.004, 0), .2, 1.); stand(*bud(M, .238, 4), (-.030, .030), 2.7, 1.); stand(*bud(M, .185, 9), (.058, .10), .5, .95); stand(*poppy(M, .235, 8, .040, .8, (-.2, -.1), hairs=900), (.085, .24), 1.4, 1.)
        L = [poppy(M, .25 + .02 * i, 20 + i, .038, .9 + .12 * i, (.1 * i - .1, -.25), (16, 26), hairs=1)[0] for i in range(4)]
        n = 620; P = np.stack([g.uniform(-3.4, 3.4, n), .34 + 7 * g.uniform(0, 1, n) ** 1.4, np.zeros(n)], 1); P = P[(fbm(P[:, 0] / .8 + 5, P[:, 1] / .8, 3) > -.02)]; P[:, 2] = land(P[:, 0], P[:, 1]) - .02; f = Field(L, P, 71); f.size *= g.uniform(.85, 1.3, len(P)); s.F.append(f)
        soft = loose('fine', lambda t: (lambda k, d, m: (d.inputs['Specular IOR Level'].__setattr__('default_value', .06), t.put(m.inputs[0], .62), t.l.new(d.outputs[0], m.inputs[1]), t.l.new(t.new('BsdfTranslucent', Color=k).outputs[0], m.inputs[2]), m.outputs[0])[-1])(*(lambda k: (k, t.new('BsdfPrincipled', Base_Color=k, Roughness=.75), t.n.new('ShaderNodeMixShader')))(t.mix((lambda n: (setattr(n, 'attribute_name', 'tone'), n.outputs['Fac'])[1])(t.n.new('ShaderNodeAttribute')), (.035, .085, .012), (.13, .24, .035)))))
        n = 2600; r, a = .13 + 1.5 * g.uniform(0, 1, n) ** 1.1, g.uniform(-1.3, 1.3, n); P = np.stack([np.sin(a) * r, np.cos(a) * r - .04, 0 * a], 1); P[:, 2] = land(P[:, 0], P[:, 1]) - .01; f = Field(blades(soft, 8, 9, .21, 9, .0015, 16), P, 72); f.size *= .75 + .5 * g.uniform(0, 1, n); s.F.append(f); s.wild(g, 520, .9, 7, lambda P: fbm(P[:, 0] / 1.1 + 2, P[:, 1] / 1.1, 3) > -.1)
    def wild(s, g, n, y0, y1, keep=None, seed=61):
        P = np.stack([g.uniform(-3, 3, n), g.uniform(y0, y1, n), np.zeros(n)], 1); P = P if keep is None else P[keep(P)]; P[:, 2] = land(P[:, 0], P[:, 1]) - .02; return s.ears(P, seed, 2, .82, 9, 2, .05)
    def at_notice(s, g):
        """an ear has fallen; from its grains it comes up green again. someone's hand comes near"""
        s.patch(1.7, .022, .0); s.crumbs(24000, 1.1, .9); L = tufts(s.W, 3, 1, 2, 91, .0, .06); lay = lambda k, x, y, t, l: put(L[k], (x, y, s.micro(x, y) + .010), (0, math.pi / 2 - .02, t), l)
        lay(0, -.30, .62, -1.02, .62); lay(1, .52, .55, 3.55, .55); C = [corn('corn', loose('corn', corn_mat), .0098, 72, 64, 90).data]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.data is C[0]]
        G = np.array([(-.012, -.002), (.030, .022), (-.050, .030), (.058, -.012), (-.085, .008), (.012, .060), (-.028, .080), (.090, .050), (-.120, .062), (.045, .110), (-.070, .130), (.004, -.040), (-.045, -.036), (.120, .010), (-.16, .02), (.15, .09), (.075, -.045)]); up = {0: .074, 1: .050, 2: .056, 5: .062, 8: .066, 9: .058, 4: .036, 15: .060}; turn = {0: .35}; Yg = loose('young', youngskin); dew = loose('dew', glass)
        for i, (x, y) in enumerate(G):
            z = s.micro(x, y); put(C[0], (x, y, z + .0014), (g.uniform(1.25, 1.75), g.uniform(-.2, .2), g.uniform(0, TAU)), g.uniform(.9, 1.1))
            if i in up:
                me, hair, T = sprout(Yg, 5 + i, up[i], 2 + (i % 3 != 1)); q = put(me, (x, y, z - .001), (g.normal(0, .06), g.normal(0, .06), turn.get(i, i * 1.3)), 1.); e = down(*hair, l=(.0004, .0011), r=.000014, name='edge'); e.parent = q; t = T[T[:, 2] > .018]; w = drops(t + (0, 0, -.0007), g.uniform(.0009, .0015, len(t)), dew); w.parent = q; w.visible_shadow = False; m = q.modifiers.new('thick', 'SOLIDIFY'); m.thickness = .00022
        z = s.micro(0, 0); hand(loose('hand', skin), loose('sleeve', linen((.30, .235, .165))), (.012, .160, z + .108), (.70, -.26, -.52), (.50, .06, .80)); light('AREA', .30, (.30, .10, .34), (-.02, .08, .12), .16, (1, .66, .36))
        s.wild(g, 1000, 1.7, 7, lambda P: (np.abs(P[:, 0] + .45) > .72) & (fbm(P[:, 0] / 1.1 + 2, P[:, 1] / 1.1, 3) > -.25))
    def at_field(s, g):
        n = 30000; P = np.stack([g.uniform(-1, 1, n), -3.0 + 11.5 * g.uniform(0, 1, n) ** 1.15, np.zeros(n)], 1); P[:, 0] *= 1.5 + (P[:, 1] + 3.6) * .80; way = lambda y: -.10 + .42 * np.sin((y + 3.) * .42); P = P[np.abs(P[:, 0] - way(P[:, 1])) > .33 + .05 * fbm(P[:, 0] / .3, P[:, 1] / .3, 2)]; P = P[P[:, 1] > -2.2]; P[:, 2] = land(P[:, 0], P[:, 1]) - .02; k = 1 + .10 * fbm(P[:, 0] / 1.4, P[:, 1] / 1.4, 3); a = P[:, 1] < -.4; f = s.ears(P[a], 63, 2, .98, 10, 3, .05); f.size *= k[a]; f = s.ears(P[~a], 64, False, 1., 8, 4, .06); f.size *= k[~a]; s.smoke(); H = np.array([(x, y, s.at(x, y) - .02) for x, y in ((-.245, -2.86), (-.33, -2.74), (-.17, -2.62), (-.40, -2.52), (-.27, -2.44), (.225, -2.92), (.315, -2.80), (.18, -2.58), (.38, -2.60), (.29, -2.42), (-.46, -2.78), (.46, -2.84))]); f = s.ears(H, 71, 2, 1., 12, 3, .06); f.size = np.array([1.14, 1.22, 1.0, 1.20, 1.08, 1.04, 1.22, .98, 1.18, 1.08, 1.24, 1.22]) * 1.03
        K = surface('skin', linen((.105, .070, .045))); R = surface('linen', linen((.150, .100, .062))); person(K, (float(way(1.3)), 1.3, s.at(way(1.3), 1.3) + .02), 'stand' if s.reel else 'walk', 1.72, 1.4, R); light('AREA', 30, (-1.5, -1.6, 2.3), (0, -2.8, 1.05), .7, (1, .70, .38)); light('AREA', 9, (1.5, -1.7, 1.9), (.2, -2.8, 1.05), .5, (1, .72, .42)); light('AREA', 5, (.9, -4.3, 2.0), (0, -2.7, 1.05), 1., (.72, .80, 1.))
    def smoke(s):
        """the hearths of the village"""
        def m(t):
            co = t.n.new('ShaderNodeTexCoord').outputs['Generated']; sep = t.n.new('ShaderNodeSeparateXYZ'); t.put(sep.inputs[0], co); x, z = sep.outputs[0], sep.outputs[2]; oi = t.n.new('ShaderNodeObjectInfo').outputs['Random']; q = t.n.new('ShaderNodeCombineXYZ'); t.put(q.inputs[0], x); t.put(q.inputs[1], t.math('MULTIPLY', oi, 40.)); t.put(q.inputs[2], t.math('MULTIPLY', z, 2.2)); n = t.noise(q.outputs[0], 2.4, 7, .6, .9); mid = t.math('ADD', .5, t.math('MULTIPLY', t.math('SUBTRACT', n, .5), t.math('MULTIPLY', z, 1.1))); wide_ = t.math('ADD', .035, t.math('MULTIPLY', z, .30)); d = t.math('DIVIDE', t.math('ABSOLUTE', t.math('SUBTRACT', x, mid)), wide_); a = t.math('MULTIPLY', t.math('MULTIPLY', t.ramp(d, 1., 0.), t.ramp(z, 1., .15)), t.ramp(n, .25, .7, .15, .62))
            e = t.new('Emission', Color=(.72, .56, .42), Strength=.75); tr = t.n.new('ShaderNodeBsdfTransparent'); mx = t.n.new('ShaderNodeMixShader'); t.put(mx.inputs[0], a); t.l.new(tr.outputs[0], mx.inputs[1]); t.l.new(e.outputs[0], mx.inputs[2]); return mx.outputs[0]
        M = loose('smoke', m); me = raw('smoke', [(-6, 0, 0), (6, 0, 0), (6, 0, 26), (-6, 0, 26)], [(0, 1, 2, 3)], M)
        for x, y, k in ((-14, 74, .62), (17, 88, .75), (-24, 104, .8), (30, 126, .9), (-6, 140, 1.), (9, 70, .5)): put(me, (x, y, s.at(x, y) + 4), (0, 0, 0), k)
    def at_make(s, g):
        a, b = lantern(); s.big = [put(a), put(b)]; l = bpy.data.lights.new('flame', 'POINT'); l.energy, l.color, l.shadow_soft_size = 7, (1, .46, .15), .15; s.flame = bpy.data.objects.new('flame', l); bpy.context.collection.objects.link(s.flame); f = s.wild(g, 260, -1.45, 1.2, lambda P: (P[:, 0] > .02 + .30 * (P[:, 1] + 1.45)) | (P[:, 0] < -.62 - .30 * (P[:, 1] + 1.45))); f.size *= 1.16; o = np.hypot(f.P[:, 0] - .20, f.P[:, 1] + .66); f.size = np.where(o < .46, np.minimum(f.size, .79 + .30 * np.clip((o - .30) / .16, 0, 1)), f.size); K = surface('skin', linen((.105, .070, .045))); R = surface('linen', linen((.150, .100, .062))); person(K, (-.86, 1.25, s.at(-.86, 1.25)), 'lift', 1.72, .9, R); person(K, (-.42, 1.45, s.at(-.42, 1.45)), 'look', 1.14, 1.1, R); s.lanterns(g)
    def at_hand(s, g):
        s.patch(2.4, .034, .0); s.crumbs(16000, 1.7, .9); W = s.W; L = []
        for k in range(7):   # what the cut leaves standing
            q = Plant(); e = np.random.default_rng(500 + k)
            for i in range(9): x, y, h = e.normal(0, .035), e.normal(0, .035), e.uniform(.05, .14); d = e.normal(0, .12, 2); q.tube([(x, y, -.02), (x + d[0] * h * .5, y + d[1] * h * .5, h * .5), (x + d[0] * h, y + d[1] * h, h), (x + d[0] * h, y + d[1] * h, h - .004)], [.0027, .0025, .0024, .0004], (.5, 1.), 8)
            L.append(q.mesh('stub%d' % k, W))
        y = np.arange(-1.9, 8, .17); P = np.concatenate([np.stack([np.arange(-1, 1.01, .055) * (1.5 + (v + 2.6) * .7), v + g.normal(0, .012, 37), np.zeros(37)], 1) for v in y]); P[:, 2] = land(P[:, 0], P[:, 1]) - .012; f = Field(L, P, 66); s.F.append(f)
        e = sheaf(W); e.location = (.36, -.90, s.z0 + .40); e.rotation_euler = (-.05, .10, 0)
        for x, y, t, k in ((-1.5, 3.2, 1., 1.), (1.9, 4.6, 2., 1.), (-2.6, 6.8, 3., 1.05), (.9, 8.4, 4., 1.)): e = sheaf(W, 70, int(x * 9 + 40)); e.location = (x, y, s.at(x, y) + .40); e.rotation_euler = (.05, .06, t)
        h = hook(loose('iron', iron), loose('oldwood', oldwood), .0132); h.location = (-.12, -1.10, s.z0 + .315); h.rotation_euler = (-.24, -.62, -.10); light('AREA', 30, (1.0, .9, 1.7), (-.1, -1.1, .35), 1.0, (1, .60, .30)); light('AREA', 46, (-1.55, -1.75, .62), (-.12, -1.1, .32), .55, (1, .62, .32)); light('AREA', 7, (-.5, -2.9, 1.9), (-.1, -1.1, .3), .9, (.62, .70, 1.)); light('AREA', 26, (-1.1, .1, .9), (-.12, -1.1, .35), .45, (1, .64, .34))
        K = surface('skin', linen((.105, .070, .045))); R = surface('linen', linen((.150, .100, .062))); person(K, (-.86, 2.6, s.at(-.86, 2.6)), 'give', 1.74, .06, R); person(K, (.12, 2.62, s.at(.12, 2.62)), 'take', 1.16, math.pi, R); s.seed = grain('seed', loose('grain', grain_mat), .034, 20, 16); s.seed.location = (-.30, 2.66, s.at(-.86, 2.6) + 1.05)
        s.wh = Field(tufts(W, 6, 6, True, 4, .10), np.array([(x, y, s.at(x, y) - .02) for x in np.arange(-9, 9, .14) for y in np.arange(8.6, 12, .22)]), 67); s.F.append(s.wh)
    def hills(s):
        """far mountains; the one peak by which the place is known again"""
        a, d = np.meshgrid(np.linspace(-1.0, 1.0, 900), np.linspace(1250, 5200, 260)); x, y = np.sin(a) * d, np.cos(a) * d; e = sm(1250, 2300, d) * sm(5200, 3600, d); peak = np.exp(-((a - .16) / .16) ** 2 - ((d - 2900) / 900) ** 2); z = -20 + e * (210 + 520 * (.5 + .5 * fbm(x / 900, y / 900, 7, .5, True)) + 860 * peak * (.72 + .28 * fbm(x / 420, y / 420, 6, .55, True))) + e * 60 * fbm(x / 160, y / 160, 5, .55, True)
        gz = np.hypot(np.gradient(z, axis=0) / 15.2, np.gradient(z, axis=1) / (d * .0022)); snow = sm(560, 820, z + 90 * fbm(x / 210, y / 210, 5)) * sm(1.75, .75, gz); c = np.array((.075, .080, .088)) * (1 - snow[..., None]) + np.array((.78, .82, .88)) * snow[..., None]; low = sm(420, 120, z)[..., None] * (0 if s.age == 'birth' else 1); c = c * (1 - low) + np.array((.030, .052, .030)) * low; mesh('hills', np.stack([x, y, z], -1).reshape(-1, 3), sheet(*x.shape), surface('hills', painted(.95, .7, .02), .16), c.reshape(-1, 3))
    def spots(s, g, n, reach, near=0., p=2., half=.78):
        a, r = g.uniform(-half, half, n), near + (reach - near) * g.uniform(0, 1, n) ** p; P = np.stack([np.sin(a) * r, np.cos(a) * r - 8.6, 0 * a], 1); P[:, 2] = land(P[:, 0], P[:, 1]); return P[np.abs(P[:, 0] - river(P[:, 1])) > np.where(P[:, 1] > 30, wide(P[:, 1]) * 1.25, 0)]
    def meadow(s, q, g):
        G = s.G = surface('grass', leafy((.040, .085, .010), (.20, .32, .050), (.16, .17, .03))); lush = {'spread': 1.15, 'notice': .62, 'make': .8, 'field': .5, 'hand': .0}[s.age]
        if lush:
            n = 15000; a, r = g.uniform(-1.1, 1.1, n), .34 + 6.4 * g.uniform(0, 1, n) ** 1.45; P = np.stack([np.sin(a) * r, np.cos(a) * r - 2.7, 0 * a], 1); o = (P[:, 1] > .75) if s.age == 'spread' else np.full(len(P), True); P, r = P[o], r[o]; P = P[(np.hypot(P[:, 0], P[:, 1]) > 1.15 + .35 * fbm(P[:, 0] / .4, P[:, 1] / .4, 2)) & (P[:, 1] > .4)] if s.age == 'notice' else P; r = np.full(len(P), 1.1) if s.age == 'notice' else r; P[:, 2] = land(P[:, 0], P[:, 1]) - .01; f = Field(blades(G), P, 10); f.size *= lush * (.75 + .6 * (.5 + .5 * fbm(P[:, 0] / .8, P[:, 1] / .8, 3))) * np.clip(r / 1.1, .35, 1); s.F.append(f)
            P = s.spots(g, 34000, 34, 5.6, 1.5); P = P[P[:, 1] > 2.4]; f = Field(grass(G), P, 11); f.size *= 1.1 + np.maximum(P[:, 1], 0) * .03; s.F.append(f)
        P = s.spots(g, 30000, 230, 24, 1.6); f = Field(grass(G, 4, 26, .8, 5, .02), P, 12); f.size *= 1.1 + P[:, 1] * .012; s.F.append(f)
    def wood(s, q, g):
        B, Lf = surface('bark', plain((.045, .032, .024))), surface('leaf', leafy((.030, .062, .010), (.115, .195, .030), (.13, .13, .025))); near = [tree(B, Lf, 30 + i, 9, 9000) for i in range(4)]; far = [tree(B, Lf, 40 + i, 9, 1100, True) for i in range(5)]
        P = s.spots(g, 15000, 900, 45, 1.25, .85); d = np.abs(P[:, 0] - river(P[:, 1])); keep = (fbm(P[:, 0] / 46, P[:, 1] / 46, 4) + sm(20, 130, d - P[:, 1] * .12) * 1.1 > .62 - .5 * (q['trees'] >= 1)) & (d > wide(P[:, 1]) * 1.5)
        if q['trees'] < 1: keep &= (d - P[:, 1] * .12 > 62) & (P[:, 1] > 60)
        P = P[keep]; P[:, 2] -= .2; f = Field(far, P, 31); f.size = np.random.default_rng(5).uniform(.75, 1.5, len(P)) * (1 + P[:, 1] * .0009); s.T.append(f)
        W = .62 if s.tall else 1.2; N = np.array([(-4.6 * W - 1.5, 7.0, 0), (5.2 * W + 1.0, 9.0, 0), (-9 * W - 2, 15, 0), (10 * W + 1, 19, 0), (-15 * W - 2, 27, 0)] + ([(17, 30, 0), (-13, 9, 0), (15, 13, 0)] if not s.tall else [])); N = N[:2] if q['trees'] < 1 else N; N[:, 2] = land(N[:, 0], N[:, 1]) - .1; f = Field(near, N, 33); f.size = np.array([1.05, .9, 1.1, 1.2, 1.2, 1.2, .9, 1.][:len(N)]) * (.8 if s.tall else .95); f.kind; s.T.append(f)
    def homes(s, q, g):
        wall = [surface('wall%d' % i, plain(c)) for i, c in enumerate(((.42, .35, .27), (.50, .43, .34), (.33, .26, .20)) if not q.get('town') else ((.115, .090, .072), (.15, .115, .088), (.085, .068, .058)))]; roof = [surface('roof%d' % i, plain(c)) for i, c in enumerate(((.20, .085, .045), (.16, .10, .06), (.11, .085, .07)))]; win = lit('window', (1, .47, .14), 30. if q.get('town') else 2.); L = []; town = q.get('town')
        for i in range(9): w, d = g.uniform(4.5, 8), g.uniform(4, 6); fl = 1 if not town and i % 3 else 2 if not town else int(g.integers(1, 4)); L.append(house(wall[i % 3], roof[i % 3], win, w, d, 2.7 * fl + .3, g.uniform(1.3, 2.4), i, fl))
        n = 1500 if town else 420; r = np.random.default_rng(21); y = r.uniform(62, 420 if town else 190, n); side = np.where(r.random(n) < .5, 1, -1); x = river(y) + side * (wide(y) * 1.7 + 4 + (r.uniform(0, 1, n) ** 1.3) * (46 + y * .22 if town else 40)); P = np.stack([x, y, land(x, y)], 1); keep = []; gap = 8.2 if town else 10.5
        for i, p in enumerate(P):
            if all((p[0] - P[j][0]) ** 2 + (p[1] - P[j][1]) ** 2 > gap ** 2 for j in keep): keep.append(i)
        P = P[keep]; Stand(L, P, r.normal(.25, .5, len(P)))
        if town:   # halls and towers: what a harvest too large to eat becomes
            T_ = [house(wall[i % 3], roof[i % 3], win, w, d, h, rr, 50 + i, f, fl) for i, (w, d, h, rr, f, fl) in enumerate(((6, 6, 25, 11, 6, False), (5, 5, 19, 9, 5, False), (17, 10, 10, 7, 2, False), (5.4, 5.4, 33, 15, 8, False)))]; at = [(24, 118, 0), (-30, 150, 1), (44, 176, 2), (6, 232, 3), (-52, 205, 0), (70, 250, 1), (-20, 290, 2), (38, 310, 3), (15, 160, 1)]; Q = np.array([(a, b, float(land(np.array(float(a)), np.array(float(b))))) for a, b, _ in at]); [Stand([T_[k]], [p], [.2]) for p, (_, _, k) in zip(Q, at)]
            yb = 96.; xb = float(river(np.array(yb))); wb = float(wide(np.array(yb))) * 1.9; V, F, S = [], [], 40   # a bridge
            for i in range(S + 1): u = i / S * 2 - 1; zt = WATER + 3.6 - 1.5 * u * u; arch = WATER - .5 + 2.9 * math.sqrt(max(0, 1 - ((u * 1.5 + .75) % 1.5 / .75 - 1) ** 2)) * .82; V += [(xb + u * wb, yb - 2, zt), (xb + u * wb, yb + 2, zt), (xb + u * wb, yb - 2, min(arch, zt - .5)), (xb + u * wb, yb + 2, min(arch, zt - .5))]
            for i in range(S): b = i * 4; F += [(b, b + 4, b + 5, b + 1), (b, b + 2, b + 6, b + 4), (b + 1, b + 5, b + 7, b + 3), (b + 2, b + 3, b + 7, b + 6)]
            mesh('bridge', V, F, wall[1], smooth_=False)
    def lanterns(s, r):
        """paper lights, let go from the town, up to where the stars are"""
        P_ = surface('paper', lambda t: (lambda c, sep: (t.l.new(c.outputs['Generated'], sep.inputs[0]), t.new('Emission', Color=(1, .47, .15), Strength=t.math('MULTIPLY', val(t, 'lamp', 1.), t.ramp(sep.outputs[2], 1.05, 0., .9, 5.2))).outputs[0])[1])(t.n.new('ShaderNodeTexCoord'), t.n.new('ShaderNodeSeparateXYZ')), .4); S, R = 14, ((0, .30), (.12, .40), (.45, .50), (.8, .46), (.96, .30), (1.04, .02)); V = [(math.cos(i / S * TAU) * q, math.sin(i / S * TAU) * q, z * 1.15) for z, q in R for i in range(S)]; F = [(j * S + i, j * S + (i + 1) % S, j * S + S + (i + 1) % S, j * S + S + i) for j in range(5) for i in range(S)]; o = mesh('lamp', V, F, P_); me = o.data; bpy.data.objects.remove(o); n = 210; y = r.uniform(34, 380, n); x = river(y) * .6 + r.normal(0, 1, n) * (7 + y * .20); s.lz = r.uniform(0, 1, n); s.lp = np.stack([x, y, 0 * x], 1); s.lsize = np.random.default_rng(2).uniform(.60, 1.05, n) * (1 + y * .0026); s.lo = [bpy.data.objects.new('l', me) for _ in range(n)]; [bpy.context.collection.objects.link(q) for q in s.lo]
        k = 900; a, e = r.uniform(-1, 1, k), r.uniform(.05, 1.2, k) ** .9; d = 5400.; m = bpy.data.materials.new('star'); m.use_nodes = True; t = T(m.node_tree); t.n.clear(); o = t.n.new('ShaderNodeOutputMaterial'); t.l.new(t.new('Emission', Color=(.85, .90, 1), Strength=2.6).outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; bm = bmesh.new(); z = r.uniform(.25, 1, k) ** 4
        for i in range(k): bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.6 + 5.5 * z[i], matrix=__import__('mathutils').Matrix.Translation((math.sin(a[i]) * math.cos(e[i]) * d, math.cos(a[i]) * math.cos(e[i]) * d, math.sin(e[i]) * d)))
        obj('stars', bm, m)
    def pose(s, t, u=1.):
        """t seconds for the wind. u 0..1: how far the first shoot has become a forest (birth to spread), or the town has lit its lamps"""
        az, el, e, col, sky, gain = LIGHT[s.age]
        if s.reel == 'birth': k = io(u); el = lerp(.095, .165, k); e = lerp(3.5, e, k); gain *= lerp(.62, 1., k); sky = {**sky, 'near': sky['near'] * lerp(.4, 1., k), 'glow': mixc((1, .40, .20), sky['glow'], k)}
        if s.grow:
            A, B = LIGHT['birth'], LIGHT['spread']; k = smooth(.15, .9, u); az, el, e, col = lerp(.30, .46, k), lerp(.060, .26, k), lerp(A[2], B[2], k), mixc(A[3], B[3], k); sky = {n: mixc(A[4][n], B[4][n], k) if isinstance(A[4][n], tuple) else lerp(A[4][n], B[4][n], k) for n in A[4]}; gain = lerp(A[5], B[5], k); sky['drift'] = 1.2 + u * .5
            front = lambda P, a, b, w: 1 - (1 - np.clip((lerp(a, b, u) - np.hypot(P[:, 0], P[:, 1]) ** .55) / w, 0, 1)) ** 2
            for f in s.F: f.pose(t * 1.4, .16, np.maximum(front(f.P, -2.2, 21, 2.4), .001), 1.2)
            for f in s.T: f.pose(t * .8, .02, np.maximum(front(f.P, -9, 44, 9.), .001), .5)
        else:
            for f in s.F: f.pose(1.3 + t * 1.4, .10 if s.reel == 'field' else .16, 1., 1.2)
            for f in s.T: f.pose(1.3 + t * .8, .02, 1., .5)
        if s.age == 'make':
            up = (s.lz + t * .028) % 1.; z = -10 + up ** .85 * (22 + s.lp[:, 1] * .62); [(setattr(o, 'location', (p[0] + math.sin(t * .5 + i) * .5, p[1], h)), setattr(o, 'scale', (k,) * 3)) for i, (o, p, h, k) in enumerate(zip(s.lo, s.lp, z, s.lsize * np.clip(up * 14, .01, 1) * max(smooth(.02, .45, u), .001)))]; sky = {**sky, 'lamp': lerp(.0, 1., smooth(0, .5, u))}
        sun(az, el, e, col, .012, {'notice': .62}.get(s.age, max(el, .37))); set_sky(**{'ripe': 1. if s.age in ('field', 'hand', 'make') else .75, 'lamp': .25, 'boil': .3, 'ember': 3. if s.age == 'hand' else 0., **sky}); s.blue.data.energy = {'birth': .55, 'make': .5}.get(s.age, .4)
        x, y, h, ax, az_, tv, roll, foc, blur = EYE[s.age]
        if s.age == 'make':
            for o in s.big: o.location = (.20, -.72 + t * .05, s.z0 + 1.02 + t * .16); o.rotation_euler = (.03 * math.sin(t), .035, .10 + t * .05)
            s.flame.location = Vector(s.big[0].location) + Vector((0, 0, -.05)); s.flame.data.energy = 7 * sky['lamp']
        s0 = float(land(np.array(0.), np.array(0.))); tv = tv if s.tall else tv * .62; f0 = foc
        if s.reel:
            _, a, b, c, wt, ww, ut, uw = REEL[s.reel]; q = [lerp(i, j, u) for i, j in zip(a, b)]; x += q[0]; y += q[1]; h += q[2]; ax += c[0] * u; az_ += c[2] * u + (ut if s.tall else uw); foc -= q[1]; tv *= wt if s.tall else ww
        return (x, y, h + s0), (ax, 0, az_ + s0), tv, roll, foc, (12 / tv) / (blur * f0 * 2 * tv * 1000), gain
def note(n, c, gain, shaft):
    from bpy_extras.object_utils import world_to_camera_view as W2
    l = bpy.data.objects['thesun']; p = W2(bpy.context.scene, c, c.matrix_world.translation - Vector(l['sky']) * -900); json.dump(dict(sun=[round(q, 5) for q in p], gain=round(gain, 4), shaft=round(shaft, 4)), open(n[:-4] + '.json', 'w'))
def setup(W, H, spp, blur):
    SKY.clear(); sc = reset('CYCLES', W, H, spp); cy = sc.cycles; cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces = 8, 2, 3, 7, 6; cy.adaptive_threshold = .012; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .4; r = sc.render.image_settings; r.file_format = 'OPEN_EXR'; r.color_depth = '16'; r.exr_codec = 'DWAA'; return sc
def shoot(sc, V, n, args, lo=None, hi=None, dt=1 / 24):
    c = V.c; c.animation_data_clear()
    for j in (-1, 1, 0):
        t, u = args(j); eye, aim, tv, roll, foc, ap, gain = V.pose(t, u); look(c, eye, aim, roll); c.keyframe_insert('location', frame=10 + j); c.keyframe_insert('rotation_quaternion', frame=10 + j)
    c.data.lens = 12 / tv; d = c.data.dof; d.use_dof = True; d.focus_distance = foc; d.aperture_fstop = ap; sc.frame_set(10); note(n, c, gain, .45 if V.age != 'make' else 0.); sc.render.filepath = n[:-4] + '~.exr'; bpy.ops.render.render(write_still=True); os.rename(n[:-4] + '~.exr', n)
if __name__ == '__main__':
    v = sys.argv[1:]; how, out, kind, H, spp = v[0], v[1], v[2], int(v[3]), int(v[4]); tall = kind == 'tall'; os.makedirs(out, exist_ok=True)
    if how == 'still':
        for a in v[5:]:
            n = f'{out}/{kind}_{list(STATE).index(a) + 1:04d}.exr'
            if os.path.exists(n): continue
            t0 = time.time(); sc = setup(H * 4 // 5 if tall else H * 2, H, spp, False); V = Valley(a, tall); print('built', a, round(time.time() - t0, 1), flush=True); shoot(sc, V, n, lambda j: (0., 1.)); print('S', a, round(time.time() - t0, 1), flush=True)
    elif how == 'reel':   # python ages.py reel OUT KIND HEIGHT SAMPLES SHOT [STEP] - every STEPth frame, those that exist are left alone
        a, step = v[5], int(v[6]) if len(v) > 6 else 1; N = REEL[a][0]; base = sum(REEL[q][0] for q in ORDER[:ORDER.index(a)]); L = [f for f in range(0, N, step) if not os.path.exists(f'{out}/{kind}_{base + f:04d}.exr')]
        if L: sc = setup(H // 2 if tall else H * 16 // 9, H, spp, False); sc.cycles.adaptive_threshold = .03; sc.render.use_persistent_data = True; V = Valley('birth' if a == 'last' else a, tall, reel=a)
        for f in L: t0 = time.time(); sc.cycles.seed = f; shoot(sc, V, f'{out}/{kind}_{base + f:04d}.exr', lambda j: (f / 24 * .6, f / (N - 1))); print('F', a, f, round(time.time() - t0, 1), flush=True)
