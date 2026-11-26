"""Main character: soft vinyl-toy young man with freckles, top bun, slate top, mitten hands.

Built from primitives on a hierarchy of pivot empties so every joint and every
facial feature can be keyed per frame. Height 1.0 m, faces -Y.
"""

import math
import random

import bpy
from mathutils import Vector

from .core import (mat, emit_mat, sphere, hemi, cyl, torus, empty, tube_path, drop_mesh, add_outline,
                   mix, clamp, ease_in_out, ease_out, squash_pop, noise1, lerp_any, hexc, Keys, latin_text3d,
                   star_mesh)

OL = 0.0055  # outline thickness for the character

# ----------------------------------------------------------------------------- expressions
# lid: upper-lid coverage 0 open .. 1 closed; brow_r raise (m); brow_a inner-end angle (+ = inner up)
EXPR = {
    "E1": dict(brow_r=0.0, brow_a=0.0, brow_rl=0.0, pupil=1.0, lid=0.06, low=0.0, mouth="line", look=(0, 0)),
    "E2": dict(brow_r=0.004, brow_a=0.0, brow_rl=0.018, pupil=1.0, lid=0.04, low=0.0, mouth="o", look=(10, 12)),
    "E3": dict(brow_r=0.022, brow_a=0.0, brow_rl=0.0, pupil=0.62, lid=0.0, low=0.0, mouth="oval", look=(0, 0)),
    "E4": dict(brow_r=0.008, brow_a=22.0, brow_rl=0.0, pupil=1.33, lid=0.02, low=0.0, mouth="wavy", look=(0, 0)),
    "E5": dict(brow_r=-0.006, brow_a=14.0, brow_rl=0.0, pupil=0.95, lid=0.5, low=0.0, mouth="frown", look=(0, -6)),
    "E6": dict(brow_r=-0.008, brow_a=-24.0, brow_rl=0.0, pupil=0.8, lid=0.28, low=0.12, mouth="zigzag", look=(0, 0)),
    "E7": dict(brow_r=0.002, brow_a=4.0, brow_rl=0.0, pupil=1.0, lid=0.15, low=0.0, mouth="smile", look=(0, 0)),
    "E8": dict(brow_r=0.016, brow_a=0.0, brow_rl=0.0, pupil=1.12, lid=0.0, low=0.0, mouth="grin", look=(0, 0)),
    "E9": dict(brow_r=0.014, brow_a=0.0, brow_rl=0.0, pupil=1.0, lid=1.0, low=0.0, mouth="wide", look=(0, 0),
               happy=1.0),
}
MOUTHS = ["line", "o", "oval", "wavy", "frown", "zigzag", "smile", "grin", "wide"]

# ----------------------------------------------------------------------------- poses
# joint rotations in degrees for the character's LEFT side (+X); right side mirrored (y,z negated)
Z = (0, 0, 0)
POSES = {
    "idle": dict(hips=Z, chest=Z, neck=Z, sh=(0, -8, 0), el=(-8, 0, 0), hip=Z, knee=Z),
    "P1": dict(hips=(-4, 0, 0), chest=Z, neck=Z, sh=(-30, -12, -6), el=(-40, 0, 0), hip=(-90, 0, 0), knee=(0, 0, 0)),
    "P2": dict(hips=(-6, 0, 0), chest=(-8, 0, 0), neck=(-14, 0, 0), sh=(0, -158, 0), el=(0, 18, 0), hip=(-90, 0, 0),
               knee=Z),
    "P3": dict(hips=(-4, 0, 0), chest=(-4, 0, 0), neck=(-4, 0, 0), sh=(0, -42, 6), el=(0, 96, 0), hip=(0, -3, 0),
               knee=Z),
    "P4": dict(hips=(18, 0, 0), chest=(10, 0, 0), neck=(16, 0, 0), sh=(-16, -4, 0), el=(-6, 0, 0), hip=Z, knee=Z),
    "P5": dict(hips=Z, chest=Z, neck=(6, 0, 0), sh=(-50, 0, -24), el=(-62, 0, 0), hip=Z, knee=Z),
    "P7": dict(hips=(-3, 0, 0), chest=(-3, 0, 0), neck=Z, sh=(0, -8, 0), el=(-8, 0, 0), hip=Z, knee=Z,
               shR=(-88, 0, 6), elR=(0, 0, 0)),
    "P8": dict(hips=(-5, 0, 0), chest=(-5, 0, 0), neck=(-8, 0, 0), sh=(0, -40, 10), el=(0, 100, 0), hip=Z, knee=Z,
               shR=(0, 150, 0), elR=(0, -40, 0)),
    "sit": dict(hips=Z, chest=Z, neck=Z, sh=(-36, -6, -10), el=(-50, 0, 0), hip=(-90, -6, 0), knee=(90, 0, 0)),
    "type": dict(hips=(6, 0, 0), chest=Z, neck=(4, 0, 0), sh=(-55, 0, -14), el=(-40, 0, 0), hip=(-90, -6, 0),
                 knee=(90, 0, 0)),
    "slump_sit": dict(hips=(28, 0, 0), chest=(12, 0, 0), neck=(22, 0, 0), sh=(-40, 0, -8), el=(-20, 0, 0),
                      hip=(-90, -6, 0), knee=(90, 0, 0)),
    "head_clutch": dict(hips=(6, 0, 0), chest=Z, neck=(8, 0, 0), sh=(-20, -60, 30), el=(0, 110, 30), hip=Z, knee=Z),
    "grip": dict(hips=(-10, 0, 0), chest=Z, neck=Z, sh=(0, -80, 0), el=(0, 0, 0), hip=Z, knee=Z),
    "arms_out": dict(hips=Z, chest=Z, neck=(-6, 0, 0), sh=(0, -80, 0), el=(0, 8, 0), hip=(-6, -6, 0), knee=(10, 0, 0)),
    "push": dict(hips=(6, 0, 0), chest=Z, neck=Z, sh=(0, -8, 0), el=(-8, 0, 0), hip=Z, knee=Z,
                 shR=(-80, 0, -4), elR=(-10, 0, 0)),
    "shield": dict(hips=(-3, 0, 0), chest=Z, neck=Z, sh=(-70, 0, -30), el=(-30, 0, 0), hip=(0, -4, 0), knee=Z),
    "hold_up": dict(hips=Z, chest=Z, neck=(-6, 0, 0), sh=(-100, 0, -18), el=(-30, 0, 0), hip=Z, knee=Z),
    "drink": dict(hips=(-6, 0, 0), chest=Z, neck=(-24, 0, 0), sh=(0, -8, 0), el=(-8, 0, 0), hip=Z, knee=Z,
                  shR=(-70, 0, 30), elR=(-100, 0, 0)),
    "yawn": dict(hips=(-6, 0, 0), chest=(-6, 0, 0), neck=(-16, 0, 0), sh=(0, -150, 0), el=(0, 40, 0), hip=Z, knee=Z),
    "fist": dict(hips=Z, chest=Z, neck=Z, sh=(0, -8, 0), el=(-8, 0, 0), hip=Z, knee=Z, shR=(-60, 0, 10),
                 elR=(-80, 0, 0)),
    "eat": dict(hips=Z, chest=Z, neck=(-4, 0, 0), sh=(0, -8, 0), el=(-8, 0, 0), hip=Z, knee=Z,
                shR=(-60, 0, 32), elR=(-105, 0, 0)),
    "wave": dict(hips=Z, chest=Z, neck=Z, sh=(0, -8, 0), el=(-8, 0, 0), hip=Z, knee=Z, shR=(0, 120, 0),
                 elR=(0, -30, 0)),
    "press": dict(hips=(10, 0, 0), chest=Z, neck=Z, sh=(0, -8, 0), el=(-8, 0, 0), hip=Z, knee=Z,
                  shR=(-80, 0, 10), elR=(0, 0, 0)),
    "surf": dict(hips=(8, 0, 0), chest=Z, neck=(-6, 0, 0), sh=(0, -85, 0), el=(0, 10, 0), hip=(-20, -10, 0),
                 knee=(34, 0, 0)),
    "cart": dict(hips=(-6, 0, 0), chest=Z, neck=Z, sh=(-70, 0, -8), el=(-20, 0, 0), hip=(-90, -6, 0),
                 knee=(80, 0, 0)),
    "rub": dict(hips=(4, 0, 0), chest=Z, neck=Z, sh=(-45, 0, -26), el=(-60, 0, 0), hip=Z, knee=Z),
}

JOINTS = ["hips", "chest", "neck", "shL", "shR", "elL", "elR", "hipL", "hipR", "kneeL", "kneeR"]


def expand_pose(p):
    """Expand a pose dict (left-side + optional explicit right) into all joints."""
    out = {}
    for j in ("hips", "chest", "neck"):
        out[j] = tuple(p.get(j, Z))
    for base in ("sh", "el", "hip", "knee"):
        L = tuple(p.get(base + "L", p.get(base, Z)))
        if base + "R" in p:
            R = tuple(p[base + "R"])
        else:
            R = (L[0], -L[1], -L[2])
        nm = {"sh": "sh", "el": "el", "hip": "hip", "knee": "knee"}[base]
        out[nm + "L"] = L
        out[nm + "R"] = R
    return out


def pose(name, **override):
    p = expand_pose(POSES[name])
    p.update(override)
    return p


def blend_pose(a, b, t):
    return {k: tuple(x + (y - x) * t for x, y in zip(a[k], b[k])) for k in a}


def walk_pose(phase, amp=1.0, jog=False):
    """phase in cycles (0..1 repeats). Returns pose dict + vertical bob."""
    s = math.sin(2 * math.pi * phase)
    c = math.cos(2 * math.pi * phase)
    th = (34 if jog else 26) * amp
    arm = (36 if jog else 24) * amp
    p = expand_pose(POSES["idle"])
    p["hipL"] = (-th * s, 0, 0)
    p["hipR"] = (th * s, 0, 0)
    p["kneeL"] = ((50 if jog else 30) * amp * max(0, -c) + 6, 0, 0)
    p["kneeR"] = ((50 if jog else 30) * amp * max(0, c) + 6, 0, 0)
    p["shL"] = (arm * s, -8, 0)
    p["shR"] = (-arm * s, 8, 0)
    el = -70 if jog else -14
    p["elL"] = (el, 0, 0)
    p["elR"] = (el, 0, 0)
    p["hips"] = ((10 if jog else 4) * amp, 0, 4 * s * amp)
    p["chest"] = (0, 0, -6 * s * amp)
    bob = (0.035 if jog else 0.018) * amp * abs(math.sin(2 * math.pi * phase))
    return p, bob


# ----------------------------------------------------------------------------- materials


def mc_mats():
    return dict(
        skin=mat("Skin", "#C88B5A", 0.55, sss=0.08),
        freckle=mat("Freckle", "#8A5634", 0.7),
        hair=mat("Hair", "#1A1A22", 0.35, coat=0.3),
        shirt=mat("Shirt", "#4B5268", 0.8, sheen=0.2),
        collar=mat("Collar", "#3E4459", 0.8, sheen=0.2),
        pants=mat("Pants", "#3A3F52", 0.75),
        shoe=mat("Shoe", "#1A1A24", 0.4),
        eye=mat("EyeWhite", "#FFFFFF", 0.15, coat=0.5),
        pupil=mat("Pupil", "#0E0E14", 0.2, coat=0.6),
        catch=emit_mat("Catchlight", "#FFFFFF", 6.0),
        mouth=mat("MouthIn", "#7A2030", 0.5),
        dark=mat("FaceDark", "#2A1418", 0.5),
        tongue=mat("Tongue", "#E06A6A", 0.35, coat=0.4),
        teeth=mat("Teeth", "#FFFFFF", 0.3),
        drop=mat("Drop", "#BFE6FF", 0.05, coat=1.0, alpha=0.85),
        band=mat("BunBand", "#2C2C38", 0.5),
        cuff=mat("Cuff", "#424860", 0.8),
    )


def _surf(r, x, z, scale_x=1.05):
    """Point on the (x-stretched) head sphere front surface with given x,z offset."""
    xx = x / scale_x
    y = -math.sqrt(max(r * r - xx * xx - z * z, 0.0))
    return Vector((x, y, z))


class MC:
    def __init__(self, name="MC", seed=1):
        self.name = name
        self.rng = random.Random(seed)
        M = self.M = mc_mats()
        n = name
        self.root = empty(n + "_root")
        self.squash = empty(n + "_squash", parent=self.root)  # squash & stretch at feet
        self.hips = empty(n + "_hips", (0, 0, 0.30), parent=self.squash)
        self.torso_s = empty(n + "_torsoS", (0, 0, 0), parent=self.hips)  # puff/breath scaling
        sphere(n + "_torso", 1.0, M["shirt"], parent=self.torso_s, loc=(0, 0, 0.165), scale=(0.152, 0.118, 0.19),
               outline=OL / 0.15)
        torus(n + "_waist", 0.118, 0.018, M["pants"], parent=self.hips, loc=(0, 0, 0.035), scale=(1.18, 0.92, 1),
              outline=0)
        self.chest = empty(n + "_chest", (0, 0, 0.29), parent=self.hips)
        torus(n + "_collar", 0.062, 0.017, M["collar"], parent=self.chest, loc=(0, 0.004, 0.045),
              scale=(1.15, 0.95, 1), outline=OL)
        self.neck = empty(n + "_neck", (0, 0, 0.045), parent=self.chest)
        self.head_s = empty(n + "_headS", (0, 0, 0), parent=self.neck)
        self._build_head()
        self.arms = {}
        for side, sx in (("L", 1), ("R", -1)):
            sh = empty(n + "_sh" + side, (0.135 * sx, 0.0, 0.0), parent=self.chest)
            sphere(n + "_shball" + side, 0.04, M["shirt"], parent=sh, outline=OL)
            cyl(n + "_uarm" + side, 0.036, 0.15, M["shirt"], parent=sh, loc=(0, 0, -0.075), seg=20, outline=OL)
            el = empty(n + "_el" + side, (0, 0, -0.15), parent=sh)
            sphere(n + "_elball" + side, 0.036, M["shirt"], parent=el, seg=20, rings=10, outline=OL)
            cyl(n + "_farm" + side, 0.034, 0.13, M["shirt"], parent=el, loc=(0, 0, -0.065), seg=20, outline=OL)
            torus(n + "_cuff" + side, 0.034, 0.008, M["cuff"], parent=el, loc=(0, 0, -0.128), outline=0)
            hand = empty(n + "_hand" + side, (0, 0, -0.17), parent=el)
            mit = sphere(n + "_mitten" + side, 0.047, M["skin"], parent=hand, outline=OL)
            self.arms[side] = dict(sh=sh, el=el, hand=hand, mit=mit)
        self.legs = {}
        for side, sx in (("L", 1), ("R", -1)):
            hp = empty(n + "_hip" + side, (0.066 * sx, 0, 0.03), parent=self.hips)
            sphere(n + "_hipball" + side, 0.047, M["pants"], parent=hp, seg=20, rings=10, outline=OL)
            cyl(n + "_thigh" + side, 0.046, 0.13, M["pants"], parent=hp, loc=(0, 0, -0.065), seg=20, outline=OL)
            kn = empty(n + "_knee" + side, (0, 0, -0.13), parent=hp)
            sphere(n + "_kneeball" + side, 0.045, M["pants"], parent=kn, seg=20, rings=10, outline=OL)
            cyl(n + "_shin" + side, 0.044, 0.12, M["pants"], parent=kn, loc=(0, 0, -0.06), seg=20, outline=OL)
            ft = empty(n + "_foot" + side, (0, 0, -0.13), parent=kn)
            sphere(n + "_shoe" + side, 1.0, M["shoe"], parent=ft, loc=(0, -0.022, -0.012),
                   scale=(0.052, 0.078, 0.036), outline=OL / 0.05)
            self.legs[side] = dict(hip=hp, knee=kn, foot=ft)
        # state
        self.bun_v = Vector((0, 0, 0))
        self.bun_x = Vector((0, 0, 0))
        self.prev_head = None
        self.prev_vel = Vector((0, 0, 0))
        self.blinks = []
        t = self.rng.uniform(10, 50)
        while t < 6000:
            self.blinks.append(t)
            t += self.rng.uniform(75, 120)
        self.props = {}
        self._build_fx()

    # ------------------------------------------------------------------ head
    def _build_head(self):
        M, n = self.M, self.name
        R = 0.17
        self.head_c = empty(n + "_headC", (0, 0, 0.165), parent=self.head_s)
        hc = self.head_c
        self.head = sphere(n + "_head", R, M["skin"], parent=hc, scale=(1.05, 1.0, 1.0), seg=48, rings=24,
                           outline=OL / 1.0)
        # ears
        for sx in (1, -1):
            sphere(n + "_ear%d" % sx, 1.0, M["skin"], parent=hc, loc=(0.176 * sx, 0.01, -0.012),
                   scale=(0.02, 0.032, 0.04), outline=OL / 0.03)
        # nose
        sphere(n + "_nose", 0.014, M["skin"], parent=hc, loc=tuple(_surf(R - 0.006, 0, -0.035)), outline=0)
        # hair cap: sphere slightly bigger than head, keep verts above hairline
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=R + 0.009)
        kill = []
        for v in bm.verts:
            phi = math.atan2(v.co.x, -v.co.y)
            a = abs(phi) / math.pi
            thr = 0.112 - 0.22 * (a ** 1.3)
            if v.co.z < thr:
                kill.append(v)
        bmesh.ops.delete(bm, geom=kill, context="VERTS")
        ret = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
        vs = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMVert)]
        for v in vs:
            v.co *= (R - 0.004) / (R + 0.009)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        from .core import _mesh_obj
        self.hair = _mesh_obj(n + "_hair", bm, M["hair"], parent=hc, scale=(1.05, 1.0, 1.0), outline=OL)
        # groove lines on the hair (subtle, slightly lighter)
        groove = mat("HairGroove", "#2B2B36", 0.4)
        for i, ang in enumerate((-50, -18, 18, 50)):
            pts = []
            for k in range(9):
                el = math.radians(40 + 45 * k / 8)
                az = math.radians(ang) * (1 - 0.3 * k / 8)
                rr = R + 0.0095
                pts.append((rr * 1.05 * math.cos(el) * math.sin(az), -rr * math.cos(el) * math.cos(az),
                            rr * math.sin(el)))
            g = tube_path(n + "_groove%d" % i, pts, r=0.0016, material=groove, outline=0)
            g.parent = hc
        # bun with tie band on spring pivot
        self.bun_p = empty(n + "_bunP", (0, 0.05, 0.15), parent=hc)
        sphere(n + "_bun", 0.064, M["hair"], parent=self.bun_p, loc=(0, 0.012, 0.075), outline=OL)
        torus(n + "_band", 0.04, 0.009, M["band"], parent=self.bun_p, loc=(0, 0.008, 0.022), rot=(-12, 0, 0),
              outline=0)
        # eyes
        self.eyes = {}
        for side, sx in (("L", 1), ("R", -1)):
            ec = empty(n + "_eyeC" + side, (0.05 * sx, -0.131, 0.008), parent=hc)
            sphere(n + "_eye" + side, 0.048, M["eye"], parent=ec, seg=32, rings=16, outline=OL * 0.8)
            look = empty(n + "_look" + side, parent=ec)
            pup_s = empty(n + "_pupS" + side, (0, -0.0475, 0), parent=look)
            sphere(n + "_pupil" + side, 1.0, M["pupil"], parent=pup_s, scale=(0.0215, 0.004, 0.0225), outline=0)
            sphere(n + "_catch" + side, 0.0045, M["catch"], parent=pup_s, loc=(0.007 * sx, -0.0045, 0.008),
                   outline=0)
            lid = empty(n + "_lid" + side, parent=ec)
            hemi(n + "_lidm" + side, 0.0515, M["skin"], parent=lid, keep="top", outline=OL * 0.8)
            low = empty(n + "_low" + side, parent=ec)
            hemi(n + "_lowm" + side, 0.0512, M["skin"], parent=low, keep="bottom", outline=0)
            arc = torus(n + "_happy" + side, 0.03, 0.0055, M["dark"], parent=ec, arc=(20, 160),
                        loc=(0, -0.053, -0.014), rot=(90, 0, 0), outline=0)
            arc.scale = (0, 0, 0)
            br = empty(n + "_brow" + side, (0.05 * sx, -0.158, 0.073), parent=hc)
            sphere(n + "_browm" + side, 1.0, M["hair"], parent=br, scale=(0.024, 0.007, 0.0065), outline=0,
                   rot=(-20, 0, 0))
            self.eyes[side] = dict(ec=ec, look=look, pup=pup_s, lid=lid, low=low, arc=arc, brow=br)
        # freckles (5 per cheek loose triangle + 2 on nose bridge)
        pts = []
        for sx in (1, -1):
            cx, cz = 0.1 * sx, -0.066
            for dx, dz in ((0, 0), (0.016, 0.006), (-0.014, 0.008), (0.006, -0.014), (-0.008, -0.012),
                           (0.02, -0.01)):
                pts.append((cx + dx * sx, cz + dz))
        pts += [(0.012, -0.012), (-0.012, -0.012)]
        for i, (x, z) in enumerate(pts):
            p = _surf(R - 0.0006, x, z)
            nrm = Vector((p.x / 1.05 ** 2, p.y, p.z)).normalized()
            ob = sphere(n + "_fr%d" % i, 1.0, M["freckle"], parent=hc, loc=tuple(p), seg=12, rings=6, outline=0)
            ob.scale = (0.0058, 0.0058, 0.0058)
            ob.rotation_euler = nrm.to_track_quat("Z", "Y").to_euler()
            ob.scale = (0.006, 0.006, 0.0022)
        # mouths
        self.mouth_p = empty(n + "_mouthP", tuple(_surf(R, 0, -0.082) + Vector((0, 0.004, 0))), parent=hc,
                             rot=(26, 0, 0))
        mp = self.mouth_p
        self.mouths = {}
        self.mouths["line"] = sphere(n + "_m_line", 1.0, M["dark"], parent=mp, scale=(0.026, 0.008, 0.0055),
                                     outline=0)
        self.mouths["o"] = sphere(n + "_m_o", 1.0, M["mouth"], parent=mp, scale=(0.014, 0.008, 0.017), outline=0)
        ov = empty(n + "_m_oval", parent=mp)
        sphere(n + "_m_ovalm", 1.0, M["mouth"], parent=ov, scale=(0.026, 0.01, 0.036), outline=0)
        sphere(n + "_m_ovalt", 1.0, M["tongue"], parent=ov, loc=(0, -0.006, -0.02), scale=(0.016, 0.006, 0.01),
               outline=0)
        self.mouths["oval"] = ov
        pts = [(-0.03 + 0.06 * i / 10, -0.004, 0.006 * math.sin(i / 10 * 3 * 2 * math.pi)) for i in range(11)]
        self.mouths["wavy"] = tube_path(n + "_m_wavy", pts, r=0.0045, material=M["dark"], outline=0)
        self.mouths["wavy"].parent = mp
        fr = torus(n + "_m_frown", 0.024, 0.0045, M["dark"], parent=mp, arc=(30, 150), rot=(90, 0, 0),
                   loc=(0, -0.004, -0.016), outline=0)
        self.mouths["frown"] = fr
        pts = [(-0.03 + 0.06 * i / 6, -0.004, 0.007 if i % 2 else -0.007) for i in range(7)]
        zz = empty(n + "_m_zig", parent=mp)
        sphere(n + "_m_zigbg", 1.0, M["teeth"], parent=zz, scale=(0.032, 0.007, 0.011), outline=0)
        z = tube_path(n + "_m_zigl", pts, r=0.003, material=M["dark"], outline=0, res=1)
        z.parent = zz
        self.mouths["zigzag"] = zz
        sm = torus(n + "_m_smile", 0.026, 0.0045, M["dark"], parent=mp, arc=(210, 330), rot=(90, 0, 0),
                   loc=(0, -0.004, 0.016), outline=0)
        self.mouths["smile"] = sm
        for key, sc in (("grin", (0.036, 0.012, 0.03)), ("wide", (0.05, 0.013, 0.036))):
            g = empty(n + "_m_" + key, parent=mp)
            hemi(n + "_m_%sm" % key, 1.0, M["mouth"], parent=g, keep="bottom", scale=sc, outline=0,
                 loc=(0, 0, 0.008))
            sphere(n + "_m_%st" % key, 1.0, M["tongue"], parent=g, loc=(0, -0.006, -sc[2] * 0.55 + 0.008),
                   scale=(sc[0] * 0.55, 0.006, sc[2] * 0.35), outline=0)
            # upper lip edge to make the half-moon read
            cyl(n + "_m_%se" % key, 1.0, 1.0, M["dark"], parent=g, loc=(0, -0.002, 0.008), rot=(0, 90, 0),
                scale=(0.003, 0.004, sc[0] * 2.0), outline=0, seg=12)
            self.mouths[key] = g
        self.mouth_base = {k: tuple(ob.scale) for k, ob in self.mouths.items()}
        self.drool = drop_mesh(n + "_drool", 0.007, M["drop"], parent=mp, loc=(0.022, -0.006, -0.012), outline=0,
                               rot=(180, 0, 0))

    # ------------------------------------------------------------------ fx props attached to the head
    def _build_fx(self):
        n, M = self.name, self.M
        hc = self.head_c
        self.sweat = drop_mesh(n + "_sweat", 0.018, M["drop"], parent=hc, loc=(0.15, -0.08, 0.12), outline=0.003)
        self.sweat.scale = (0, 0, 0)
        red = mat("AngerRed", "#E23B3B", 0.3, coat=0.5, emit="#E23B3B", strength=0.6)
        self.anger = empty(n + "_anger", (-0.12, -0.1, 0.13), parent=hc, rot=(70, 0, 20))
        for i in range(4):
            a = i * 90
            o = cyl(n + "_ang%d" % i, 0.006, 0.03, red, parent=self.anger, seg=10, outline=0.002,
                    loc=(0.018 * math.cos(math.radians(a)), 0.018 * math.sin(math.radians(a)), 0),
                    rot=(0, 90, a + 90))
            o.scale = (1, 1, 1)
        self.anger.scale = (0, 0, 0)

    # ------------------------------------------------------------------ per-frame apply
    def apply(self, f, pos=(0, 0, 0), rot=0.0, P=None, E="E1", e_blend=None, look=None, blink=True,
              puff=1.0, stretch=1.0, sq=(1.0, 1.0), head_extra=(0, 0, 0), breathe=True, drool=0.0,
              sweat=0.0, anger=0.0, pupil_wobble=0.0, mouth_open=None, lid_override=None, tilt=(0, 0)):
        """Set the full rig for frame f.

        pos/rot: root location and facing (deg around Z, 0 faces -Y).
        P: expanded pose dict. E: expression code or dict. sq: (xy, z) squash.
        """
        P = P or expand_pose(POSES["idle"])
        e = EXPR[E] if isinstance(E, str) else E
        self.root.location = pos
        self.root.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(rot))
        self.squash.scale = (sq[0], sq[0], sq[1] * stretch)
        br = 1.0 + (0.012 * math.sin(f / 30 * 2 * math.pi / 3.2) if breathe else 0)
        self.torso_s.scale = (puff, puff * (1 + (puff - 1) * 0.8), br)
        self._rot(self.hips, P["hips"])
        self._rot(self.chest, P["chest"])
        nx, ny, nz = P["neck"]
        hx, hy, hz = head_extra
        self._rot(self.neck, (nx + hx, ny + hy, nz + hz))
        for s in "LR":
            self._rot(self.arms[s]["sh"], P["sh" + s])
            self._rot(self.arms[s]["el"], P["el" + s])
            self._rot(self.legs[s]["hip"], P["hip" + s])
            self._rot(self.legs[s]["knee"], P["knee" + s])
            self.legs[s]["foot"].rotation_euler = (-math.radians(P["hip" + s][0] + P["knee" + s][0]) * 0.6, 0, 0)
        # face
        lk = look if look is not None else e.get("look", (0, 0))
        drift = (2.5 * noise1(f / 23.0, hash(self.name) % 97), 2.0 * noise1(f / 29.0, 11 + hash(self.name) % 89))
        lid = e["lid"] if lid_override is None else lid_override
        if blink and e.get("happy", 0) < 0.5:
            for b in self.blinks:
                d = f - b
                if 0 <= d < 6:
                    k = [0.5, 1.0, 1.0, 0.7, 0.35, 0.1][int(d)]
                    lid = max(lid, k)
        pw = 1.0 + (0.06 * math.sin(f * 1.7) if pupil_wobble else 0)
        for s, sx in (("L", 1), ("R", -1)):
            ey = self.eyes[s]
            ey["look"].rotation_euler = (math.radians(lk[1] + drift[1]), 0, math.radians(lk[0] + drift[0]))
            ps = e["pupil"] * pw * (1.0 if lid < 0.8 else max(0.0, (0.95 - lid) / 0.15))
            ey["pup"].scale = (ps, 1, ps)
            th = -math.degrees(math.asin(clamp(1 - 2 * lid, -1, 1)))
            ey["lid"].rotation_euler = (math.radians(th), 0, math.radians(-6 * sx * min(lid, 0.6)))
            low = e.get("low", 0.0)
            thl = math.degrees(math.asin(clamp(1 - 2 * low, -1, 1)))
            ey["low"].rotation_euler = (math.radians(thl), 0, 0)
            hp = e.get("happy", 0.0)
            ey["arc"].scale = (hp, hp, hp)
            raise_ = e["brow_r"] + (e.get("brow_rl", 0.0) if s == "L" else 0.0)
            ey["brow"].location = (0.05 * sx, -0.158, 0.073 + raise_)
            ey["brow"].rotation_euler = (0, math.radians(e["brow_a"] * sx), 0)
        m_name = e["mouth"]
        for k, ob in self.mouths.items():
            on = 1.0 if k == m_name else 0.0
            bx, by, bz = self.mouth_base[k]
            if k == m_name and mouth_open is not None and k in ("oval", "o"):
                ob.scale = (bx, by, bz * mouth_open)
            else:
                ob.scale = (bx * on, by * on, bz * on)
        self.drool.scale = (drool, drool, drool * (1 + 0.3 * math.sin(f * 0.4)))
        self.sweat.scale = (sweat, sweat, sweat)
        a = anger * (1 + 0.15 * math.sin(f * 0.9))
        self.anger.scale = (a, a, a)

    @staticmethod
    def _rot(ob, r):
        ob.rotation_euler = (math.radians(r[0]), math.radians(r[1]), math.radians(r[2]))

    def bun_step(self, f):
        """Spring on the bun driven by head acceleration (call after apply, needs depsgraph update)."""
        bpy.context.view_layer.update()
        hp = self.head_c.matrix_world.translation.copy()
        if self.prev_head is None:
            self.prev_head = hp
            self.prev_vel = Vector((0, 0, 0))
        vel = hp - self.prev_head
        acc = vel - self.prev_vel
        if acc.length > 0.08:  # a cut / teleport: reset
            acc = Vector((0, 0, 0))
            vel = Vector((0, 0, 0))
            self.bun_x = Vector((0, 0, 0))
            self.bun_v = Vector((0, 0, 0))
        self.prev_head, self.prev_vel = hp, vel
        k, c = 0.4, 0.3
        inv = self.head_c.matrix_world.to_3x3().inverted()
        a_loc = inv @ acc
        force = -k * self.bun_x - c * self.bun_v - a_loc * 60.0
        self.bun_v += force
        self.bun_x += self.bun_v
        self.bun_x.x = clamp(self.bun_x.x, -0.6, 0.6)
        self.bun_x.y = clamp(self.bun_x.y, -0.6, 0.6)
        self.bun_x.z = clamp(self.bun_x.z, -0.5, 0.5)
        # displacement -> tilt: x shift => rotate about Y, y shift => rotate about X, z => stretch
        self.bun_p.rotation_euler = (-self.bun_x.y, self.bun_x.x, 0)
        s = 1 + self.bun_x.z * 0.4
        self.bun_p.scale = (1 / math.sqrt(s), 1 / math.sqrt(s), s)

    def objects(self):
        from .core import all_children
        return all_children(self.root)

    def track(self, baker):
        """Register the animated pivots / features for keying."""
        obs = [self.root, self.squash, self.hips, self.torso_s, self.chest, self.neck, self.head_s, self.bun_p,
               self.drool, self.sweat, self.anger]
        for s in "LR":
            obs += [self.arms[s]["sh"], self.arms[s]["el"], self.arms[s]["mit"], self.legs[s]["hip"],
                    self.legs[s]["knee"], self.legs[s]["foot"]]
            e = self.eyes[s]
            obs += [e["look"], e["pup"], e["lid"], e["low"], e["arc"], e["brow"]]
        obs += list(self.mouths.values())
        for ob in obs:
            baker.track_obj(ob)


def hold(mc, side, ob, offset=(0, 0, 0)):
    """Parent a prop to a mitten (squash the mitten 10% against it)."""
    ob.parent = mc.arms[side]["hand"]
    ob.location = offset
    mc.arms[side]["mit"].scale = (1.0, 0.9, 1.0)
