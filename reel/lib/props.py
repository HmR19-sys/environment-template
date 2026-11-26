"""Recurring props and devices: sugar cube, no-sign, calendar, journey bar, thermometer, battery,
arrows, sparkles, z letters, storm cloud, light rays, badges, ticks, trophy, etc."""

import math
import random

import bpy
import bmesh
from mathutils import Vector

from .core import (mat, emit_mat, glow_mat, glow_disc, fade_emit_mat, sphere, hemi, cyl, cone, box, torus, plane,
                   disc, empty, tube_path, text3d, latin_text3d, star_mesh, drop_mesh, add_outline, _mesh_obj,
                   hexc, link, clamp, mix, ease_out, ease_in_out, ease_out_back, bounce_out, prog, pop_in, noise1)

# ----------------------------------------------------------------------------- materials


def sugar_mat():
    name = "Sugar"
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = mat(name, "#FFFFFF", 0.5, coat=0.3, sss=0.15)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexVoronoi")
    nz.inputs["Scale"].default_value = 40.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.002
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def stripe_mat(name, c1, c2, scale=8.0, rough=0.4, axis="Z"):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = mat(name, c1, rough)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = scale
    fr = nt.nodes.new("ShaderNodeMath")
    fr.operation = "FRACT"
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.5
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = hexc(c1)
    mx.inputs[7].default_value = hexc(c2)
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs[{"X": 0, "Y": 1, "Z": 2}[axis]], mul.inputs[0])
    nt.links.new(mul.outputs[0], fr.inputs[0])
    nt.links.new(fr.outputs[0], gt.inputs[0])
    nt.links.new(gt.outputs[0], mx.inputs[0])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    return m


def ramp_mat(name, c1, c2, axis="X", lo=-1.0, hi=1.0, rough=0.3, emit=0.0, coat=0.5):
    """Colour gradient along an object axis (used for rail pink->cyan)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = mat(name, c1, rough, coat=coat)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs[1].default_value = lo
    mr.inputs[2].default_value = hi
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = hexc(c1)
    mx.inputs[7].default_value = hexc(c2)
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs[{"X": 0, "Y": 1, "Z": 2}[axis]], mr.inputs[0])
    nt.links.new(mr.outputs[0], mx.inputs[0])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    if emit:
        nt.links.new(mx.outputs[2], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    return m


def keyable_emit(name, color, strength=4.0, base="#222230", rough=0.4):
    """Principled material whose emission strength / colour can be keyed (returns mat, bsdf node)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexc(base)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Emission Color"].default_value = hexc(color)
    b.inputs["Emission Strength"].default_value = strength
    b.inputs["Coat Weight"].default_value = 0.5
    return m, b


# ----------------------------------------------------------------------------- simple props


def sugar_cube(name, s=0.1, sparkles=True, **kw):
    ob = box(name, (s, s, s), sugar_mat(), bevel=s * 0.14, seg=3, outline=max(0.002, s * 0.03), **kw)
    if sparkles:
        sm = emit_mat("Sparkle", "#FFFFFF", 12.0)
        for i, (x, y, z) in enumerate(((0.5, -0.5, 0.5), (-0.5, -0.5, 0.2), (0.3, -0.5, -0.4))):
            sphere(name + "_sp%d" % i, s * 0.025, sm, parent=ob, loc=(x * s * 0.86, y * s * 1.0, z * s * 0.86),
                   outline=0, seg=8, rings=4)
    return ob


def no_sign(name, r=0.25, **kw):
    red = mat("NoRed", "#E23B3B", 0.15, coat=1.0)
    root = empty(name, **kw)
    torus(name + "_ring", r, r * 0.13, red, parent=root, rot=(90, 0, 0), outline=0.006, mseg=16)
    box(name + "_bar", (r * 1.85, r * 0.2, r * 0.2), red, parent=root, rot=(0, -45, 0), bevel=r * 0.08,
        outline=0.006)
    return root


def arrow(name, color, length=0.4, r=0.04, glow=0.0, **kw):
    """3D arrow pointing +Z (pivot at the base)."""
    m = mat("Arrow_" + color, color, 0.2, coat=1.0, emit=color if glow else None, strength=glow)
    root = empty(name, **kw)
    cyl(name + "_shaft", r, length * 0.6, m, parent=root, loc=(0, 0, length * 0.3), outline=0.005)
    cone(name + "_head", r * 2.6, 0.0, length * 0.42, m, parent=root, loc=(0, 0, length * 0.6 + length * 0.2),
         outline=0.005)
    return root


def tick(name, color="#3DBE6B", s=0.2, **kw):
    """Green 3D check mark (in XZ plane, facing -Y)."""
    m = mat("Tick_" + color, color, 0.2, coat=1.0, emit=color, strength=0.4)
    root = empty(name, **kw)
    box(name + "_a", (s * 0.42, s * 0.16, s * 0.16), m, parent=root, loc=(-s * 0.2, 0, -s * 0.02), rot=(0, 45, 0),
        bevel=s * 0.05, outline=0.004)
    box(name + "_b", (s * 0.85, s * 0.16, s * 0.16), m, parent=root, loc=(s * 0.18, 0, s * 0.16), rot=(0, -50, 0),
        bevel=s * 0.05, outline=0.004)
    return root


def sparkle_star(name, s=0.05, color="#F7C948", strength=3.0, **kw):
    m = mat("StarSpark_" + color, color, 0.2, coat=1.0, emit=color, strength=strength)
    return star_mesh(name, s, s * 0.42, s * 0.35, 4, m, outline=0, **kw)


def gold_star(name, s=0.05, **kw):
    m = mat("GoldStar", "#F7C948", 0.2, metal=0.5, emit="#F7C948", strength=1.5, coat=1.0)
    return star_mesh(name, s, s * 0.45, s * 0.4, 5, m, outline=0.003, **kw)


def z_letter(name, s=0.08, **kw):
    m = mat("ZLetter", "#EEF2FF", 0.3, coat=0.5, emit="#C9D4FF", strength=0.6)
    return latin_text3d(name, "z", size=s, depth=s * 0.3, bevel=s * 0.03, material=m, outline=0.003, **kw)


def storm_cloud(name, s=0.25, color="#7D8597", **kw):
    m = mat("Cloud_" + color, color, 0.9)
    root = empty(name, **kw)
    for i, (x, z, r) in enumerate(((0, 0, 0.5), (-0.45, -0.12, 0.36), (0.45, -0.1, 0.38), (-0.2, 0.25, 0.32),
                                   (0.22, 0.22, 0.34))):
        sphere(name + "_p%d" % i, r * s, m, parent=root, loc=(x * s, 0, z * s), outline=0.005, seg=24, rings=12)
    box(name + "_base", (1.5 * s, 0.6 * s, 0.25 * s), m, parent=root, loc=(0, 0, -0.25 * s), bevel=0.12 * s,
        outline=0)
    return root


def light_rays(name, n=12, length=1.2, color="#FFE7A0", strength=2.0, **kw):
    m = fade_emit_mat("Rays_" + color, color, strength)
    root = empty(name, **kw)
    for i in range(n):
        a = 360.0 * i / n
        p = empty(name + "_rp%d" % i, parent=root, rot=(0, a, 0))
        cone(name + "_r%d" % i, 0.0, length * 0.09, length, m, seg=3, parent=p, loc=(0, 0.02, length / 2),
             outline=0, scale=(1, 0.05, 1))
    return root


def badge(name, text, color="#3DBE6B", r=0.25, icon="tick", **kw):
    """Thick coin with a white tick and an extruded word (the স্বাভাবিক stamp)."""
    root = empty(name, **kw)
    cm = mat("Badge_" + color, color, 0.2, coat=1.0)
    cyl(name + "_coin", r, r * 0.25, cm, parent=root, rot=(90, 0, 0), outline=0.007, bevel=r * 0.06, seg=48)
    torus(name + "_rim", r * 0.92, r * 0.035, mat("BadgeRim", "#FFFFFF", 0.3), parent=root, rot=(90, 0, 0),
          loc=(0, -r * 0.13, 0), outline=0)
    if icon == "tick":
        tick(name + "_tick", "#FFFFFF", r * 0.7, parent=root, loc=(0, -r * 0.14, r * 0.25))
    if text:
        text3d(name + "_txt", text, size=r * 0.36, depth=r * 0.08, bevel=r * 0.012,
               material=mat("BadgeTxt", "#FFFFFF", 0.3), parent=root, loc=(0, -r * 0.16, -r * 0.3), outline=0.003)
    return root


def trophy(name, s=0.3, **kw):
    g = mat("TrophyGold", "#F2C440", 0.18, metal=0.9, coat=0.5)
    root = empty(name, **kw)
    box(name + "_base", (s * 0.7, s * 0.5, s * 0.16), mat("TrophyBase", "#3A2A1E", 0.4), parent=root,
        loc=(0, 0, s * 0.08), bevel=s * 0.03, outline=0.005)
    cyl(name + "_stem", s * 0.07, s * 0.35, g, parent=root, loc=(0, 0, s * 0.33), outline=0.004)
    cyl(name + "_foot", s * 0.2, s * 0.06, g, parent=root, loc=(0, 0, s * 0.19), outline=0.004)
    cup = hemi(name + "_cup", s * 0.36, g, parent=root, keep="bottom", loc=(0, 0, s * 0.85), outline=0.005)
    cup.modifiers.new("sol", "SOLIDIFY").thickness = s * 0.03
    cup.modifiers.move(len(cup.modifiers) - 1, 0)
    for sx in (-1, 1):
        torus(name + "_h%d" % sx, s * 0.13, s * 0.025, g, parent=root, loc=(sx * s * 0.38, 0, s * 0.72),
              rot=(90, 0, 0), outline=0.004)
    gold_star(name + "_star", s * 0.12, parent=root, loc=(0, -s * 0.33, s * 0.62), rot=(90, 0, 0))
    return root


# ----------------------------------------------------------------------------- calendar (T2)


class Calendar:
    """Tear-off calendar: red binding with gold rings, page stack, a front page that tears off."""

    def __init__(self, name="cal", texts=("দিন ১",), loc=(0, 0, 0), w=1.0, h=1.1, gold=False):
        self.root = empty(name, loc)
        red = mat("CalRed" if not gold else "CalGold", "#C8283A" if not gold else "#E0B030", 0.3, coat=0.6,
                  metal=0.0 if not gold else 0.7)
        paper = mat("Paper", "#FBF8F0", 0.75)
        edge = mat("PaperEdge", "#E6E0D2", 0.8)
        self.w, self.h = w, h
        box(name + "_bind", (w * 1.04, 0.12, 0.16), red, parent=self.root, loc=(0, 0.0, h / 2 + 0.06),
            bevel=0.03, outline=0.008)
        ring = mat("CalRing", "#E8C25A", 0.2, metal=0.9)
        for i in range(6):
            x = -w * 0.4 + w * 0.8 * i / 5
            torus(name + "_ring%d" % i, 0.04, 0.009, ring, parent=self.root, loc=(x, -0.02, h / 2 + 0.03),
                  rot=(0, 90, 0), outline=0.003)
        box(name + "_stack", (w, 0.09, h), edge, parent=self.root, loc=(0, 0.05, 0), bevel=0.01, outline=0.008)
        self.pages = []
        txt_mat = mat("CalText", "#F7C948", 0.25, metal=0.4, coat=0.8, emit="#F7C948", strength=0.25)
        dark_txt = mat("CalTextRed", "#C8283A", 0.3, coat=0.6)
        for i, t in enumerate(texts):
            hinge = empty(name + "_hinge%d" % i, (0, -0.005 - 0.006 * (len(texts) - 1 - i) - 0.002, h / 2),
                          parent=self.root)
            pg = box(name + "_page%d" % i, (w * 0.98, 0.006, h * 0.97), paper, parent=hinge, loc=(0, 0, -h * 0.485),
                     outline=0.006)
            # subdivide for bend
            sub = pg.modifiers.new("sub", "SUBSURF")
            sub.levels = sub.render_levels = 0
            bend = pg.modifiers.new("Bend", "SIMPLE_DEFORM")
            bend.deform_method = "BEND"
            bend.deform_axis = "X"
            bend.angle = 0.0
            pg.modifiers.move(pg.modifiers.find("Bend"), 0)
            pg.modifiers.move(pg.modifiers.find("sub"), 0)
            if t:
                strip = box(name + "_strip%d" % i, (w * 0.98, 0.004, h * 0.16), dark_txt, parent=pg,
                            loc=(0, -0.004, h * 0.4), outline=0)
                txt = text3d(name + "_txt%d" % i, t, size=h * 0.27, depth=0.05, bevel=0.006, material=txt_mat,
                             parent=pg, loc=(0, -0.03, -h * 0.02), outline=0.006)
                # scale text to fit width
                tw = txt["text_width"]
                if tw > w * 0.86:
                    k = w * 0.86 / tw
                    txt.scale = (k, k, k)
            self.pages.append((hinge, pg))
        self._fixed = len(self.pages)

    def tear(self, f, idx, start, dur=14, cam=None):
        """Animate page idx tearing off at `start`: lifts from binding, curls and flies toward camera."""
        hinge, pg = self.pages[idx]
        t = (f - start) / dur
        bend = pg.modifiers["Bend"]
        if t <= 0:
            hinge.location.y = hinge.location.y
            hinge.rotation_euler = (0, 0, 0)
            bend.angle = 0
            pg.location = (0, 0, -self.h * 0.485)
            pg.scale = (1, 1, 1)
            return
        t = min(t, 1.6)
        e = ease_in_out(min(t, 1.0))
        hinge.rotation_euler = (math.radians(-150 * e), math.radians(25 * e * (1 if idx % 2 else -1)),
                                math.radians(40 * e))
        bend.angle = math.radians(-70 * math.sin(math.pi * min(t, 1.0)))
        pg.location = (0.0, -1.6 * t * t, -self.h * 0.485 + 0.9 * t * t)
        s = 0.0 if t >= 1.5 else 1.0
        pg.scale = (s, s, s)

    def track(self, baker):
        for hinge, pg in self.pages:
            baker.track_obj(hinge, scale=False)
            baker.track_obj(pg)
            baker.track(pg, 'modifiers["Bend"].angle')


# ----------------------------------------------------------------------------- journey bar

STAGES = ["দিন ১", "দিন ৩", "সপ্তাহ ১", "সপ্তাহ ৪", "মাস ৩"]
STAGE_COLORS = ["#E23B3B", "#B02030", "#F28C28", "#3DBE6B", "#F7C948"]


class JourneyBar:
    """Glass-and-gold toy rail with 5 token nodes; coloured liquid fills from the left."""

    def __init__(self, name="jb", loc=(0, 0, 0), length=1.6, labels=True):
        self.root = empty(name, loc)
        L = self.L = length
        glass = mat("JBGlass", "#DDEBFF", 0.05, alpha=0.25, coat=1.0)
        gold = mat("JBGold", "#E0B030", 0.25, metal=0.85)
        cyl(name + "_tube", 0.045, L, glass, parent=self.root, rot=(0, 90, 0), outline=0.004)
        for s in (-1, 1):
            sphere(name + "_cap%d" % s, 0.05, gold, parent=self.root, loc=(s * L / 2, 0, 0), outline=0.004)
            box(name + "_rail%d" % s, (L, 0.012, 0.012), gold, parent=self.root, loc=(0, s * 0.055, -0.04),
                outline=0)
        self.fill_p = empty(name + "_fillp", (-L / 2, 0, 0), parent=self.root)
        self.fill_m, self.fill_b = keyable_emit(name + "_liq", "#E23B3B", 1.2, base="#E23B3B", rough=0.1)
        cyl(name + "_fill", 0.034, 1.0, self.fill_m, parent=self.fill_p, rot=(0, 90, 0), loc=(0.5, 0, 0),
            outline=0)
        self.fill_p.scale = (0.001, 1, 1)
        self.nodes = []
        for i in range(5):
            x = -L / 2 + L * (0.1 + 0.8 * i / 4)
            p = empty(name + "_node%d" % i, (x, -0.0, 0.0), parent=self.root)
            m, b = keyable_emit(name + "_tok%d" % i, STAGE_COLORS[i], 0.0, base="#5A5A70", rough=0.25)
            cyl(name + "_tokb%d" % i, 0.07, 0.05, gold, parent=p, rot=(90, 0, 0), loc=(0, -0.01, 0), outline=0.005,
                bevel=0.01)
            cyl(name + "_tokf%d" % i, 0.054, 0.03, m, parent=p, rot=(90, 0, 0), loc=(0, -0.03, 0), outline=0,
                bevel=0.008)
            if labels:
                text3d(name + "_lab%d" % i, STAGES[i], size=0.05, depth=0.012, bevel=0.002,
                       material=mat("JBLabel", "#FFFFFF", 0.4), parent=p, loc=(0, -0.02, -0.13), outline=0.002)
            self.nodes.append((p, b))
        self.trophy = trophy(name + "_trophy", 0.22, parent=self.root, loc=(L / 2 + 0.2, 0, -0.05))
        self.trophy.scale = (0, 0, 0)

    def set(self, f, fill, color, lit, bounce_at=None, trophy=0.0):
        """fill 0..1 of length; color hex; lit = number of nodes lit; bounce_at = (node, frame)."""
        self.fill_p.scale = (max(0.001, fill), 1, 1)
        c = hexc(color)
        self.fill_b.inputs["Base Color"].default_value = c
        self.fill_b.inputs["Emission Color"].default_value = c
        for i, (p, b) in enumerate(self.nodes):
            on = 1.0 if i < lit else 0.0
            b.inputs["Emission Strength"].default_value = 3.5 * on
            s = 1.0
            if bounce_at and bounce_at[0] == i:
                d = f - bounce_at[1]
                if 0 <= d < 12:
                    s = 1 + 0.35 * math.sin(math.pi * d / 12)
                    p.location.z = 0.08 * math.sin(math.pi * d / 12)
                else:
                    p.location.z = 0.0
            p.scale = (s, s, s)
        self.trophy.scale = (trophy, trophy, trophy)

    def track(self, baker):
        baker.track_obj(self.fill_p, loc=False, rot=False)
        baker.track_input(self.fill_b.inputs["Base Color"])
        baker.track_input(self.fill_b.inputs["Emission Color"])
        for p, b in self.nodes:
            baker.track_obj(p, rot=False)
            baker.track_input(b.inputs["Emission Strength"])
        baker.track_obj(self.trophy)


# ----------------------------------------------------------------------------- thermometer & battery


class Thermometer:
    def __init__(self, name="thermo", loc=(0, 0, 0), h=0.6, scale=1.0, level=0.6):
        self.root = empty(name, loc)
        self.root.scale = (scale, scale, scale)
        glass = mat("ThGlass", "#E6F0FF", 0.05, alpha=0.3, coat=1.0)
        pink = mat("ThPink", "#E8436F", 0.15, emit="#E8436F", strength=1.6, coat=0.5)
        self.h = h
        cyl(name + "_tube", 0.06, h, glass, parent=self.root, loc=(0, 0, h / 2 + 0.08), outline=0.005)
        sphere(name + "_tcap", 0.06, glass, parent=self.root, loc=(0, 0, h + 0.08), outline=0.005)
        sphere(name + "_bulbg", 0.11, glass, parent=self.root, loc=(0, 0, 0), outline=0.006)
        self.bulb_m, self.bulb_b = keyable_emit(name + "_bulbm", "#E8436F", 2.0, base="#E8436F", rough=0.15)
        sphere(name + "_bulb", 0.09, self.bulb_m, parent=self.root, outline=0)
        self.liq = empty(name + "_liqp", (0, 0, 0.05), parent=self.root)
        cyl(name + "_liq", 0.038, 1.0, pink, parent=self.liq, loc=(0, 0, 0.5), outline=0)
        tm = mat("ThTick", "#FFFFFF", 0.4)
        for i in range(6):
            box(name + "_tk%d" % i, (0.05, 0.01, 0.008), tm, parent=self.root,
                loc=(0.085, -0.02, 0.15 + (h - 0.12) * i / 5), outline=0)
        box(name + "_back", (0.2, 0.03, h + 0.12), mat("ThBack", "#F4F4F8", 0.4), parent=self.root,
            loc=(0, 0.08, h / 2 + 0.05), bevel=0.03, outline=0.006)
        self.level = level

    def set(self, f, level, flash=0.0):
        slosh = 0.0
        self.liq.scale = (1, 1, max(0.01, (self.h - 0.05) * clamp(level) + slosh))
        self.bulb_b.inputs["Emission Strength"].default_value = 2.0 + 10.0 * flash

    def track(self, baker):
        baker.track_obj(self.liq, loc=False, rot=False)
        baker.track_obj(self.root)
        baker.track_input(self.bulb_b.inputs["Emission Strength"])


class Battery:
    def __init__(self, name="batt", loc=(0, 0, 0), scale=1.0, rot=(0, 0, 0), color="#FFD23F"):
        self.root = empty(name, loc, rot=rot)
        self.root.scale = (scale, scale, scale)
        body = mat("BattBody", "#2A2E3A", 0.35, coat=0.5)
        box(name + "_body", (0.62, 0.2, 0.3), body, parent=self.root, bevel=0.05, outline=0.006)
        box(name + "_nub", (0.05, 0.1, 0.12), mat("BattNub", "#C9A24A", 0.3, metal=0.8), parent=self.root,
            loc=(0.335, 0, 0), bevel=0.015, outline=0.004)
        self.cells = []
        for i in range(5):
            m, b = keyable_emit(name + "_cell%d" % i, color, 3.0, base="#3A3F4E", rough=0.3)
            box(name + "_c%d" % i, (0.092, 0.04, 0.22), m, parent=self.root, loc=(-0.24 + i * 0.12, -0.09, 0),
                bevel=0.012, outline=0)
            self.cells.append(b)
        self.color = color

    def set(self, f, level, color=None, blink=False):
        """level: number of lit cells (float, fractional cell fades)."""
        col = color or self.color
        for i, b in enumerate(self.cells):
            on = clamp(level - i)
            c = col
            if level <= 1.01 and i == 0:
                c = "#E23B3B"
                if blink:
                    on = on * (0.5 + 0.5 * math.sin(f * 0.5))
            b.inputs["Emission Color"].default_value = hexc(c)
            b.inputs["Base Color"].default_value = hexc(c) if on > 0.05 else hexc("#3A3F4E")
            b.inputs["Emission Strength"].default_value = 3.0 * on

    def track(self, baker):
        baker.track_obj(self.root)
        for b in self.cells:
            baker.track_input(b.inputs["Emission Color"])
            baker.track_input(b.inputs["Base Color"])
            baker.track_input(b.inputs["Emission Strength"])


# ----------------------------------------------------------------------------- particles


class Burst:
    """Sparkle / confetti / dust burst of small objects flying out from a point (procedural)."""

    def __init__(self, name, n=16, kind="star", color="#F7C948", size=0.03, center=(0, 0, 0), speed=0.06,
                 gravity=0.0015, life=24, seed=1, spread=(1, 1, 1), parent=None):
        self.items = []
        rnd = random.Random(seed)
        self.center = Vector(center)
        self.life = life
        self.g = gravity
        cols = color if isinstance(color, (list, tuple)) else [color]
        for i in range(n):
            c = cols[i % len(cols)]
            if kind == "star":
                ob = sparkle_star(name + "_%d" % i, size * rnd.uniform(0.6, 1.2), c, 4.0)
            elif kind == "gstar":
                ob = gold_star(name + "_%d" % i, size * rnd.uniform(0.6, 1.2))
            elif kind == "confetti":
                ob = box(name + "_%d" % i, (size, size * 0.6, size * 0.08),
                         mat("Conf_" + c, c, 0.4, emit=c, strength=0.3), outline=0)
            elif kind == "cube":
                ob = sugar_cube(name + "_%d" % i, size, sparkles=False)
            elif kind == "dust":
                ob = sphere(name + "_%d" % i, size * rnd.uniform(0.4, 1.0), emit_mat("Dust_" + c, c, 2.0),
                            outline=0, seg=8, rings=4)
            elif kind == "heart":
                ob = heart_mesh(name + "_%d" % i, size, c)
            else:
                ob = sphere(name + "_%d" % i, size, mat("Ball_" + c, c, 0.2, emit=c, strength=2), outline=0,
                            seg=10, rings=6)
            if parent:
                ob.parent = parent
            d = Vector((rnd.uniform(-1, 1) * spread[0], rnd.uniform(-1, 1) * spread[1],
                        rnd.uniform(-0.2, 1) * spread[2]))
            if d.length < 1e-3:
                d = Vector((0, 0, 1))
            d.normalize()
            v = d * speed * rnd.uniform(0.5, 1.2)
            spin = Vector((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4)))
            self.items.append((ob, v, spin))
            ob.scale = (0, 0, 0)

    def set(self, f, start):
        for ob, v, spin in self.items:
            t = f - start
            if t < 0 or t > self.life:
                ob.scale = (0, 0, 0)
                ob.location = self.center
                continue
            drag = 1 - math.exp(-t * 0.12)
            p = self.center + v * (drag / 0.12) - Vector((0, 0, self.g * t * t))
            ob.location = p
            ob.rotation_euler = (spin.x * t, spin.y * t, spin.z * t)
            k = 1.0 if t < self.life * 0.6 else (1 - (t - self.life * 0.6) / (self.life * 0.4))
            k = min(k, t / 3.0)
            ob.scale = (k, k, k)

    def track(self, baker):
        for ob, v, s in self.items:
            baker.track_obj(ob)


class Drift:
    """Ambient floating particles (dust motes, gold sparkles) drifting inside a box volume."""

    def __init__(self, name, n=30, box_min=(-1, -1, 0), box_max=(1, 1, 2), color="#FFFFFF", size=0.008, kind="dust",
                 seed=3, strength=3.0):
        rnd = random.Random(seed)
        self.items = []
        lo, hi = Vector(box_min), Vector(box_max)
        for i in range(n):
            if kind == "star":
                ob = sparkle_star(name + "_%d" % i, size * rnd.uniform(0.6, 1.3), color, strength)
            else:
                ob = sphere(name + "_%d" % i, size * rnd.uniform(0.5, 1.2), emit_mat("Mote_%s_%.1f" % (color, strength),
                                                                                    color, strength),
                            outline=0, seg=6, rings=4)
            base = Vector((rnd.uniform(lo.x, hi.x), rnd.uniform(lo.y, hi.y), rnd.uniform(lo.z, hi.z)))
            self.items.append((ob, base, rnd.uniform(0, 100), rnd.uniform(0.5, 1.5)))
        self.lo, self.hi = lo, hi

    def set(self, f, fall=0.0, vis=1.0):
        for ob, base, ph, sp in self.items:
            p = base + Vector((0.05 * noise1(f / 40 * sp + ph, 1), 0.05 * noise1(f / 45 * sp + ph, 2),
                               0.05 * noise1(f / 50 * sp + ph, 3) - fall * f * sp))
            span = self.hi.z - self.lo.z
            if span > 0:
                p.z = self.lo.z + ((p.z - self.lo.z) % span)
            ob.location = p
            tw = 0.6 + 0.4 * math.sin(f * 0.2 * sp + ph)
            s = vis * tw
            ob.scale = (s, s, s)
            ob.rotation_euler.z = f * 0.05 * sp

    def track(self, baker):
        for ob, *_ in self.items:
            baker.track_obj(ob)


def heart_mesh(name, s=0.1, color="#E8436F", face=False, **kw):
    m = mat("Heart_" + color, color, 0.15, coat=1.0, emit=color, strength=0.3)
    root = empty(name, **kw)
    for sx in (-1, 1):
        sphere(name + "_l%d" % sx, s * 0.5, m, parent=root, loc=(sx * s * 0.32, 0, s * 0.18), outline=0.004)
    cone(name + "_tip", s * 0.62, 0.0, s * 0.85, m, parent=root, loc=(0, 0, -s * 0.3), rot=(180, 0, 0), outline=0.004,
         scale=(1, 0.75, 1))
    if face:
        dark = mat("FaceDark", "#2A1418", 0.5)
        for sx in (-1, 1):
            sphere(name + "_e%d" % sx, s * 0.07, dark, parent=root, loc=(sx * s * 0.2, -s * 0.42, s * 0.15),
                   outline=0)
        torus(name + "_sm", s * 0.13, s * 0.025, dark, parent=root, arc=(200, 340), rot=(90, 0, 0),
              loc=(0, -s * 0.42, 0.02 * s), outline=0)
    return root


def face(name, parent, s=0.1, y=-0.1, z=0.0, smile=True, eye_gap=0.3, cheeks=None):
    """Dot eyes + small smile for food/organ characters (facing -Y)."""
    dark = mat("FaceDark", "#2A1418", 0.5)
    eyes = []
    for sx in (-1, 1):
        e = sphere(name + "_eye%d" % sx, s * 0.09, dark, parent=parent, loc=(sx * s * eye_gap, y, z + s * 0.12),
                   outline=0, seg=12, rings=8)
        sphere(name + "_eyec%d" % sx, s * 0.03, emit_mat("Catchlight", "#FFFFFF", 6), parent=e,
               loc=(s * 0.03, -s * 0.06, s * 0.03), outline=0, seg=8, rings=4)
        eyes.append(e)
    m = None
    if smile:
        m = torus(name + "_smile", s * 0.16, s * 0.03, dark, parent=parent, arc=(200, 340), rot=(90, 0, 0),
                  loc=(0, y, z - s * 0.02), outline=0)
    if cheeks:
        for sx in (-1, 1):
            sphere(name + "_ck%d" % sx, s * 0.07, mat("Cheek_" + cheeks, cheeks, 0.6, emit=cheeks, strength=0.3),
                   parent=parent, loc=(sx * s * 0.45, y + s * 0.02, z - s * 0.05), outline=0, scale=(1, 0.3, 0.7))
    return eyes, m
