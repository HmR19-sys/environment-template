"""Core helpers: colours, materials, outlines, primitives, easing, per-frame baking."""

import json
import math
import os
import random
import subprocess

import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

REEL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE_DIR = os.path.join(REEL_DIR, "cache")
os.makedirs(CACHE_DIR, exist_ok=True)
FPS = 30

# --------------------------------------------------------------------------- colour


def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexc(h, a=1.0):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (srgb_to_lin(r), srgb_to_lin(g), srgb_to_lin(b), a)


def mix(a, b, t):
    if isinstance(a, (tuple, list, Vector)):
        return type(a)(x + (y - x) * t for x, y in zip(a, b)) if not isinstance(a, Vector) else a.lerp(b, t)
    return a + (b - a) * t


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


# --------------------------------------------------------------------------- easing


def ease_in_out(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_in(t):
    t = clamp(t)
    return t ** 3


def ease_out_back(t, s=1.70158):
    t = clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1


def ease_out_elastic(t):
    t = clamp(t)
    if t in (0, 1):
        return t
    return 2 ** (-10 * t) * math.sin((t * 10 - 0.75) * (2 * math.pi / 3)) + 1


def bounce_out(t):
    """Drop with two decreasing bounces."""
    t = clamp(t)
    n1, d1 = 7.5625, 2.75
    if t < 1 / d1:
        return n1 * t * t
    if t < 2 / d1:
        t -= 1.5 / d1
        return n1 * t * t + 0.75
    if t < 2.5 / d1:
        t -= 2.25 / d1
        return n1 * t * t + 0.9375
    t -= 2.625 / d1
    return n1 * t * t + 0.984375


def prog(f, a, b):
    """0..1 progress of frame f across [a, b]."""
    if b <= a:
        return 1.0 if f >= a else 0.0
    return clamp((f - a) / (b - a))


def pop(f, start, dur=8, over=1.08, base=0.8):
    """Scale pop base -> over -> 1.0 in `dur` frames (0 before start)."""
    if f < start:
        return 0.0
    t = (f - start) / dur
    if t >= 1:
        return 1.0
    if t < 0.6:
        return mix(base, over, ease_out(t / 0.6))
    return mix(over, 1.0, ease_in_out((t - 0.6) / 0.4))


def pop_in(f, start, dur=8):
    """0 -> overshoot -> 1 scale for props appearing."""
    if f < start:
        return 0.0
    return ease_out_back(prog(f, start, start + dur), 2.2)


def squash_pop(f, start):
    """Emotion change: 4 frames squash 92%, 4 frames stretch 106%, settle. Returns (xy, z)."""
    t = f - start
    if t < 0 or t > 14:
        return 1.0, 1.0
    if t < 4:
        z = mix(1.0, 0.92, ease_out(t / 4))
    elif t < 8:
        z = mix(0.92, 1.06, ease_in_out((t - 4) / 4))
    else:
        z = mix(1.06, 1.0, ease_in_out((t - 8) / 6))
    return 1.0 / math.sqrt(z), z


def noise1(x, seed=0):
    """Smooth 1D value noise in [-1, 1]."""
    i = math.floor(x)
    fr = x - i

    def h(n):
        r = random.Random(n * 7919 + seed * 104729)
        return r.uniform(-1, 1)

    u = fr * fr * (3 - 2 * fr)
    return h(i) * (1 - u) + h(i + 1) * u


def shake(f, start, dur=8, amp=0.6, freq=18, seed=1):
    """CM8 camera shake: returns (rx, ry) in degrees."""
    if f < start or f > start + dur:
        return 0.0, 0.0
    k = 1 - (f - start) / dur
    t = (f - start) / FPS * freq
    return amp * k * noise1(t * 1.7, seed), amp * k * noise1(t * 1.3, seed + 5)


class Keys:
    """Piecewise keyed values with per-segment easing. Values: float, tuple or dict."""

    def __init__(self, *pairs, ease=ease_in_out):
        self.k = sorted(pairs, key=lambda p: p[0])
        self.ease = ease

    def at(self, f):
        k = self.k
        if f <= k[0][0]:
            return k[0][1]
        if f >= k[-1][0]:
            return k[-1][1]
        for (f0, v0), (f1, v1) in zip(k, k[1:]):
            if f0 <= f <= f1:
                t = self.ease((f - f0) / (f1 - f0)) if f1 > f0 else 1.0
                return lerp_any(v0, v1, t)
        return k[-1][1]


def lerp_any(a, b, t):
    if isinstance(a, dict):
        out = {}
        for key in set(a) | set(b):
            va, vb = a.get(key, b.get(key)), b.get(key, a.get(key))
            out[key] = lerp_any(va, vb, t)
        return out
    if isinstance(a, str):
        return a if t < 0.5 else b
    if isinstance(a, (tuple, list)):
        return tuple(lerp_any(x, y, t) for x, y in zip(a, b))
    return a + (b - a) * t


# --------------------------------------------------------------------------- materials

_MATS = {}


def mat(name, color, rough=0.6, metal=0.0, emit=None, strength=0.0, coat=0.0, sss=0.0,
        alpha=1.0, trans=0.0, sheen=0.0, ior=1.45, spec=0.5):
    key = name
    if key in _MATS and _MATS[key].name in bpy.data.materials:
        return _MATS[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    col = hexc(color) if isinstance(color, str) else color
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["IOR"].default_value = ior
    b.inputs["Specular IOR Level"].default_value = spec
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.05
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.45, 0.25)
        b.inputs["Subsurface Scale"].default_value = 0.02
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if emit is not None:
        b.inputs["Emission Color"].default_value = hexc(emit) if isinstance(emit, str) else emit
        b.inputs["Emission Strength"].default_value = strength
    if trans:
        b.inputs["Transmission Weight"].default_value = trans
        m.use_screen_refraction = True
        m.blend_method = "BLEND" if alpha < 1 else "OPAQUE"
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        m.blend_method = "BLEND"
        m.shadow_method = "HASHED"
        m.show_transparent_back = False
    m.diffuse_color = col
    _MATS[key] = m
    return m


def emit_mat(name, color, strength=4.0):
    """Pure emissive (unlit) material."""
    if name in _MATS and _MATS[name].name in bpy.data.materials:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hexc(color) if isinstance(color, str) else color
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    m.shadow_method = "NONE"
    _MATS[name] = m
    return m


def fade_emit_mat(name, color, strength=4.0):
    """Emission mixed with transparency; animate node 'Mix' Fac for fade (1 = visible)."""
    if name in _MATS and _MATS[name].name in bpy.data.materials:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hexc(color) if isinstance(color, str) else color
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.name = "Mix"
    mx.inputs[0].default_value = 1.0
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    m.blend_method = "BLEND"
    m.shadow_method = "NONE"
    _MATS[name] = m
    return m


def gradient_emit_mat(name, c_center, c_edge, strength=1.0, radial=True):
    """Radial (spherical) gradient emission for backdrops / glow rings, alpha falls off."""
    if name in _MATS and _MATS[name].name in bpy.data.materials:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL" if radial else "LINEAR"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = hexc(c_edge)
    ramp.color_ramp.elements[1].color = hexc(c_center)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(tc.outputs["Object"], gr.inputs[0])
    nt.links.new(gr.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], em.inputs[0])
    nt.links.new(em.outputs[0], out.inputs[0])
    m.shadow_method = "NONE"
    _MATS[name] = m
    return m


def glow_mat(name, color, strength=3.0):
    """Additive soft glow disc: spherical gradient emission fading to transparent."""
    if name in _MATS and _MATS[name].name in bpy.data.materials:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL"
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 2.0
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hexc(color)
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    add = nt.nodes.new("ShaderNodeAddShader")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.name = "Mix"
    nt.links.new(tc.outputs["Object"], gr.inputs[0])
    nt.links.new(gr.outputs[0], pw.inputs[0])
    nt.links.new(pw.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], add.inputs[0])
    nt.links.new(tr.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    m.blend_method = "BLEND"
    m.shadow_method = "NONE"
    _MATS[name] = m
    return m


def outline_mat():
    name = "OUTLINE"
    if name in _MATS and _MATS[name].name in bpy.data.materials:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hexc("#1A1A24")
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs[0], out.inputs[0])
    m.use_backface_culling = True
    m.shadow_method = "NONE"
    m.diffuse_color = hexc("#1A1A24")
    _MATS[name] = m
    return m


def add_outline(obj, thick=0.006):
    """Inverted-hull toon outline (constant-ish width via per-object thickness)."""
    if obj.type != "MESH" or thick <= 0:
        return
    om = outline_mat()
    if om.name not in [s.material.name for s in obj.material_slots if s.material]:
        obj.data.materials.append(om)
    idx = [i for i, s in enumerate(obj.material_slots) if s.material == om][0]
    sm = obj.modifiers.new("Outline", "SOLIDIFY")
    sm.thickness = thick
    sm.offset = 1.0
    sm.use_flip_normals = True
    sm.use_rim = False
    sm.material_offset = idx
    sm.use_even_offset = False
    sm.use_quality_normals = False


# --------------------------------------------------------------------------- objects

COLL = None


def link(obj):
    coll = COLL or bpy.context.scene.collection
    if obj.name not in coll.objects:
        coll.objects.link(obj)
    return obj


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.05
    e.location = loc
    e.rotation_euler = [math.radians(a) for a in rot]
    link(e)
    if parent is not None:
        e.parent = parent
    return e


def _mesh_obj(name, bm, material=None, smooth=True, parent=None, loc=(0, 0, 0), rot=(0, 0, 0),
              scale=(1, 1, 1), outline=0.006):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    link(ob)
    if material is not None:
        me.materials.append(material)
    ob.location = loc
    ob.rotation_euler = [math.radians(a) for a in rot]
    ob.scale = scale
    if parent is not None:
        ob.parent = parent
    if outline:
        add_outline(ob, outline)
    return ob


def sphere(name, r=1.0, material=None, seg=32, rings=16, **kw):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    return _mesh_obj(name, bm, material, **kw)


def hemi(name, r=1.0, material=None, keep="top", seg=32, rings=16, **kw):
    """Half sphere (open) keeping z>=0 (top) or z<=0 (bottom)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    kill = [v for v in bm.verts if (v.co.z < -1e-5 if keep == "top" else v.co.z > 1e-5)]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    return _mesh_obj(name, bm, material, **kw)


def cyl(name, r=1.0, depth=1.0, material=None, seg=32, cap=True, bevel=0.0, **kw):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=seg, radius1=r, radius2=r, depth=depth)
    if bevel > 0:
        edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6 and abs(abs(e.verts[0].co.z) - depth / 2) < 1e-6]
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=3, affect="EDGES", profile=0.5)
    return _mesh_obj(name, bm, material, **kw)


def cone(name, r1=1.0, r2=0.0, depth=1.0, material=None, seg=32, **kw):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=depth)
    return _mesh_obj(name, bm, material, **kw)


def box(name, size=(1, 1, 1), material=None, bevel=0.0, seg=3, **kw):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, min(size) * 0.49), segments=seg,
                        affect="EDGES", profile=0.5)
    kw.setdefault("smooth", bevel > 0)
    ob = _mesh_obj(name, bm, material, **kw)
    if bevel > 0:
        ob.data.use_auto_smooth = True
        ob.data.auto_smooth_angle = math.radians(40)
    return ob


def torus(name, R=1.0, r=0.25, material=None, seg=48, mseg=12, arc=None, **kw):
    """Torus in XY plane. arc=(a0,a1) degrees keeps only that angular range (open ends capped by caps)."""
    bm = bmesh.new()
    verts = []
    a0, a1 = (0, 360) if arc is None else arc
    closed = arc is None
    n = seg if closed else seg + 1
    for i in range(n):
        u = math.radians(a0 + (a1 - a0) * i / seg)
        ring = []
        for j in range(mseg):
            v = 2 * math.pi * j / mseg
            x = (R + r * math.cos(v)) * math.cos(u)
            y = (R + r * math.cos(v)) * math.sin(u)
            z = r * math.sin(v)
            ring.append(bm.verts.new((x, y, z)))
        verts.append(ring)
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        a, b = verts[i], verts[(i + 1) % n]
        for j in range(mseg):
            bm.faces.new((a[j], b[j], b[(j + 1) % mseg], a[(j + 1) % mseg]))
    if not closed:
        # round caps
        for ring, u in ((verts[0], a0), (verts[-1], a1)):
            c = bm.verts.new(((R) * math.cos(math.radians(u)), R * math.sin(math.radians(u)), 0))
            for j in range(mseg):
                try:
                    bm.faces.new((ring[j], ring[(j + 1) % mseg], c))
                except ValueError:
                    pass
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh_obj(name, bm, material, **kw)


def tube_path(name, pts, r=0.01, material=None, closed=False, res=6, bevel_res=4, **kw):
    """Smooth tube along points (curve with bevel converted to mesh)."""
    cu = bpy.data.curves.new(name + "_c", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = bevel_res
    cu.use_fill_caps = True
    cu.resolution_u = res
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    sp.use_cyclic_u = closed
    ob = bpy.data.objects.new(name, cu)
    link(ob)
    if material:
        cu.materials.append(material)
    return to_mesh(ob, **kw)


def to_mesh(ob, outline=0.006, parent=None, loc=None, rot=None, scale=None, smooth=True):
    """Convert curve/text object into mesh object (new object), delete original."""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    name = ob.name
    mats = [s.material for s in ob.material_slots]
    bpy.data.objects.remove(ob)
    nob = bpy.data.objects.new(name, me)
    link(nob)
    me.materials.clear()
    for m in mats:
        me.materials.append(m)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
        me.use_auto_smooth = True
        me.auto_smooth_angle = math.radians(35)
    if loc is not None:
        nob.location = loc
    if rot is not None:
        nob.rotation_euler = [math.radians(a) for a in rot]
    if scale is not None:
        nob.scale = scale
    if parent is not None:
        nob.parent = parent
    if outline:
        add_outline(nob, outline)
    return nob


def plane(name, w=1.0, h=1.0, material=None, outline=0.0, **kw):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    for v in bm.verts:
        v.co.x *= w
        v.co.y *= h
    kw.setdefault("smooth", False)
    return _mesh_obj(name, bm, material, outline=outline, **kw)


def disc(name, r=1.0, material=None, seg=48, outline=0.0, **kw):
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=seg, radius=r)
    kw.setdefault("smooth", False)
    return _mesh_obj(name, bm, material, outline=outline, **kw)


def glow_disc(name, r, color, strength=1.5, **kw):
    """Soft additive glow (radial falloff to transparent). Built at radius 1 then scaled."""
    o = disc(name, 1.0, glow_mat("Glow_%s_%.2f" % (color, strength), color, strength), **kw)
    o.scale = (r, r, r)
    return o


def star_mesh(name, r1=1.0, r2=0.45, depth=0.3, points=5, material=None, **kw):
    bm = bmesh.new()
    top, bot = [], []
    for i in range(points * 2):
        a = math.pi / 2 + math.pi * i / points
        r = r1 if i % 2 == 0 else r2
        top.append(bm.verts.new((r * math.cos(a), r * math.sin(a), depth / 2 * 0.3)))
        bot.append(bm.verts.new((r * math.cos(a), r * math.sin(a), -depth / 2 * 0.3)))
    ct = bm.verts.new((0, 0, depth / 2))
    cb = bm.verts.new((0, 0, -depth / 2))
    n = len(top)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((top[i], top[j], ct))
        bm.faces.new((bot[j], bot[i], cb))
        bm.faces.new((top[j], top[i], bot[i], bot[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kw.setdefault("smooth", False)
    return _mesh_obj(name, bm, material, **kw)


def drop_mesh(name, r=1.0, material=None, **kw):
    """Teardrop (sweat/drool) pointing up +Z."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=r)
    for v in bm.verts:
        if v.co.z > 0:
            k = v.co.z / r
            s = 1 - k ** 0.8
            v.co.x *= s
            v.co.y *= s
            v.co.z *= 1.6
    return _mesh_obj(name, bm, material, **kw)


def set_vis(ob, visible):
    """Toggle render visibility including children (we key scale instead when animating)."""
    ob.hide_render = not visible
    ob.hide_viewport = not visible
    for c in ob.children:
        set_vis(c, visible)


def all_children(ob):
    out = [ob]
    for c in ob.children:
        out.extend(all_children(c))
    return out


# --------------------------------------------------------------------------- 3D text

_SHAPES = None
_SHAPE_FILE = os.path.join(CACHE_DIR, "text_shapes.json")
SYS_PY = "/usr/local/bin/python3"


def _shape(s):
    global _SHAPES
    if _SHAPES is None:
        _SHAPES = json.load(open(_SHAPE_FILE, encoding="utf-8")) if os.path.exists(_SHAPE_FILE) else {}
    if s not in _SHAPES:
        tmp_in = os.path.join(CACHE_DIR, "_in.json")
        tmp_out = os.path.join(CACHE_DIR, "_out.json")
        json.dump([s], open(tmp_in, "w", encoding="utf-8"), ensure_ascii=False)
        subprocess.check_call([SYS_PY, os.path.join(REEL_DIR, "tools", "shape_text.py"), tmp_in, tmp_out])
        _SHAPES.update(json.load(open(tmp_out, encoding="utf-8")))
        json.dump(_SHAPES, open(_SHAPE_FILE, "w", encoding="utf-8"), ensure_ascii=False)
    return _SHAPES[s]


def prefetch_text(strings):
    global _SHAPES
    _shape(strings[0]) if strings else None
    missing = [s for s in strings if s not in _SHAPES]
    if not missing:
        return
    tmp_in = os.path.join(CACHE_DIR, "_in.json")
    tmp_out = os.path.join(CACHE_DIR, "_out.json")
    json.dump(missing, open(tmp_in, "w", encoding="utf-8"), ensure_ascii=False)
    subprocess.check_call([SYS_PY, os.path.join(REEL_DIR, "tools", "shape_text.py"), tmp_in, tmp_out])
    _SHAPES.update(json.load(open(tmp_out, encoding="utf-8")))
    json.dump(_SHAPES, open(_SHAPE_FILE, "w", encoding="utf-8"), ensure_ascii=False)


def text3d(name, s, size=0.2, depth=0.04, bevel=0.005, material=None, align="center", outline=0.004,
           parent=None, loc=(0, 0, 0), rot=(90, 0, 0), side_mat=None):
    """Extruded, HarfBuzz-shaped text facing -Y (readable from a camera at -Y) by default.

    Each glyph is filled as its own curve (overlapping glyph parts would punch holes otherwise),
    then all glyph meshes are joined into one object.
    """
    data = _shape(s)
    w = data["width"] * size
    ox = {"center": -w / 2, "left": 0.0, "right": -w}[align]
    oy = -0.32 * size  # roughly centre vertically on x-height
    parts = []
    for gi, glyph in enumerate(data.get("glyphs") or [data["contours"]]):
        cu = bpy.data.curves.new("%s_g%d" % (name, gi), "CURVE")
        cu.dimensions = "2D"
        cu.fill_mode = "BOTH"
        cu.extrude = depth / 2
        cu.bevel_depth = bevel
        cu.bevel_resolution = 2
        cu.resolution_u = 6
        for c in glyph:
            if len(c) < 2:
                continue
            sp = cu.splines.new("BEZIER")
            sp.bezier_points.add(len(c) - 1)
            for bp, (x, y, lx, ly, rx, ry) in zip(sp.bezier_points, c):
                bp.co = (x * size + ox, y * size + oy, 0)
                bp.handle_left = (lx * size + ox, ly * size + oy, 0)
                bp.handle_right = (rx * size + ox, ry * size + oy, 0)
                bp.handle_left_type = bp.handle_right_type = "FREE"
            sp.use_cyclic_u = True
        ob = bpy.data.objects.new("%s_g%d" % (name, gi), cu)
        link(ob)
        if material:
            cu.materials.append(material)
        parts.append(to_mesh(ob, outline=0))
    bm = bmesh.new()
    for p in parts:
        bm.from_mesh(p.data)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in parts:
        bpy.data.objects.remove(p)
    for pl in me.polygons:
        pl.use_smooth = True
    me.use_auto_smooth = True
    me.auto_smooth_angle = math.radians(35)
    o = bpy.data.objects.new(name, me)
    link(o)
    if material:
        me.materials.append(material)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    if parent is not None:
        o.parent = parent
    if outline:
        add_outline(o, outline)
    o["text_width"] = w
    return o


def latin_text3d(name, s, size=0.2, depth=0.04, bevel=0.005, material=None, outline=0.004, parent=None,
                 loc=(0, 0, 0), rot=(90, 0, 0)):
    cu = bpy.data.curves.new(name + "_c", "FONT")
    cu.body = s
    cu.size = size
    cu.extrude = depth / 2
    cu.bevel_depth = bevel
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    ob = bpy.data.objects.new(name, cu)
    link(ob)
    if material:
        cu.materials.append(material)
    return to_mesh(ob, outline=outline, parent=parent, loc=loc, rot=rot)


# --------------------------------------------------------------------------- per-frame bake


class Baker:
    """Collect per-frame update callbacks and tracked channels, then key every frame (linear)."""

    def __init__(self):
        self.cbs = []
        self.tracks = []
        self.post = []

    def on(self, fn):
        self.cbs.append(fn)
        return fn

    def track(self, target, *paths):
        for p in paths:
            self.tracks.append((target, p))

    def track_obj(self, *objs, loc=True, rot=True, scale=True):
        for o in objs:
            if loc:
                self.tracks.append((o, "location"))
            if rot:
                self.tracks.append((o, "rotation_euler"))
            if scale:
                self.tracks.append((o, "scale"))

    def track_input(self, sock, name="default_value"):
        self.tracks.append((sock, name))

    def bake(self, f0, f1, pad=1):
        sc = bpy.context.scene
        seen = set()
        uniq = []
        for t, p in self.tracks:
            k = (id(t), p)
            if k not in seen:
                seen.add(k)
                uniq.append((t, p))
        self.tracks = uniq
        for f in range(f0 - pad, f1 + pad + 1):
            for cb in self.cbs:
                cb(f)
            for t, p in self.tracks:
                try:
                    t.keyframe_insert(p, frame=f)
                except Exception as e:  # pragma: no cover
                    print("key fail", t, p, e)
        for cb in self.post:
            cb()
        # linear interpolation everywhere (motion blur samples between frames)
        for a in bpy.data.actions:
            for fc in a.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"


def look_at_rot(src, dst, roll=0.0):
    d = Vector(dst) - Vector(src)
    q = d.to_track_quat("-Z", "Y")
    e = q.to_euler()
    if roll:
        m = q.to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, "Z")
        e = m.to_euler()
    return e
