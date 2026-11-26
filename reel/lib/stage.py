"""Render settings, world, camera rig and the seven lighting rigs (L1-L7)."""

import math

import bpy
from mathutils import Vector

from . import core
from .core import hexc, empty, link, mix, clamp, look_at_rot, FPS

# --------------------------------------------------------------------------- render


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    core._MATS.clear()
    core.COLL = None
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    sc = bpy.context.scene
    return sc


def setup_render(scale=1.0, samples=8, mblur=True):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.fps = FPS
    sc.render.resolution_x = 1080
    sc.render.resolution_y = 1920
    sc.render.resolution_percentage = int(round(scale * 100))
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.compression = 15
    sc.render.film_transparent = False
    e = sc.eevee
    e.taa_render_samples = samples
    e.use_bloom = True
    e.bloom_threshold = 0.9
    e.bloom_intensity = 0.08
    e.bloom_radius = 6.0
    e.use_gtao = True
    e.gtao_distance = 0.4
    e.gtao_factor = 1.0
    e.use_soft_shadows = True
    e.shadow_cube_size = "512"
    e.shadow_cascade_size = "1024"
    e.use_shadow_high_bitdepth = True
    e.use_ssr = False
    e.use_ssr_refraction = True
    e.ssr_quality = 0.25
    e.use_motion_blur = mblur
    e.motion_blur_shutter = 0.5
    e.motion_blur_steps = 1
    e.motion_blur_position = "CENTER"
    e.light_threshold = 0.05
    e.volumetric_tile_size = "8"
    e.volumetric_samples = 32
    vs = sc.view_settings
    vs.view_transform = "AgX"
    vs.look = "AgX - Medium High Contrast"
    vs.exposure = 0.0
    vs.gamma = 1.0
    sc.display_settings.display_device = "sRGB"
    return sc


def world(color="#141C42", strength=0.3, keyed=None):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = hexc(color)
    bg.inputs[1].default_value = strength
    return bg


def volume_haze(density=0.02, color="#FFD9A8", anisotropy=0.4):
    sc = bpy.context.scene
    nt = sc.world.node_tree
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = density
    vol.inputs["Color"].default_value = hexc(color)
    vol.inputs["Anisotropy"].default_value = anisotropy
    out = nt.nodes["World Output"]
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    return vol


# --------------------------------------------------------------------------- camera


class Cam:
    """Camera with look-at target, lens, DOF, roll and additive shake; keyed per frame."""

    def __init__(self, name="Cam", lens=35, fstop=4.0, dof=True):
        cd = bpy.data.cameras.new(name)
        cd.sensor_fit = "AUTO"
        cd.sensor_width = 36
        cd.lens = lens
        cd.clip_start = 0.01
        cd.clip_end = 200
        cd.dof.use_dof = dof
        cd.dof.aperture_fstop = fstop
        cd.dof.aperture_blades = 7
        self.ob = bpy.data.objects.new(name, cd)
        link(self.ob)
        bpy.context.scene.camera = self.ob
        self.data = cd

    def set(self, pos, target, lens=None, focus=None, fstop=None, roll=0.0, shake=(0, 0)):
        self.ob.location = pos
        e = look_at_rot(pos, target, roll)
        self.ob.rotation_euler = e
        if shake != (0, 0):
            self.ob.rotation_euler.x += math.radians(shake[0])
            self.ob.rotation_euler.z += math.radians(shake[1])
        if lens is not None:
            self.data.lens = lens
        if focus is None:
            focus = (Vector(target) - Vector(pos)).length
        self.data.dof.focus_distance = max(0.02, focus)
        if fstop is not None:
            self.data.dof.aperture_fstop = fstop

    def track(self, baker):
        baker.track_obj(self.ob, scale=False)
        baker.track(self.data, "lens")
        baker.track(self.data.dof, "focus_distance", "aperture_fstop")


def orbit_pos(center, radius, az_deg, height):
    """Camera position on a circle around center; az 0 = in front (-Y)."""
    a = math.radians(az_deg)
    c = Vector(center)
    return (c.x + radius * math.sin(a), c.y - radius * math.cos(a), c.z + height)


# --------------------------------------------------------------------------- lights


def area(name, loc, target, color, power, size=1.0, shape="DISK", shadow=True, soft=0.2, dist=None):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = shape
    ld.size = size
    ld.color = hexc(color)[:3]
    ld.energy = power
    ld.use_shadow = shadow
    ld.shadow_soft_size = soft
    if dist:
        ld.use_custom_distance = True
        ld.cutoff_distance = dist
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = look_at_rot(loc, target)
    link(ob)
    return ob


def point(name, loc, color, power, radius=0.1, shadow=True, dist=None):
    ld = bpy.data.lights.new(name, "POINT")
    ld.color = hexc(color)[:3]
    ld.energy = power
    ld.shadow_soft_size = radius
    ld.use_shadow = shadow
    if dist:
        ld.use_custom_distance = True
        ld.cutoff_distance = dist
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    link(ob)
    return ob


def spot(name, loc, target, color, power, angle=40, blend=0.5, radius=0.15, shadow=True):
    ld = bpy.data.lights.new(name, "SPOT")
    ld.color = hexc(color)[:3]
    ld.energy = power
    ld.spot_size = math.radians(angle)
    ld.spot_blend = blend
    ld.shadow_soft_size = radius
    ld.use_shadow = shadow
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = look_at_rot(loc, target)
    link(ob)
    return ob


def sun(name, direction_from, color, power, angle=8):
    ld = bpy.data.lights.new(name, "SUN")
    ld.color = hexc(color)[:3]
    ld.energy = power
    ld.angle = math.radians(angle)
    ob = bpy.data.objects.new(name, ld)
    ob.rotation_euler = look_at_rot(direction_from, (0, 0, 0))
    link(ob)
    return ob


RIGS = {
    # key colour, key power, fill colour, fill power, rim colour, rim power, world colour, world strength
    "L1": dict(key="#7C93FF", kp=300, fill="#FFC46B", fp=70, rim="#8FD3FF", rp=240, world="#141C42", ws=0.6),
    "L2": dict(key="#A7B3C9", kp=320, fill="#6A7AA0", fp=160, rim="#8FD3FF", rp=140, world="#4A5670", ws=0.75),
    "L3": dict(key="#F2A65A", kp=230, fill="#8FA9E0", fp=60, rim="#FFD08A", rp=140, world="#4A5C8C", ws=0.5),
    "L4": dict(key="#FFF2D6", kp=95, fill="#C4D3F2", fp=30, rim="#FFFFFF", rp=55, world="#C2CDE6", ws=0.5),
    "L5": dict(key="#FFE1A0", kp=130, fill="#C7D6F5", fp=32, rim="#F7C948", rp=120, world="#D2D6E0", ws=0.55),
    "L6": dict(key="#F2B45A", kp=210, fill="#9A8CD8", fp=80, rim="#FFB38A", rp=150, world="#6A5A8A", ws=0.55),
    "L7": dict(key="#FFFFFF", kp=120, fill="#FFFFFF", fp=32, rim="#46C8E8", rp=150, world="#141C42", ws=0.5),
}


class Rig:
    """Key / fill / rim around a subject, oriented from the camera direction (key from screen right)."""

    def __init__(self, code, subject=(0, 0, 0.6), cam_from=(0, -3, 1.0), scale=1.0, rim=None, key_side=1,
                 world_on=True, dist=None):
        r = RIGS[code]
        self.code = code
        s = Vector(subject)
        cf = Vector(cam_from)
        fwd = (s - cf)
        fwd.z = 0
        if fwd.length < 1e-6:
            fwd = Vector((0, 1, 0))
        fwd.normalize()
        right = fwd.cross(Vector((0, 0, 1))).normalized()
        d = 2.6 * scale
        key_pos = s - fwd * d * 0.8 + right * d * 0.9 * key_side + Vector((0, 0, d * 0.75))
        fill_pos = s - fwd * d * 0.9 - right * d * 0.8 * key_side + Vector((0, 0, d * 0.25))
        rim_pos = s + fwd * d * 0.9 - right * d * 0.5 + Vector((0, 0, d * 0.7))
        p = scale * scale
        self.key = area(code + "_key", key_pos, s, r["key"], r["kp"] * p, size=1.6 * scale, soft=0.25, dist=dist)
        self.fill = area(code + "_fill", fill_pos, s, r["fill"], r["fp"] * p, size=2.2 * scale, shadow=False,
                         dist=dist)
        self.rim = area(code + "_rim", rim_pos, s + Vector((0, 0, 0.2 * scale)), rim or r["rim"], r["rp"] * p,
                        size=1.0 * scale, soft=0.15, dist=dist)
        self.base = {"key": self.key.data.energy, "fill": self.fill.data.energy, "rim": self.rim.data.energy}
        self.rim_col = tuple(self.rim.data.color)
        self.bg = None
        if world_on:
            self.bg = world(r["world"], r["ws"])
        # tiny catchlight helper near the lens
        self.catch = point(code + "_catch", tuple(cf + Vector((0.1, 0, 0.15))), "#FFFFFF", 0.4 * p, radius=0.02,
                           shadow=False, dist=4 * scale)

    def track(self, baker):
        for l in (self.key, self.fill, self.rim):
            baker.track(l.data, "energy", "color")
        if self.bg is not None:
            baker.track_input(self.bg.inputs[0])
            baker.track_input(self.bg.inputs[1])

    def pulse(self, f, events, base_mult=1.0):
        """events: list of (frame, kind) with kind 'red'|'gold'|'green'|'pink'. Sets rim colour/energy, key boost."""
        rim_c = Vector(self.rim_col)
        rim_e = self.base["rim"]
        key_e = self.base["key"] * base_mult
        for fr, kind in events:
            d = f - fr
            if 0 <= d < 16:
                k = math.sin(math.pi * min(1, d / 16)) if d > 0 else 0.3
                col = {"red": "#E23B3B", "gold": "#F7C948", "green": "#3DBE6B", "pink": "#E8436F",
                       "cyan": "#46C8E8"}[kind]
                c = Vector(hexc(col)[:3])
                rim_c = rim_c.lerp(c, min(1, k * 1.5))
                rim_e = rim_e * (1 + 1.6 * k)
                if kind in ("gold", "green") and d < 6:
                    key_e = key_e * 1.3
        self.rim.data.color = rim_c
        self.rim.data.energy = rim_e
        self.key.data.energy = key_e
