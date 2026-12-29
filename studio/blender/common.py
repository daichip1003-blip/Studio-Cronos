"""Shared helpers for the studio's Blender scenes. Run without a screen: python scene.py (needs `pip install bpy==5.2.6`)."""
import bpy, bmesh, math, random
from mathutils import Vector

def reset(engine='CYCLES', w=960, h=540, spp=32):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = engine
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    c = s.cycles
    c.samples, c.use_denoising, c.use_adaptive_sampling = spp, True, True
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 5, 2, 4
    c.caustics_reflective = c.caustics_refractive = False
    s.render.use_persistent_data = True
    s.view_settings.view_transform = 'AgX'
    s.world = bpy.data.worlds.new('w')
    return s

def sky(tree, vector, lit, dark, toward, tight):
    """The air's colour in one direction: `lit` around the place the light comes from, `dark` away from it. World and fog share it, so things melt into the sky behind them."""
    n, l = tree.nodes, tree.links
    dot, rng, mix = n.new('ShaderNodeVectorMath'), n.new('ShaderNodeMapRange'), n.new('ShaderNodeMix')
    dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = Vector(toward).normalized()
    pw = n.new('ShaderNodeMath')
    pw.operation, pw.inputs[1].default_value = 'POWER', tight
    mix.data_type = 'RGBA'
    l.new(vector, dot.inputs[0]); l.new(dot.outputs['Value'], rng.inputs['Value'])
    l.new(rng.outputs['Result'], pw.inputs[0]); l.new(pw.outputs['Value'], mix.inputs[0])
    mix.inputs[6].default_value, mix.inputs[7].default_value = (*dark, 1), (*lit, 1)
    return mix.outputs[2]

def world(lit, dark, toward, tight, strength=1.0):
    t = bpy.context.scene.world.node_tree
    if not t:
        bpy.context.scene.world.use_nodes = True
        t = bpy.context.scene.world.node_tree
    t.nodes.clear()
    co, bg, o = t.nodes.new('ShaderNodeTexCoord'), t.nodes.new('ShaderNodeBackground'), t.nodes.new('ShaderNodeOutputWorld')
    t.links.new(sky(t, co.outputs['Generated'], lit, dark, toward, tight), bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    t.links.new(bg.outputs['Background'], o.inputs['Surface'])

def fogged(name, color, rough, metal, fog, near, far, power=1.0, emit=None, bump=0.0, scale=3.0):
    """A principled surface that fades into the air with distance from the camera: thick fog at no cost."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out, mix = n.new('ShaderNodeOutputMaterial'), n.new('ShaderNodeMixShader')
    p = n.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Roughness'].default_value, p.inputs['Metallic'].default_value = rough, metal
    if emit:
        p.inputs['Emission Color'].default_value = (*emit[0], 1)
        p.inputs['Emission Strength'].default_value = emit[1]
    if bump:
        t, b = n.new('ShaderNodeTexNoise'), n.new('ShaderNodeBump')
        co = n.new('ShaderNodeTexCoord')
        t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = scale, 9
        b.inputs['Strength'].default_value = bump
        l.new(co.outputs['Object'], t.inputs['Vector'])
        l.new(t.outputs['Fac'], b.inputs['Height'])
        l.new(b.outputs['Normal'], p.inputs['Normal'])
        r = n.new('ShaderNodeMapRange')
        r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = max(rough - .18, .03), min(rough + .22, 1)
        l.new(t.outputs['Fac'], r.inputs['Value'])
        l.new(r.outputs['Result'], p.inputs['Roughness'])
    air = n.new('ShaderNodeEmission')
    if isinstance(fog, dict):
        g, neg = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeVectorMath')
        neg.operation, neg.inputs[1].default_value = 'MULTIPLY', (-1, -1, -1)
        l.new(g.outputs['Incoming'], neg.inputs[0])
        l.new(sky(m.node_tree, neg.outputs['Vector'], **fog), air.inputs['Color'])
    else: air.inputs['Color'].default_value = (*fog, 1)
    cam, rng, pw = n.new('ShaderNodeCameraData'), n.new('ShaderNodeMapRange'), n.new('ShaderNodeMath')
    rng.inputs['From Min'].default_value, rng.inputs['From Max'].default_value = near, far
    pw.operation, pw.inputs[1].default_value = 'POWER', power
    l.new(cam.outputs['View Distance'], rng.inputs['Value'])
    l.new(rng.outputs['Result'], pw.inputs[0])
    l.new(pw.outputs['Value'], mix.inputs['Fac'])
    l.new(p.outputs['BSDF'], mix.inputs[1])
    l.new(air.outputs['Emission'], mix.inputs[2])
    l.new(mix.outputs['Shader'], out.inputs['Surface'])
    return m

def obj(name, bm, mat, bevel=0.0):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    me.materials.append(mat)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments, b.limit_method = bevel, 2, 'ANGLE'
    return o

def ring(name, mat, r_in, r_out, thick, teeth=0, tooth=0.0, seg=240, bevel=.02, axis='Y', holes=0, inner=False):
    """A flat gear ring standing upright (its axis along Y). teeth sit outside, or inside when asked."""
    bm = bmesh.new()
    n = teeth * 8 if teeth else seg
    A, B = [], []
    for i in range(n):
        a = i / n * math.tau
        k = tooth if teeth and i % 8 in (0, 1, 2, 3) else 0
        ro, ri = (r_out, r_in - k) if inner else (r_out + k, r_in)
        A.append((math.cos(a) * ro, math.sin(a) * ro)); B.append((math.cos(a) * ri, math.sin(a) * ri))
    f = [[bm.verts.new((x, y, z)) for x, z in P] for P, y in ((A, -thick/2), (B, -thick/2), (A, thick/2), (B, thick/2))]
    for i in range(n):
        j = (i + 1) % n
        for p, q in ((0, 1), (1, 3), (3, 2), (2, 0)):
            bm.faces.new((f[p][i], f[p][j], f[q][j], f[q][i]))
    return obj(name, bm, mat, bevel)

def box(name, mat, size, loc=(0, 0, 0), rot=(0, 0, 0), bevel=.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    o = obj(name, bm, mat, bevel)
    o.location, o.rotation_euler = loc, rot
    return o

def ball(name, mat, r, loc, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=r)
    for f in bm.faces: f.smooth = True
    o = obj(name, bm, mat); o.location, o.scale = loc, scale
    return o

def cone(name, mat, r1, r2, depth, loc, rot=(0, 0, 0), seg=24):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=depth)
    for f in bm.faces: f.smooth = len(f.verts) == 4
    o = obj(name, bm, mat); o.location, o.rotation_euler = loc, rot
    return o

def light(kind, energy, loc, target=(0, 0, 0), size=1.0, color=(1, 1, 1)):
    d = bpy.data.lights.new('l', kind)
    d.energy, d.color = energy, color
    if kind == 'AREA': d.size = size
    elif kind == 'SUN': d.angle = size
    else: d.shadow_soft_size = size
    o = bpy.data.objects.new('l', d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

def camera(loc, target, lens=35, shift=(0, 0)):
    d = bpy.data.cameras.new('c')
    d.lens, d.sensor_fit = lens, 'VERTICAL'
    d.sensor_height, d.shift_x, d.shift_y, d.clip_end = 24, shift[0], shift[1], 2000
    o = bpy.data.objects.new('c', d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = o
    return o

def render(path):
    s = bpy.context.scene
    s.render.image_settings.file_format = 'PNG'
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
