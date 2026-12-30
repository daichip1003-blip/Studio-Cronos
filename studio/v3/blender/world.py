"""The world of Studio-Cronos: a field ploughed in rings, wheat, and the mark standing in it - three sickles, one inside the other, around one grain.
Everything is made here by numbers; no bought or downloaded models. Needs `pip install bpy==5.2.6 numpy pillow`."""
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'blender'))
from common import reset, camera, light, obj

TAU = math.tau
lerp = lambda a, b, t: a + (b - a) * t
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
def smooth(a, b, x): x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x)

# ---------- node helpers
class T:
    """A small way to write shader trees: t('Math','MULTIPLY',a,b) gives the socket that comes out."""
    def __init__(s, tree): s.t, s.n, s.l = tree, tree.nodes, tree.links
    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.l.new(v, sock)
        elif v is not None:
            if hasattr(sock.default_value, '__len__') and not hasattr(v, '__len__'): v = [v] * len(sock.default_value)
            if hasattr(v, '__len__') and len(v) == 3 and len(sock.default_value) == 4: v = (*v, 1)
            sock.default_value = v
    def math(s, op, *a, clamp=False):
        m = s.n.new('ShaderNodeMath'); m.operation = op; m.use_clamp = clamp
        for i, v in enumerate(a): s.put(m.inputs[i], v)
        return m.outputs[0]
    def vec(s, op, *a):
        m = s.n.new('ShaderNodeVectorMath'); m.operation = op
        for i, v in enumerate(a): s.put(m.inputs[i], v)
        return m.outputs['Value' if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else 'Vector']
    def mix(s, f, a, b):
        m = s.n.new('ShaderNodeMix'); m.data_type = 'RGBA'; s.put(m.inputs[0], f); s.put(m.inputs[6], a); s.put(m.inputs[7], b); return m.outputs[2]
    def ramp(s, v, a, b, c=0., d=1.):
        m = s.n.new('ShaderNodeMapRange'); m.interpolation_type = 'SMOOTHSTEP'
        for i, q in enumerate((v, a, b, c, d)): s.put(m.inputs[i], q)
        return m.outputs[0]
    def noise(s, v, scale, detail=5, rough=.55, dist=0.):
        m = s.n.new('ShaderNodeTexNoise'); s.put(m.inputs['Vector'], v)
        for k, q in (('Scale', scale), ('Detail', detail), ('Roughness', rough), ('Distortion', dist)): s.put(m.inputs[k], q)
        return m.outputs[0]
    def new(s, kind, **k):
        m = s.n.new('ShaderNode' + kind)
        for a, v in k.items(): s.put(m.inputs[a.replace('_', ' ')], v)
        return m

# ---------- the air: one description of the sky, used by the sky itself and by everything that melts into it
SKY = {}   # name -> list of the nodes that hold a value which changes in time
def val(t, name, v=0.):
    if name in ('low', 'high', 'glow', 'shade'): n = t.n.new('ShaderNodeRGB')
    else: n = t.n.new('ShaderNodeValue'); n.outputs[0].default_value = v
    SKY.setdefault(name, []).append(n); return n.outputs[0]
def vsun(t):
    c = t.n.new('ShaderNodeCombineXYZ')
    for i, k in enumerate('xyz'): t.put(c.inputs[i], val(t, 'sun' + k))
    return c.outputs[0]
def set_sky(**k):
    for a, v in k.items():
        for n in SKY.get(a, []): n.outputs[0].default_value = (*v, 1) if isinstance(v, (tuple, list)) else v
def air(t, d, clouds):
    """colour of the air in direction d"""
    sep = t.n.new('ShaderNodeSeparateXYZ'); t.put(sep.inputs[0], d); z = sep.outputs[2]
    sun = vsun(t); c = t.math('MAXIMUM', t.vec('DOT_PRODUCT', d, sun), 0.)
    up = t.math('POWER', t.math('MAXIMUM', z, 0.), .55)
    base = t.mix(up, val(t, 'low'), val(t, 'high'))
    wide = t.math('MULTIPLY', t.math('POWER', c, 5.), val(t, 'wide')); near = t.math('MULTIPLY', t.math('POWER', c, 60.), val(t, 'near'))
    if clouds:   # long banks of cloud, lit from below where they stand near the sun
        x = t.math('DIVIDE', sep.outputs[0], t.math('ADD', t.math('MAXIMUM', z, .0), .11)); y = t.math('DIVIDE', sep.outputs[1], t.math('ADD', t.math('MAXIMUM', z, .0), .11))
        p = t.n.new('ShaderNodeCombineXYZ'); t.put(p.inputs[0], t.math('ADD', x, val(t, 'drift'))); t.put(p.inputs[1], t.math('MULTIPLY', y, 1.)); t.put(p.inputs[2], val(t, 'boil'))
        n = t.noise(p.outputs[0], .62, 9, .58, .5); m = t.math('MULTIPLY', t.math('MULTIPLY', t.ramp(n, .47, .72), t.ramp(z, .02, .16)), val(t, 'cloud', .8))
        edge = t.math('MULTIPLY', t.ramp(n, .47, .56), t.ramp(n, .70, .55)); glow = t.math('ADD', t.math('MULTIPLY', t.math('POWER', c, 9.), 3.2), .22)
        lit = t.vec('SCALE', val(t, 'glow')); lit.node.inputs['Scale'].default_value = 1; t.put(lit.node.inputs['Scale'], t.math('MULTIPLY', glow, t.math('ADD', t.math('MULTIPLY', edge, 1.1), .16)))
        base = t.mix(m, base, t.vec('ADD', lit, val(t, 'shade')))
    a = t.vec('SCALE', val(t, 'glow')); t.put(a.node.inputs['Scale'], t.math('ADD', wide, near) if clouds is not None else wide)
    return t.vec('ADD', base, a)
def world(clouds=True):
    w = bpy.context.scene.world; w.use_nodes = True; t = T(w.node_tree); t.n.clear()
    co = t.n.new('ShaderNodeTexCoord'); d = co.outputs['Generated']; cam = t.n.new('ShaderNodeLightPath').outputs['Is Camera Ray']
    bg = t.new('Background', Color=air(t, d, clouds)); t.put(bg.inputs['Strength'], t.math('ADD', cam, t.math('MULTIPLY', t.math('SUBTRACT', 1., cam), val(t, 'fill', 1.)))); o = t.n.new('ShaderNodeOutputWorld'); t.l.new(bg.outputs[0], o.inputs[0])

def surface(name, make, clear=1.):
    """A material that melts into the air with distance. make(t) gives its shader."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = T(m.node_tree); t.n.clear(); sh = make(t)
    g = t.n.new('ShaderNodeNewGeometry'); d = t.vec('MULTIPLY', g.outputs['Incoming'], (-1, -1, -1)); cd = t.n.new('ShaderNodeCameraData').outputs['View Distance']
    f = t.math('SUBTRACT', 1., t.math('EXPONENT', t.math('MULTIPLY', cd, t.math('MULTIPLY', val(t, 'haze', -.004), clear)))); ray = t.n.new('ShaderNodeLightPath').outputs['Is Camera Ray']
    e = t.new('Emission', Color=air(t, d, None)); mx = t.n.new('ShaderNodeMixShader'); t.put(mx.inputs[0], t.math('MULTIPLY', f, ray)); t.l.new(sh, mx.inputs[1]); t.l.new(e.outputs[0], mx.inputs[2])
    o = t.n.new('ShaderNodeOutputMaterial'); t.l.new(mx.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m

# ---------- the mark. one sickle: outer circle 1, inner circle a little to the right, both tips meet at 37 degrees
def sickle(s=1., t=.26, open_=.8, n=420):
    d = (1 - (1 - t) ** 2) / (2 * (open_ + 1 - t)); r = 1 - t + d; a = math.acos(open_)
    out = [(math.cos(q) * s, math.sin(q) * s) for q in np.linspace(a, TAU - a, n)]; b = math.atan2(math.sin(a), open_ - d)
    return out, [((math.cos(q) * r + d) * s, math.sin(q) * r * s) for q in np.linspace(b, TAU - b, n)]
RINGS = ((1., .26), (.665, .25), (.40, .25))
def iron(t):
    """forged: beaten all over, worn along the edges, with thin rings of gold let into it that time has half eaten"""
    co = t.n.new('ShaderNodeTexCoord').outputs['Object']; n = t.noise(co, .35, 10, .62); f = t.noise(co, 5., 6, .6); m = t.noise(co, 2.1, 3, .45); scr = t.noise(t.vec('MULTIPLY', co, (1, 1, .06)), 34., 5, .7, .3); r = t.vec('LENGTH', t.vec('MULTIPLY', co, (1, 0, 1)))
    vo = t.n.new('ShaderNodeTexVoronoi'); vo.feature = 'SMOOTH_F1'; t.put(vo.inputs['Vector'], co); t.put(vo.inputs['Scale'], 3.4); t.put(vo.inputs['Smoothness'], .8); beat = vo.outputs['Distance']
    w = t.math('ABSOLUTE', t.math('SINE', t.math('ADD', t.math('MULTIPLY', r, 7.2), t.math('MULTIPLY', m, .35)))); lines = t.math('POWER', w, 26.); worn = t.ramp(t.math('ADD', t.math('MULTIPLY', f, .6), t.math('MULTIPLY', n, .5)), .44, .60); gold = t.math('MULTIPLY', lines, worn)
    b = t.n.new('ShaderNodeBump'); t.put(b.inputs['Strength'], .60); t.put(b.inputs['Distance'], .10); t.put(b.inputs['Height'], t.math('SUBTRACT', t.math('ADD', t.math('ADD', t.math('MULTIPLY', n, .9), t.math('MULTIPLY', f, .30)), t.math('ADD', t.math('MULTIPLY', beat, .50), t.math('MULTIPLY', scr, .12))), t.math('MULTIPLY', lines, .75)))
    col = t.mix(t.ramp(n, .42, .62), (.022, .019, .018), (.10, .068, .042)); col = t.mix(t.math('MULTIPLY', t.ramp(scr, .60, .74), .5), col, (.26, .21, .17)); col = t.mix(gold, col, (.78, .46, .13))
    p = t.new('BsdfPrincipled', Base_Color=col, Metallic=.94, Roughness=t.mix(gold, t.math('ADD', t.ramp(f, .3, .7, .27, .52), t.math('MULTIPLY', scr, .12)), (.24, .24, .24))); t.l.new(b.outputs[0], p.inputs['Normal']); return p.outputs[0]
def grain_mat(t):
    co = t.n.new('ShaderNodeTexCoord').outputs['Object']; n = t.noise(t.vec('MULTIPLY', co, (6, 6, 1)), 3., 6)
    p = t.new('BsdfPrincipled', Base_Color=t.mix(n, (.42, .19, .045), (.86, .50, .16)), Roughness=.42); p.inputs['Subsurface Weight'].default_value = .35; p.inputs['Subsurface Radius'].default_value = (.5, .22, .06); p.inputs['Subsurface Scale'].default_value = .25
    t.put(p.inputs['Emission Color'], (1, .50, .13)); t.put(p.inputs['Emission Strength'], val(t, 'ember', 0.)); return p.outputs[0]
def grain(name, mat, h, seg=48, rows=40):
    """one grain of wheat, h tall: fat in the middle, pointed, a groove down the front"""
    V, F = [], []
    for j in range(rows + 1):
        u = j / rows; r = (math.sin(math.pi * min(1, u * .96 + .02)) ** .62) * .225 * h * (1.08 - .30 * u)
        for i in range(seg): a = i / seg * TAU; g = 1 - .46 * math.exp(-((a - TAU * .75) / .26) ** 2) * max(0, math.sin(math.pi * u)) ** .35; V.append((math.cos(a) * r * g, math.sin(a) * r * .86 * g, (u - .5) * h))
    for j in range(rows):
        for i in range(seg): k = (i + 1) % seg; F.append((j * seg + i, j * seg + k, j * seg + seg + k, j * seg + seg + i))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def corn_mat(t):
    co = t.n.new('ShaderNodeTexCoord').outputs['Object']; long_ = t.vec('MULTIPLY', co, (1, 1, .10)); n = t.noise(co, 5., 8, .62); w = t.noise(long_, 26., 7, .62, .6); f = t.noise(co, 95., 5, .7)
    b = t.n.new('ShaderNodeBump'); t.put(b.inputs['Strength'], .75); t.put(b.inputs['Distance'], .016); t.put(b.inputs['Height'], t.math('ADD', t.math('MULTIPLY', w, 1.25), t.math('ADD', t.math('MULTIPLY', n, .7), t.math('MULTIPLY', f, .22))))
    c = t.mix(t.ramp(n, .34, .66), (.26, .105, .026), (.70, .37, .105)); c = t.mix(t.ramp(w, .50, .30, 0., .55), c, (.11, .040, .012)); a = t.n.new('ShaderNodeAttribute'); a.attribute_name = 'deep'; c = t.mix(t.math('MULTIPLY', a.outputs['Fac'], .85), c, (.045, .016, .006))
    p = t.new('BsdfPrincipled', Base_Color=c, Roughness=t.ramp(w, .3, .7, .62, .40)); p.inputs['Subsurface Weight'].default_value = .30; p.inputs['Subsurface Radius'].default_value = (.5, .20, .05); p.inputs['Subsurface Scale'].default_value = .12; t.l.new(b.outputs[0], p.inputs['Normal'])
    t.put(p.inputs['Emission Color'], (1, .50, .13)); t.put(p.inputs['Emission Strength'], val(t, 'ember', 0.)); return p.outputs[0]
def corn(name, mat, h, seg=64, rows=56, hair=0):
    """the grain of the first shot, h tall: plump below the middle, blunt ends, a deep groove down the front, the germ at the foot of its back, a brush of hair on top"""
    V, F, D = [], [], []; q = np.random.default_rng(12)
    for j in range(rows + 1):
        u = j / rows; r = max(.03, 1 - abs(2 * u - 1) ** 2.25) ** .56 * (.258 - .075 * u) * h
        for i in range(seg):
            a = i / seg * TAU; d = abs((a - TAU * .75 + math.pi) % TAU - math.pi); lip = 1 + .13 * math.exp(-((d - .60) / .30) ** 2); g = lip - .66 * math.exp(-(abs(d) / .20) ** 1.3) * min(1, math.sin(math.pi * clamp(u * 1.04 - .02)) * 2.4); back = abs((a - TAU * .25 + math.pi) % TAU - math.pi)
            g -= .10 * math.exp(-((back - .55) / .12) ** 2) * math.exp(-((u - .16) / .11) ** 2) if u < .4 else 0; bend = .035 * h * math.sin(math.pi * u); V.append((math.cos(a) * r * g * 1.04, math.sin(a) * r * .90 * g + bend, (u - .5) * h)); D.append(clamp(math.exp(-(d / .13) ** 2) * math.sin(math.pi * u) * 1.2))
    for j in range(rows):
        for i in range(seg): k = (i + 1) % seg; F.append((j * seg + i, j * seg + k, j * seg + seg + k, j * seg + seg + i))
    F += [tuple(range(seg))[::-1], tuple(rows * seg + i for i in range(seg))]
    for i in range(hair):   # the brush
        a, e = q.uniform(0, TAU), q.uniform(0, 1) ** .6; p = np.array((math.cos(a) * e * .062 * h, math.sin(a) * e * .052 * h, (.497 - .055 * e * e) * h)); o = np.array((math.cos(a) * e * .42, math.sin(a) * e * .42, 1.)) + q.normal(0, .13, 3); o /= np.linalg.norm(o); L = q.uniform(.025, .075) * h; b = len(V); s1 = np.cross(o, (0, 1, .2)); s1 /= np.linalg.norm(s1); s2 = np.cross(o, s1)
        for t_ in (0, .5, 1): c = p + o * L * t_ + s1 * L * .10 * t_ * t_ * q.normal(); V += [tuple(c + (s1 * math.cos(z) + s2 * math.sin(z)) * .0017 * h * (1 - .8 * t_)) for z in (0, 2.1, 4.2)]; D += [0, 0, 0]
        F += [(b + m * 3 + z, b + m * 3 + (z + 1) % 3, b + m * 3 + 3 + (z + 1) % 3, b + m * 3 + 3 + z) for m in (0, 1) for z in range(3)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); at = me.attributes.new('deep', 'FLOAT', 'POINT'); at.data.foreach_set('value', D); me.polygons.foreach_set('use_smooth', [len(f) < 5 for f in F]); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def mark(R, z, mat=None, gmat=None):
    """stands upright in the plane y = 0, opens to the right as seen from -y. the back of each blade is thick, the inner edge sharp"""
    mat = mat or surface('iron', iron, .25); gmat = gmat or surface('grain', grain_mat); L = []
    for k, (s, w) in enumerate(RINGS):
        A, B = sickle(s, w); n = len(A); V = []; th = .085 * s
        M = [((a[0] * .72 + b[0] * .28), (a[1] * .72 + b[1] * .28)) for a, b in zip(A, B)]
        for i in range(n): e = min(1., math.sin(math.pi * i / (n - 1)) * 2.6) ** .6; V += [(A[i][0] * R, -th * e * R * .55, A[i][1] * R), (M[i][0] * R, -th * e * R, M[i][1] * R), (B[i][0] * R, 0, B[i][1] * R), (M[i][0] * R, th * e * R, M[i][1] * R), (A[i][0] * R, th * e * R * .55, A[i][1] * R)]
        F = [(i * 5 + a, i * 5 + b, i * 5 + 5 + b, i * 5 + 5 + a) for i in range(n - 1) for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 0))]
        me = bpy.data.meshes.new('sickle%d' % k); me.from_pydata(V, [], F); me.materials.append(mat); o = bpy.data.objects.new(me.name, me); bpy.context.collection.objects.link(o); o.location = (0, 0, z)
        e = o.modifiers.new('e', 'BEVEL'); e.width = .006 * R; e.segments = 2; e.limit_method = 'ANGLE'; e.angle_limit = .45; me.polygons.foreach_set('use_smooth', [False] * len(F)); L.append(o)
    g = grain('seed', gmat, .36 * R); g.location = (0, 0, z); return L, g

# ---------- wheat
def wheat(t):
    """light goes through it: that is what makes a field glow against the sun"""
    a = t.n.new('ShaderNodeAttribute'); a.attribute_name = 'tone'; oi = t.n.new('ShaderNodeObjectInfo').outputs['Random']; g = val(t, 'ripe', 1.); h = a.outputs['Fac']
    gold = t.mix(h, (.36, .23, .07), (.92, .66, .27)); green = t.mix(h, (.055, .145, .020), (.28, .46, .085)); c = t.mix(g, green, gold); c = t.mix(t.math('MULTIPLY', oi, .45), c, t.mix(g, (.10, .19, .03), (.66, .40, .12)))
    co = t.n.new('ShaderNodeTexCoord').outputs['Object']; nn = t.noise(t.vec('MULTIPLY', co, (1, 1, .22)), 900., 4, .6); c = t.mix(t.ramp(nn, .35, .65, .42, 0.), c, (.10, .045, .012)); bb = t.n.new('ShaderNodeBump'); t.put(bb.inputs['Strength'], .5); t.put(bb.inputs['Distance'], .0008); t.put(bb.inputs['Height'], nn)
    d = t.new('BsdfPrincipled', Base_Color=c, Roughness=.55); d.inputs['Specular IOR Level'].default_value = .22; t.l.new(bb.outputs[0], d.inputs['Normal']); tr = t.new('BsdfTranslucent', Color=c); m = t.n.new('ShaderNodeMixShader'); t.put(m.inputs[0], .52); t.l.new(d.outputs[0], m.inputs[1]); t.l.new(tr.outputs[0], m.inputs[2]); return m.outputs[0]
class Plant:
    def __init__(s): s.V, s.F, s.C = [], [], []
    def tube(s, P, R, tone, k=3):
        b = len(s.V)
        for j, (p, r) in enumerate(zip(P, R)):
            f = np.array(P[min(j + 1, len(P) - 1)]) - np.array(P[max(j - 1, 0)]); f = f / np.linalg.norm(f); u = np.cross(f, (0.3, 1, 0.1)); u /= np.linalg.norm(u); v = np.cross(f, u)
            for i in range(k): a = i / k * TAU; s.V.append(tuple(np.array(p) + (u * math.cos(a) + v * math.sin(a)) * r)); s.C.append(tone[0] + (tone[1] - tone[0]) * j / max(1, len(P) - 1))
        for j in range(len(P) - 1):
            for i in range(k): q = (i + 1) % k; s.F.append((b + j * k + i, b + j * k + q, b + j * k + k + q, b + j * k + k + i))
    def leaf(s, p, a, L, w, up, tone=.35):
        b = len(s.V); d = np.array((math.cos(a), math.sin(a), 0)); e = np.array((-d[1], d[0], 0)); n = 6
        for i in range(n + 1): u = i / n; q = np.array(p) + d * L * u * (1 - .15 * u) + np.array((0, 0, up * L * (u - 1.35 * u * u))); ww = w * math.sin(math.pi * min(1, .18 + u * .82)); s.V += [tuple(q - e * ww), tuple(q + e * ww)]; s.C += [tone, tone]
        s.F += [(b + i * 2, b + i * 2 + 1, b + i * 2 + 3, b + i * 2 + 2) for i in range(n)]
    def kernel(s, p, d, L, r, fine):
        k, rows = ((11, 9) if fine == 2 else (7, 5)) if fine else (4, 2); P = [np.array(p) + np.array(d) * L * j / rows for j in range(rows + 1)]; s.tube([tuple(q) for q in P], [max(.02, math.sin(math.pi * (j / rows * .9 + .06))) * r for j in range(rows + 1)], (.75, 1.), k)
    def skin(s, P, U, W, A, B, T_):
        """a closed skin round the path P: each ring lies at A along U and B along W"""
        n, k = A.shape; b = len(s.V); s.V += (P[:, None] + U[:, None] * A[..., None] + W[:, None] * B[..., None]).reshape(-1, 3).tolist(); s.C += np.clip(np.broadcast_to(T_, (n, k)), 0, 1).ravel().tolist(); I = np.arange(n * k).reshape(n, k) + b; N = np.roll(I, -1, 1); s.F += np.stack([I[:-1], N[:-1], N[1:], I[1:]], -1).reshape(-1, 4).tolist()
    def husk(s, p, d, t, o, L, w, tone, fine, awn, q):
        """one husk: a keeled boat that leaves the ear, closes back towards it and runs out into its bristle"""
        n, k = {2: (12, 18), 1: (8, 9), 0: (5, 5)}[fine]; v = np.linspace(0, 1, n); D = d * (1 - .62 * v[:, None] ** 1.3) + t * (.62 * v[:, None] ** 1.3) + o * (.16 * (1 - 2.1 * v[:, None])); D /= np.linalg.norm(D, axis=1, keepdims=True); P = p + np.concatenate([[(0, 0, 0)], np.cumsum(D[1:] * L / (n - 1), 0)]); X = np.cross(D, o); X /= np.linalg.norm(X, axis=1, keepdims=True); O = np.cross(X, D); a = np.arange(k) / k * TAU
        r = (v + .03) ** .42 * np.clip(1 - v ** 1.9, 0, 1) ** .80 * 1.22 + .035; c, z = np.cos(a), np.sin(a); rib = 1 + (.035 * np.cos(a * 9) if fine == 2 else 0) + q.normal(0, .012, (n, k)); keel = 1 + .20 * np.exp(-((a - math.pi / 2) / .26) ** 2)
        s.skin(P, X, O, w * r[:, None] * c * rib, w * r[:, None] * np.where(z > 0, z * .84 * keel, z * .42) * rib, tone + (.05 + .34 * v ** 1.4)[:, None] - .24 * np.exp(-v / .10)[:, None] + .10 * np.abs(c) ** 3)
        if awn > 0:   # the bristle: it starts where the husk points, then goes its own way
            m = {2: 12, 1: 7, 0: 4}[fine]; e = D[-1] + q.normal(0, .055, 3); turn = q.normal(0, .20, 3) + o * q.uniform(.02, .30); g = np.linspace(0, 1, m); E = e + turn * g[:, None] ** 1.3 + np.array((0, 0, -.10)) * g[:, None] ** 2; E /= np.linalg.norm(E, axis=1, keepdims=True); Q = P[-1] - D[-1] * L * .05 + np.concatenate([[(0, 0, 0)], np.cumsum(E[1:] * awn / (m - 1), 0)]); X = np.cross(E, (.31, .87, .38)); X /= np.linalg.norm(X, axis=1, keepdims=True); O = np.cross(X, E); a = np.arange(3) / 3 * TAU; r = (.00040 if fine else .00055) * (1 - g ** 1.5 * .88); s.skin(Q, X, O, r[:, None] * np.cos(a), r[:, None] * np.sin(a), tone + .22 + .12 * g[:, None])
    def ear(s, q, top, d, bow, k, fine, L=.108, N=21):
        """husks in two rows along a bending spine, three flowers and two glumes to a spikelet. no two sit alike. bow: how far it nods"""
        n = 40; g = np.linspace(0, 1, n); z = np.array((0, 0, 1.)); h = d * (1, 1, 0); h = h / np.linalg.norm(h) if np.linalg.norm(h) > .02 else np.array((1., 0, 0)); a0 = math.atan2(np.linalg.norm(d * (1, 1, 0)), d[2]); a = a0 + bow * g ** 1.2; Dn = h * np.sin(a)[:, None] + z * np.cos(a)[:, None]; L = L * k; A = top + np.concatenate([[(0, 0, 0)], np.cumsum(Dn[1:] * L / (n - 1), 0)]); side = np.cross(h, z); r0 = q.uniform(0, TAU); full = q.uniform(.90, 1.10); hue = q.normal(0, .07)
        X = side * math.cos(r0) + np.cross(Dn, side) * math.sin(r0); O = np.cross(Dn, X); c = np.arange(6) / 6 * TAU; s.skin(A, X, O, .0011 * k * np.cos(c)[None] * np.ones((n, 1)), .0011 * k * np.sin(c)[None] * np.ones((n, 1)), .3)
        for i in range(N + 1):
            u = min(i / N + q.normal(0, .006), 1); last = i == N; m = int(clamp(u) * (n - 1)); p, t, x, o = A[m], Dn[m], X[m], O[m]; e = 1 if i % 2 else -1; w = k * full * (.62 + .38 * smooth(0, .20, u)) * (1 - .30 * smooth(.68, 1, u)) * q.uniform(.91, 1.09); wide = q.uniform(.85, 1.20); tone = .56 + hue + q.normal(0, .06); aw = k * (.030 + .052 * smooth(0, .35, u)) * q.uniform(.80, 1.12) if fine or i % 2 == 0 else 0
            x_, o_ = (o, x) if last else (x, o); S = p + (0 if last else x_ * e * .0013 * k)
            def one(j, out, fan, up, l, r, a_, tn):
                dd = t + x_ * e * (0 if last else out) * wide + o_ * j * fan * wide + q.normal(0, .045, 3); dd /= np.linalg.norm(dd); n_ = x_ * e * (.15 if last else .75) + o_ * j * .72 + (o_ * .02 if j == 0 and last else 0); n_ = n_ - dd * (n_ @ dd); s.husk(S + t * up * k + o_ * j * .0011 * k, dd, t, n_ / np.linalg.norm(n_), l * w * q.uniform(.93, 1.07), r * w, tn, fine, a_, q)
            if fine: [one(j, .46, .46, -.0004, .0094, .0026, .004 * k if fine == 2 else 0, tone - .10) for j in (-1, 1)]
            [one(j, .40, .27, .0014, .0130, .0032, aw * q.uniform(.82, 1.08) * (q.random() > .05), tone + q.normal(0, .035)) for j in (-1, 1)]
            if fine: one(q.choice((-.2, .2)), .26, .10, .0046, .0110, .0027, aw * q.uniform(.45, .85) * (q.random() > .25), tone + .05)
    def straw(s, q, p, az, L, w, tone, dry=1.):
        """a leaf that has done its work: it rises, gives way, hangs and curls"""
        n = 20; g = np.linspace(0, 1, n); th = q.uniform(.75, 1.25) - (q.uniform(1.7, 2.7) * g ** q.uniform(.8, 1.5)) - .5 * smooth(0, 1, .5) * np.exp(-((g - q.uniform(.3, .6)) / .10) ** 2); da = q.normal(0, .5) * g ** 2; d = np.stack([np.cos(az + da), np.sin(az + da), 0 * g], 1); z = np.array((0, 0, 1.)); D = d * np.cos(th)[:, None] + z * np.sin(th)[:, None]; P = np.array(p) + np.concatenate([[(0, 0, 0)], np.cumsum(D[1:] * L / (n - 1), 0)]); e = np.stack([-d[:, 1], d[:, 0], 0 * g], 1); m = np.cross(D, e); tw = q.normal(0, 1.6) * dry * g ** 1.4 + .25 * np.sin(g * 9 + q.uniform(0, 6)) * dry; e, m = e * np.cos(tw)[:, None] + m * np.sin(tw)[:, None], m * np.cos(tw)[:, None] - e * np.sin(tw)[:, None]
        W = w * np.minimum(1, (g + .04) * 6) ** .5 * (1 - g ** 2.2) ** .9 + .0001; curl = np.interp(g, [0, .3, 1], [.7, .55, 1.5]) * dry; b = len(s.V); x = np.linspace(-1, 1, 7); an = x[None] * curl[:, None]; V = P[:, None] + e[:, None] * (np.sin(an) / curl[:, None] * W[:, None])[..., None] + m[:, None] * ((1 - np.cos(an)) / curl[:, None] * W[:, None])[..., None]; s.V += V.reshape(-1, 3).tolist(); s.C += np.clip(tone + .16 * np.abs(x)[None] - .10 * (np.abs(x) < .1)[None] + q.normal(0, .02, (n, 7)) - .15 * g[:, None], 0, 1).ravel().tolist(); I = np.arange(n * 7).reshape(n, 7) + b; s.F += np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4).tolist()
    def stalk(s, rnd, x, y, h, fine, nod=None):
        """a ripe plant: the straw bends a little at every joint, more below the ear, and the ear hangs by its own weight"""
        q = rnd; f = 0 if fine is False else 1 if fine is True else fine; az = q.uniform(0, TAU); lean = q.uniform(.01, .11); nod = float(np.clip(q.gamma(2.6, .16), .06, 1.15)) if nod is None else nod; n = {2: 34, 1: 16, 0: 8}[f]; g = np.linspace(0, 1, n); a = lean * (.4 + g) + .60 * nod * np.clip((g - .74) / .26, 0, 1) ** 1.8 + q.normal(0, .012) * np.sin(g * 9 + q.uniform(0, 6)); b = az + q.normal(0, .5) * (1 - g); D = np.stack([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)], 1); P = np.array((x, y, 0.)) + np.concatenate([[(0, 0, 0)], np.cumsum(D[1:] * h / (n - 1), 0)]); J = np.array((.16, .36, .60)) + q.normal(0, .02, 3); lig = J + (.10, .13, .15); R = np.interp(g, [0, .6, .8, 1], [.0021, .0018, .00135, .00115]); tone = .34 + .34 * g + q.normal(0, .05)
        for j, l in zip(J, lig): R = R + .00055 * np.exp(-((g - j) / .012) ** 2) + .00042 * ((g > j) & (g < l)); tone = tone - .30 * np.exp(-((g - j) / .014) ** 2) + .10 * ((g > j) & (g < l))
        X = np.cross(D, (.3, 1, .1)); X /= np.linalg.norm(X, axis=1, keepdims=True); O = np.cross(X, D); k = {2: 10, 1: 6, 0: 3}[f]; c = np.arange(k) / k * TAU; s.skin(P, X, O, R[:, None] * np.cos(c), R[:, None] * np.sin(c), tone[:, None])
        for i, l in enumerate(lig):
            if q.random() < (.85, .75, .60)[i]: s.straw(q, P[min(n - 1, int(l * (n - 1)))], az + i * math.pi + q.normal(0, .5), q.uniform(.11, .20), q.uniform(.0032, .0052), q.uniform(.22, .55)) if f else s.leaf(P[min(n - 1, int(l * (n - 1)))], q.uniform(0, TAU), .17, .005, .5)
        s.ear(q, P[-1], D[-1], .75 * nod, q.uniform(1.02, 1.20) * (1 if f else 1.10), f, q.uniform(.112, .138), int(q.integers(19, 23)) if f else 15)
    def grown(s, g, seed=5):
        """one plant at the age g, 0..1: first a spear, then leaf after leaf unrolls, at last the ear"""
        q = np.random.default_rng(seed); h = .015 + 1.0 * g ** 1.25; lean = .10 * g; f = lambda u: np.array((lean * u * u + .012 * math.sin(u * 5) * g, .03 * math.sin(u * 3.1) * g, h * u)); s.tube([tuple(f(u)) for u in np.linspace(0, 1, 14)], [lerp(.0052, .0024, u) * (.55 + .45 * g) for u in np.linspace(0, 1, 14)], (.05, .75), 12)
        for i, (born, at, a, L) in enumerate(((.0, .10, 2.6, .20), (.05, .20, -.5, .26), (.13, .34, 2.9, .30), (.24, .50, .1, .28), (.38, .66, 3.4, .22), (.5, .80, -.9, .15))):
            k = smooth(born, born + .34, g)
            if k <= 0: continue
            p = f(at); b = len(s.V); d = np.array((math.cos(a), math.sin(a), 0)); e = np.array((-d[1], d[0], 0)); n = 16; ang = lerp(1.45, .85, k); x, z = 0., 0.
            for m in range(n + 1):
                v = m / n; c = p + d * x + np.array((0, 0, z)); w = .0085 * (.45 + .55 * k) * min(1, (v + .05) * 5) ** .6 * (1 - v ** 2.4) ** .8 + .0002; tw = v * 1.1 * k; ee = e * math.cos(tw) + np.array((0, 0, 1)) * math.sin(tw); up = np.cross(d, ee) * w * .35; s.V += [tuple(c - ee * w + up), tuple(c), tuple(c + ee * w + up)]; s.C += [.55, .25, .55]; th = ang - v * v * 2.5 * k; x += math.cos(th) * L * k / n; z += math.sin(th) * L * k / n
            s.F += [(b + m * 3 + i_, b + m * 3 + i_ + 1, b + m * 3 + 4 + i_, b + m * 3 + 3 + i_) for m in range(n) for i_ in (0, 1)]
        k = smooth(.52, .86, g)
        if k > 0:
            top = f(1.); d = f(1.) - f(.93); d /= np.linalg.norm(d); s.ear(q, top, d, .35, .35 + .70 * k, 2)
        return s
    def data(s, me): me.clear_geometry(); me.from_pydata(s.V, [], s.F); a = me.attributes.get('tone') or me.attributes.new('tone', 'FLOAT', 'POINT'); a.data.foreach_set('value', s.C); me.polygons.foreach_set('use_smooth', [True] * len(s.F)); me.update()
    def mesh(s, name, mat):
        me = bpy.data.meshes.new(name); me.from_pydata(s.V, [], s.F); a = me.attributes.new('tone', 'FLOAT', 'POINT'); a.data.foreach_set('value', s.C); me.polygons.foreach_set('use_smooth', [True] * len(s.F)); me.materials.append(mat); return me
def tufts(mat, n=5, stalks=9, fine=False, seed=1, spread=.11, nod=None):
    L = []
    for k in range(n):
        r = np.random.default_rng(seed * 100 + k); p = Plant()
        for i in range(stalks): p.stalk(r, r.normal(0, spread * .5), r.normal(0, spread * .5), r.uniform(.82, 1.04), fine, nod)
        L.append(p.mesh('tuft%d_%d' % (seed, k), mat))
    return L
class Field:
    """Plants on many points. Each one stands on a small square face: turning the face bends the plant in the wind, its size is the plant's growth."""
    def __init__(s, meshes, P, seed=3):
        r = np.random.default_rng(seed); s.P = np.asarray(P, float); n = len(s.P); s.yaw = r.uniform(0, TAU, n); s.size = r.uniform(.86, 1.12, n); s.ph = r.uniform(0, TAU, n); s.kind = r.integers(0, len(meshes), n); s.sets = []
        for k, me in enumerate(meshes):
            i = np.where(s.kind == k)[0]; base = bpy.data.meshes.new('pts%d_%d' % (seed, k)); m = len(i); F = np.arange(m * 4).reshape(-1, 4); base.from_pydata(np.zeros((m * 4, 3)).tolist(), [], F.tolist()); b = bpy.data.objects.new(base.name, base); bpy.context.collection.objects.link(b); o = bpy.data.objects.new(me.name, me); bpy.context.collection.objects.link(o); o.parent = b
            b.instance_type = 'FACES'; b.use_instance_faces_scale = True; b.show_instancer_for_render = b.show_instancer_for_viewport = False; s.sets.append((i, base))
    def pose(s, t, wind=.12, grow=1., gust=1., cut=None):
        P = s.P; g = np.sin(P[:, 0] * .16 - t * 2.1 + np.sin(P[:, 1] * .09 + t * .5) * 1.6) * .6 + np.sin(P[:, 0] * .55 + P[:, 1] * .33 - t * 3.6) * .25 + np.sin(s.ph + t * 5.) * .13
        tx = wind * (.55 + g * gust); ty = wind * .35 * np.sin(P[:, 1] * .21 + t * 1.3 + s.ph * .3); N = np.stack([tx, ty, np.ones(len(P))], 1); N /= np.linalg.norm(N, axis=1, keepdims=True)
        U = np.stack([np.cos(s.yaw), np.sin(s.yaw), np.zeros(len(P))], 1); U -= N * (U * N).sum(1, keepdims=True); U /= np.linalg.norm(U, axis=1, keepdims=True); W = np.cross(N, U); k = s.size * grow; k = np.maximum(k if cut is None else k * cut, .001)[:, None] * .5
        Q = np.stack([P - U * k - W * k, P + U * k - W * k, P + U * k + W * k, P - U * k + W * k], 1)
        for i, me in s.sets: me.vertices.foreach_set('co', Q[i].astype('f').ravel()); me.update()

def clods(mat, n=7):
    """crumbs of earth"""
    from mathutils import noise as mn; L = []
    for k in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=.5); r = np.random.default_rng(70 + k); q = r.uniform(.6, 1.1, 3); o = Vector(r.uniform(0, 50, 3))
        for v in bm.verts: p = v.co.copy(); d = .62 + .42 * mn.fractal(p * 2.2 + o, 1., 2., 3) + .16 * mn.fractal(p * 7 + o, .8, 2., 4); v.co = Vector((p.x * q[0], p.y * q[1], p.z * q[2] * .8)) * d
        me = bpy.data.meshes.new('clod%d' % k); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(mat); L.append(me)
    return L
# ---------- the ground: ploughed in rings
def soil(t):
    p = t.n.new('ShaderNodeNewGeometry').outputs['Position']; n = t.noise(p, 1.7, 8, .65); f = t.noise(p, 22., 8, .7); c = t.mix(n, (.012, .009, .0075), (.058, .042, .032))
    b = t.n.new('ShaderNodeBump'); t.put(b.inputs['Strength'], .8); t.put(b.inputs['Distance'], .02); t.put(b.inputs['Height'], t.math('ADD', t.math('ADD', n, t.math('MULTIPLY', f, .55)), t.math('MULTIPLY', t.noise(p, 90., 6, .7), .5))); q = t.new('BsdfPrincipled', Base_Color=c, Roughness=t.ramp(f, .3, .7, .62, .95)); t.l.new(b.outputs[0], q.inputs['Normal']); return q.outputs[0]
def ground(R=400, step=.9, near=40, seg=360, amp=.10, mat=None, fine=6):
    r = np.unique(np.concatenate([np.arange(0.004, near, step / fine), np.geomspace(near, R, 60)])); a = np.linspace(0, TAU, seg, endpoint=False); rr, aa = np.meshgrid(r, a, indexing='ij'); fade = np.clip((near - rr) / near * 4, 0, 1)
    rng = np.random.default_rng(2); X, Y = np.cos(aa) * rr, np.sin(aa) * rr; lump = np.zeros(rr.shape)
    for i in range(46): q = rng.uniform(0, TAU); w = rng.uniform(1.2, 9 if fine < 9 else 22) * TAU / step / 3; lump += np.sin((X * math.cos(q) + Y * math.sin(q)) * w + rng.uniform(0, TAU)) / w
    lump /= max(1e-6, lump.std()); z = (np.cos(rr / step * TAU + lump * (.30 if fine < 9 else .16)) * -amp * .5 + lump * amp * .09) * fade; V = np.stack([np.cos(aa) * rr, np.sin(aa) * rr, z], -1).reshape(-1, 3); n = len(r)
    I = np.arange(n * seg).reshape(n, seg); F = np.stack([I[:-1], I[1:], np.roll(I, -1, 1)[1:], np.roll(I, -1, 1)[:-1]], -1).reshape(-1, 4); me = bpy.data.meshes.new('ground'); me.from_pydata(V.tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(mat or surface('soil', soil)); o = bpy.data.objects.new('ground', me); bpy.context.collection.objects.link(o); return o
def rows(r0, r1, step, gap, seed=1, keep=None, jitter=.08):
    """points along the rings"""
    g = np.random.default_rng(seed); L = []
    for r in np.arange(r0, r1, step):
        n = max(3, int(TAU * r / gap)); a = np.arange(n) / n * TAU + g.uniform(0, TAU); q = r + g.normal(0, jitter, n); L.append(np.stack([np.cos(a) * q, np.sin(a) * q, np.zeros(n)], 1))
    P = np.concatenate(L); return P[keep(P)] if keep else P

def sun(az, el, energy, color, size=.02, lamp=None):
    """az 0 = straight behind the mark (+y). also tells the sky where it is"""
    d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))); o = bpy.data.objects.get('thesun')
    if not o: l = bpy.data.lights.new('thesun', 'SUN'); o = bpy.data.objects.new('thesun', l); bpy.context.collection.objects.link(o)
    o.data.energy, o.data.color, o.data.angle = energy, color, size; e2 = el if lamp is None else lamp; o['sky'] = tuple(d); o.rotation_euler = (-Vector((math.sin(az) * math.cos(e2), math.cos(az) * math.cos(e2), math.sin(e2)))).to_track_quat('-Z', 'Y').to_euler(); set_sky(sunx=d.x, suny=d.y, sunz=d.z); return o
def look(c, eye, aim, roll=0.):
    from mathutils import Matrix
    c.location = eye; c.matrix_world = Matrix.Translation(eye) @ ((Vector(aim) - Vector(eye)).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(roll, 3, 'Z')).to_4x4()
GOLD = dict(low=(.17, .070, .024), high=(.012, .018, .034), glow=(1., .46, .14), shade=(.020, .017, .022), wide=.42, near=5., cloud=.95, haze=-.0016, drift=0., boil=0.)
