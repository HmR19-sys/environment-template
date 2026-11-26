"""Act 5 - Week 1, the first reward (scenes 5.1-5.4)."""

import math
import random

import bpy
from mathutils import Vector

from ..lib import core, stage, sets, sets2, props, food
from ..lib.core import (mat, emit_mat, glow_disc, sphere, hemi, torus, box, cyl, cone, empty, text3d, latin_text3d,
                        ease_in_out, ease_out, ease_in, prog, clamp, mix, hexc, tube_path, drop_mesh)
from ..lib.mc import pose
from ..lib.actor import E
from .base import shot, S, W, path, snap_lens, drop, appear, cam_shake, vlerp, sq_land
from .common import stage_open

F51_ROOM = W("5.1", "কঠিন") - 2


class Blob:
    """Glossy hot-pink jelly craving creature with dot eyes, cheeky grin, short arms."""

    def __init__(self, name="blob", loc=(0, 0, 0), s=0.22, hold=True):
        self.root = empty(name, loc)
        self.body = empty(name + "_body", parent=self.root)
        jm = mat("Jelly", "#E8436F", 0.08, coat=1.0, sss=0.4, emit="#E8436F", strength=0.25)
        sphere(name + "_b", s, jm, parent=self.body, loc=(0, 0, s * 0.85), scale=(1.0, 0.9, 0.95), outline=0.005)
        self.eyes, self.smile = props.face(name + "_f", self.body, s=s * 1.0, y=-s * 0.86, z=s * 0.95,
                                           cheeks="#FF8FB8", eye_gap=0.28)
        self.pout = torus(name + "_pout", s * 0.12, s * 0.025, mat("FaceDark", "#2A1418", 0.5), parent=self.body,
                          arc=(20, 160), rot=(90, 0, 0), loc=(0, -s * 0.86, s * 0.72), outline=0)
        self.pout.scale = (0, 0, 0)
        self.arms = []
        for sx in (-1, 1):
            a = empty(name + "_arm%d" % sx, (sx * s * 0.85, -s * 0.2, s * 0.8), parent=self.body)
            cyl(name + "_am%d" % sx, s * 0.09, s * 0.45, jm, parent=a, loc=(0, 0, s * 0.22), outline=0.003)
            sphere(name + "_ah%d" % sx, s * 0.12, jm, parent=a, loc=(0, 0, s * 0.45), outline=0.003)
            self.arms.append(a)
        self.sweet = None
        if hold:
            from ..lib.sets2 import roshogolla
            self.sweet = roshogolla(name + "_r", s * 0.28, loc=(0, -s * 0.35, s * 1.95), parent=self.body)

    def track(self, c):
        c.track(self.root, self.body, self.pout, self.smile, *self.arms)
        if self.sweet:
            c.track(self.sweet)

    def wobble(self, f, amp=0.05, speed=0.35):
        k = amp * math.sin(f * speed)
        self.body.scale = (1 + k, 1 + k, 1 - k)


# --------------------------------------------------------------------------- 5.1


@shot("5.1a", S("5.1")["start"], F51_ROOM - 1)
def s51a(c):
    stage_open(c, "দিন ৩", "সপ্তাহ ১", 2, "#F28C28", tear_at=c.f0 + 1)


@shot("5.1b", F51_ROOM, S("5.1")["end"])
def s51b(c):
    f_kt = W("5.1", "কাটতে")
    H = sets.bedroom("dawn")
    curt = H["curtains"]
    a = c.actor("MC", pos=(1.45, -0.55, 0), rot=170, P="idle", ex="E5")
    a.walk(c.f0, c.f0 + 10, cycles=1 / 20)
    a.at(c.f0, pos=(1.5, -0.55, 0))
    a.at(c.f0 + 10, pos=(1.32, 0.45, 0), P="idle")
    a.at(c.f0 + 13, P=pose("idle", sh=(0, -100, 0), el=(0, 30, 0)))
    a.at(c.f0 + 20, P=pose("idle", sh=(0, -150, 0), el=(0, 10, 0)), ex="E7")
    a.at(f_kt - 2, rot=170, P="P3")
    a.at(f_kt + 6, rot=10, ex="E7", pop=True)
    a.at(c.f1, rot=0, P="P3")
    rig = c.rig("L3", (1.3, 0.4, 0.8), (0.1, -1.45, 1.2), scale=0.9)
    rig.bg.inputs[1].default_value = 0.8
    beam = stage.spot("sunbeam", (2.4, 3.6, 2.9), (0.3, -0.6, 0.0), "#FFB45A", 0, angle=22, blend=0.3, radius=0.05)
    c.baker.track(beam.data, "energy")
    vol = stage.volume_haze(0.02, "#FFD9A8")
    c.track(*curt)
    cl = props.storm_cloud("lastcloud", 0.12, "#9AA2B4")
    c.track(cl)
    motes = props.Drift("motes", 40, (0.2, -1.2, 0.3), (1.6, 0.9, 2.0), "#FFE2B0", 0.008, seed=3, strength=4)
    motes.track(c.baker)
    cam = c.camera(24, 4.0)

    def upd(f):
        op = ease_in_out(prog(f, c.f0 + 12, c.f0 + 24))
        for s, p in zip((-1, 1), curt):
            p.location = (1.25 + s * (0.475 + 0.12 + 0.28 * op), 0.88, 2.27 - 0.15)
            p.scale = (1 - 0.35 * op, 1, 1)
            p.rotation_euler = (0, 0, math.radians(4 * math.sin(f * 0.15 + s)))
        beam.data.energy = 4500 * op
        k = op
        rig.key.data.energy = rig.base["key"] * (0.5 + 0.8 * k)
        bpy.context.view_layer.update()
        head = a.mc.head_c.matrix_world.translation
        t = ease_in_out(prog(f, f_kt - 4, f_kt + 12))
        cl.location = head.lerp(Vector((1.25, 1.6, 1.7)), t) + Vector((0, 0, 0.32 * (1 - t)))
        s = 1 - t
        cl.scale = (s, s, s)
        motes.set(f, vis=0.3 + 0.7 * op)
        pos = Vector((0.1, -1.45, 1.2)).lerp(Vector((0.25, -1.2, 1.15)), prog(f, c.f0, c.f1))
        fd = mix((cl.location - pos).length, (head - pos).length, ease_in_out(prog(f, f_kt + 2, f_kt + 12)))
        cam.set(tuple(pos), (1.3, 0.35, 1.05), lens=24, focus=fd, fstop=2.8)
    c.on(upd)


# --------------------------------------------------------------------------- 5.2 push the craving blob away


@shot("5.2", S("5.2")["start"], S("5.2")["end"])
def s52(c):
    f_tb = W("5.2", "তবে")
    f_sm = W("5.2", "সামলানো")
    H = sets.bedroom("dawn")
    bl = Blob("blob", loc=(0.6, -1.25, 0), s=0.2)
    bl.track(c)
    a = c.actor("MC", pos=(0.05, -1.15, 0), rot=-35, P="P3", ex="E7")
    a.at(f_tb - 4, rot=-60, P="P3")
    a.at(f_tb + 2, P="push", ex="E7", pos=(0.12, -1.18, 0))
    a.at(f_tb + 10, P="push")
    a.at(f_sm + 2, P=pose("idle", shL=(-40, 0, -30), elL=(-60, 0, 0), shR=(-40, 0, 30), elR=(-60, 0, 0)), ex="E8")
    a.at(c.f1, P="P3", ex="E7")
    th = props.Thermometer("nthermo", loc=(-0.62, 0.55, 0.68), h=0.4, scale=0.5)
    th.track(c.baker)
    rig = c.rig("L3", (0.4, -1.2, 0.6), (0.2, -3.0, 0.5), scale=0.9)
    rig.key.data.energy *= 1.4
    rig.base["key"] = rig.key.data.energy
    beam = stage.spot("sunbeam", (2.4, 3.6, 2.9), (0.3, -0.6, 0.0), "#FFB45A", 4500, angle=22, blend=0.3, radius=0.05)
    cam = c.camera(35, 4.0)

    def upd(f):
        push = prog(f, f_tb + 2, f_tb + 26)
        x = 0.6 + 1.4 * ease_out(push)
        bl.root.location = (x, -1.25 - 0.25 * ease_out(push), 0)
        bl.root.rotation_euler = (0, 0, math.radians(-30 + 540 * ease_out(push)) if f > f_tb + 2 else math.radians(-30))
        bl.wobble(f, 0.05 + 0.08 * math.sin(math.pi * push), 0.5)
        hold = 1.0 - prog(f, f_tb + 2, f_tb + 6)
        for i, arm in enumerate(bl.arms):
            arm.rotation_euler = (math.radians(-150 * hold - 20), 0, 0)
        if bl.sweet:
            bl.sweet.scale = (hold, hold, hold)
        pk = 1.0 if f > f_tb + 14 else 0.0
        bl.pout.scale = (pk, pk, pk)
        bl.smile.scale = (1 - pk, 1 - pk, 1 - pk)
        th.set(f, mix(0.55, 0.4, ease_out(prog(f, f_tb + 4, f_tb + 14))))
        if f < f_tb:
            t = prog(f, c.f0, f_tb)
            cam.set((0.55, -2.35, 0.25), (0.45, -1.2, 0.5), lens=35)
        else:
            # whip with the sliding blob, then whip back to the MC
            w = ease_out(prog(f, f_tb + 3, f_tb + 9))
            back = ease_out(prog(f, f_sm, f_sm + 6))
            aim = Vector((0.3, -1.2, 0.55)).lerp(Vector((1.7, -1.45, 0.3)), w).lerp(Vector((0.1, -1.15, 0.7)), back)
            cam.set((0.45, -3.0, 0.55), tuple(aim), lens=mix(35, 40, back))
    c.on(upd)


# --------------------------------------------------------------------------- 5.3a first reward: gift + medal


@shot("5.3a", S("5.3")["start"], W("5.3", "দুপুরের") - 1)
def s53a(c):
    f_pr = W("5.3", "প্রথম")
    stage.world("#141C42", 0.45)
    sets.studio(spot_col="#B08A2A", spot_pos=(0, 3, 1.2), spot_size=3.0)
    gift = empty("gift", (0, 0, 0))
    gm = mat("GiftGold", "#F2C440", 0.2, metal=0.7, coat=0.8)
    rm = mat("GiftRibbon", "#D8283A", 0.3, coat=0.7, sheen=0.4)
    box("gift_box", (0.5, 0.5, 0.42), gm, parent=gift, loc=(0, 0, 0.21), bevel=0.02, outline=0.006)
    box("gift_rib1", (0.52, 0.08, 0.43), rm, parent=gift, loc=(0, 0, 0.21), outline=0)
    box("gift_rib2", (0.08, 0.52, 0.43), rm, parent=gift, loc=(0, 0, 0.21), outline=0)
    lid = empty("gift_lid", (0, 0, 0.42), parent=gift)
    box("lid_m", (0.56, 0.56, 0.1), gm, parent=lid, loc=(0, 0, 0.05), bevel=0.02, outline=0.006)
    box("lid_r1", (0.58, 0.08, 0.11), rm, parent=lid, loc=(0, 0, 0.05), outline=0)
    box("lid_r2", (0.08, 0.58, 0.11), rm, parent=lid, loc=(0, 0, 0.05), outline=0)
    for sx in (-1, 1):
        torus("bow%d" % sx, 0.07, 0.022, rm, parent=lid, loc=(sx * 0.07, 0, 0.14), rot=(90, 0, sx * 25), outline=0.004)
    medal = empty("medal", (0, 0, 0.3))
    cyl("medal_disc", 0.2, 0.05, mat("MedalGold", "#F7C948", 0.15, metal=0.9, coat=0.6), parent=medal, rot=(90, 0, 0),
        bevel=0.012, outline=0.006)
    torus("medal_rim", 0.18, 0.012, mat("MedalRim", "#E0A020", 0.2, metal=0.9), parent=medal, rot=(90, 0, 0),
          loc=(0, -0.028, 0), outline=0)
    text3d("medal_num", "১", size=0.26, depth=0.03, material=mat("MedalNum", "#FFF2C0", 0.2, metal=0.5, emit="#F7C948",
                                                                    strength=0.6), parent=medal, loc=(0, -0.04, 0.02),
           outline=0.004)
    for sx in (-1, 1):
        box("medal_ribbon%d" % sx, (0.08, 0.02, 0.32), mat("MedalRibbon", "#2D4BA8", 0.4), parent=medal,
            loc=(sx * 0.07, 0.03, 0.3), rot=(0, sx * 18, 0), outline=0.004)
    rays = props.light_rays("rays", 12, 1.6, "#FFE7A0", 2.5, loc=(0, 0.25, 0.95))
    c.track(gift, lid, medal, rays)
    conf = props.Burst("conf", 40, "confetti", ["#F7C948", "#E8436F", "#46C8E8", "#3DBE6B"], 0.04,
                       center=(0, 0, 1.6), speed=0.05, gravity=0.0009, life=50, seed=7, spread=(1.2, 0.5, 0.6))
    conf.track(c.baker)
    sp = props.Drift("gsp", 24, (-0.8, -0.6, 0.2), (0.8, 0.6, 1.8), "#F7C948", 0.03, "star", seed=2)
    sp.track(c.baker)
    c.rig("L5", (0, 0, 0.6), (0, -2.4, 0.9), rim="#F7C948")
    cam = c.camera(50, 4.0)

    def upd(f):
        gift.location = (0, 0, drop(f, c.f0, 1.4, 0.0, 14))
        gs = 1.0 if f >= c.f0 else 0
        xy, zz = sq_land(f, c.f0 + 5, 0.3, 8)
        gift.scale = (gs * xy, gs * xy, gs * zz)
        lt = prog(f, f_pr - 2, f_pr + 10)
        lt2 = ease_in(prog(f, f_pr - 2, f_pr + 12))
        lid.location = (1.6 * lt2, -0.2 * lt2, 0.42 + 1.5 * lt2)
        lid.rotation_euler = (math.radians(-90 * lt2), math.radians(220 * lt2), 0)
        lid.scale = (1, 1, 1) if lt2 < 0.98 else (0, 0, 0)
        mt = ease_out(prog(f, f_pr, f_pr + 16))
        medal.location = (0, -0.05, mix(0.25, 0.95, mt) + 0.03 * math.sin(f * 0.15))
        ms = mt
        medal.scale = (ms, ms, ms)
        medal.rotation_euler = (0, 0, math.radians(720 * (1 - mt) + 12 * math.sin(f * 0.1)))
        rs = ease_out(prog(f, f_pr + 4, f_pr + 16))
        rays.scale = (rs, rs, rs)
        rays.rotation_euler = (math.radians(90), 0, f * 0.02)
        rays.rotation_euler = (0, f * 0.02, 0)
        conf.set(f, f_pr + 2)
        sp.set(f, vis=rs)
        az = mix(-15, 15, ease_in_out(prog(f, c.f0, c.f1)))
        pos = stage.orbit_pos((0, 0, 0.7), 2.6, az, 0.2)
        cam.set(pos, (0, 0, 0.72), lens=50)
    c.on(upd)


# --------------------------------------------------------------------------- 5.3b office callback (bright, typing)


@shot("5.3b", W("5.3", "দুপুরের"), W("5.3", "এনার্জি") - 1)
def s53b(c):
    O = sets2.office(bright=1.3)
    a = c.actor("MC", pos=sets2.OFFICE_SEAT, P="type", ex="E8")
    a.at(c.f1, P="type", ex="E8")

    def typing(f):
        tp = 10 * math.sin(f * 1.6)
        return {"P": pose("type", shL=(-55 + tp, 0, -14), shR=(-55 - tp, 0, 14), elL=(-40 - tp, 0, 0),
                          elR=(-40 + tp, 0, 0))}
    a.funcs.append(typing)
    zs = [props.z_letter("zz%d" % i, 0.09) for i in range(3)]
    for z in zs:
        c.track(z)
    pops = [props.Burst("zp%d" % i, 8, "ball", "#DDEBFF", 0.012, center=(0, 0, 0), speed=0.02, gravity=0.0, life=10,
                        seed=i) for i in range(3)]
    for p in pops:
        p.track(c.baker)
    O["batt"].track(c.baker)
    c.rig("L4", (0, 0.4, 0.8), sets2.OFFICE_CAM["pos"], scale=0.7)
    cam = c.camera(50, 2.8)
    oc = sets2.OFFICE_CAM
    flicks = [c.f0 + 14 + i * 12 for i in range(3)]

    def upd(f):
        t = prog(f, c.f0, c.f1)
        pos = Vector(oc["pos"]).lerp(Vector(oc["tgt"]), 0.12 * ease_in_out(t))
        cam.set(tuple(pos), oc["tgt"], lens=oc["lens"], fstop=oc["fstop"])
        O["batt"].set(f, 4.0)
        for i, (z, fl, p) in enumerate(zip(zs, flicks, pops)):
            ti = prog(f, fl - 12, fl)
            start = Vector((-0.6 + 0.1 * i, 0.3, 1.3 + 0.1 * i))
            end = Vector((-0.18, 0.25, 1.12))
            z.location = start.lerp(end, ease_out(ti))
            vis = 1.0 if fl - 12 <= f < fl else 0.0
            z.scale = (vis, vis, vis)
            z.rotation_euler = (math.radians(90), 0, math.radians(15 * math.sin(f * 0.2)))
            p.center = end
            p.set(f, fl)
    c.on(upd)


# --------------------------------------------------------------------------- 5.3c day track: flat energy line


@shot("5.3c", W("5.3", "এনার্জি"), W("5.3", "মেজাজও") - 3)
def s53c(c):
    stage.world("#141C42", 0.45)
    sets.studio(spot_col="#3A4FA0", spot_pos=(0, 3, 1.0), spot_size=3.0)
    for nm in ("cyc", "cyc_spot"):
        bpy.data.objects[nm].location.y += 6.0
    L = 7.0
    box("runway", (0.9, L, 0.06), mat("Runway", "#2A3670", 0.5), loc=(0, L / 2 - 0.5, 0.03), bevel=0.02, outline=0.006)
    for s in (-1, 1):
        box("rw_edge%d" % s, (0.04, L, 0.07), emit_mat("RwEdge", "#46C8E8", 3), loc=(s * 0.45, L / 2 - 0.5, 0.04),
            outline=0)
    markers = [("সকাল", 0.6, "sunrise"), ("দুপুর", 3.0, "sun"), ("রাত", 5.4, "moon")]
    for i, (lab, y, icon) in enumerate(markers):
        m = empty("mk%d" % i, (0.75, y, 0))
        cyl("mk_post%d" % i, 0.05, 0.9, mat("Post", "#E8E8F0", 0.4), parent=m, loc=(0, 0, 0.45), outline=0.005)
        if icon == "sunrise":
            hemi("mk_icon%d" % i, 0.16, emit_mat("Sunrise", "#FFB45A", 3), parent=m, loc=(0, 0, 1.0), rot=(90, 0, 0),
                 outline=0.004)
        elif icon == "sun":
            sphere("mk_icon%d" % i, 0.15, emit_mat("SunIcon", "#F7D24A", 4), parent=m, loc=(0, 0, 1.05), outline=0.004)
        else:
            torus("mk_icon%d" % i, 0.11, 0.05, emit_mat("MoonIcon", "#F6E7A8", 3), parent=m, arc=(60, 300),
                  loc=(0, 0, 1.05), rot=(90, 0, 90), outline=0.004)
        text3d("mk_lab%d" % i, lab, size=0.13, depth=0.02, material=mat("MkLab", "#FFFFFF", 0.4), parent=m,
               loc=(0, 0, 1.32), rot=(90, 0, 90), outline=0.003)
    line_p = empty("eline_p", (0, -0.3, 0.45))
    cyl("eline", 0.035, 1.0, emit_mat("Energy", "#FFD23F", 5), parent=line_p, rot=(-90, 0, 0), loc=(0, 0.5, 0), outline=0)
    c.track(line_p)
    pts = []
    for i in range(70):
        y = -0.3 + 5.9 * i / 69
        pts.append((0, y, 0.28 + 0.16 * math.sin(y * 4.5) + 0.1 * math.sin(y * 9.3)))
    tube_path("ghost", pts, r=0.018, material=mat("Ghost", "#E8436F", 0.3, alpha=0.3, emit="#E8436F", strength=0.5),
              outline=0, res=2)
    bt = props.Battery("rbatt", loc=(0, 5.7, 0.75), scale=1.0)
    bt.track(c.baker)
    rg = c.rig("L7", (0, 2.5, 0.6), (0, -1.5, 0.8), rim="#FFD23F", scale=1.6)
    rg.bg.inputs[1].default_value = 0.8
    cam = c.camera(28, 5.6)

    def upd(f):
        t = prog(f, c.f0 + 2, c.f1 - 8)
        line_p.scale = (1, max(0.001, 5.9 * ease_in_out(t)), 1)
        y = mix(-1.3, 3.0, ease_in_out(prog(f, c.f0, c.f1)))
        cam.set((-1.0, y, 1.15), (0.1, min(y + 2.2, 5.6), 0.55), lens=28, fstop=5.6)
        bt.set(f, 4.0 * appear(f, c.f1 - 24, 8) + 0.001)
        s = appear(f, c.f1 - 26, 8)
        bt.root.scale = (s, s, s)
    c.on(upd)


# --------------------------------------------------------------------------- 5.3d content portrait


@shot("5.3d", W("5.3", "মেজাজও") - 2, S("5.3")["end"])
def s53d(c):
    H = sets.bedroom("day")
    a = c.actor("MC", pos=(0.35, -0.9, 0), rot=-10, P="P3", ex=E("E7", lid=1.0, happy=1.0, mouth="smile"))
    a.at(c.f1, P=pose("P3", neck=(-6, 0, 4)))
    sun = empty("suntoy")
    sphere("st_body", 0.09, mat("SunToy", "#F7D24A", 0.3, emit="#F7C948", strength=0.8), parent=sun, outline=0.004)
    for i in range(8):
        a_ = math.radians(i * 45)
        cone("st_ray%d" % i, 0.025, 0.0, 0.06, mat("SunToy", "#F7D24A", 0.3), parent=sun,
             loc=(0.13 * math.cos(a_), -0.0, 0.13 * math.sin(a_)), rot=(0, 90 - i * 45, 0), outline=0.003)
    props.face("st_face", sun, s=0.09, y=-0.085, z=0.0, cheeks="#FF9F5A")
    c.track(sun)
    birds = []
    bm = mat("Bird", "#46C8E8", 0.3)
    for i in range(2):
        b = empty("bird%d" % i)
        sphere("bird_b%d" % i, 0.035, bm, parent=b, outline=0.003, scale=(1.4, 1, 1))
        wings = []
        for sx in (-1, 1):
            w = empty("bird_wp%d_%d" % (i, sx), parent=b)
            sphere("bird_w%d_%d" % (i, sx), 1.0, bm, parent=w, loc=(0, 0, 0.03 * 0), scale=(0.02, 0.05, 0.006),
                   outline=0.0)
            wings.append(w)
        birds.append((b, wings))
        c.track(b, *wings)
    c.rig("L4", (0.35, -0.9, 1.0), (0.45, -2.6, 1.0), scale=0.8)
    cam = c.camera(85, 2.0)

    def upd(f):
        bpy.context.view_layer.update()
        head = a.mc.head_c.matrix_world.translation
        sun.location = head + Vector((0.0, 0.05, 0.36 + 0.03 * math.sin(f * 0.2)))
        sun.rotation_euler = (0, math.radians(8 * math.sin(f * 0.15)), 0)
        for i, (b, wings) in enumerate(birds):
            t = prog(f, c.f0 + 4 + i * 6, c.f1)
            b.location = (mix(-0.3, 1.0, t), -1.0, 1.2 + 0.08 * i + 0.04 * math.sin(f * 0.5))
            for sx, w in zip((-1, 1), wings):
                w.rotation_euler = (0, 0, 0)
                w.rotation_euler = (math.radians(50 * math.sin(f * 1.4)) * sx, 0, 0)
        t = prog(f, c.f0, c.f1)
        pos = Vector((0.45, -2.9, 1.02)).lerp(Vector((0.42, -2.6, 1.0)), ease_in_out(t))
        cam.set(tuple(pos), tuple(head + Vector((0, 0, 0.08))), lens=85, fstop=2.0)
    c.on(upd)


# --------------------------------------------------------------------------- 5.4a dinner: sweets -> fruit


def dining(c):
    plank_m = None
    sets.plank_floor(-3, 3, -3, 2.0)
    sets.wall("dwall", -4, 4, 0, 3, 2.0, "#26305E")
    tbl = empty("dtable", (0, 0.2, 0))
    box("dt_top", (1.5, 0.9, 0.05), mat("Wood", sets.WOOD, 0.6), parent=tbl, loc=(0, 0, 0.56), bevel=0.015, outline=0.006)
    box("dt_cloth", (1.0, 0.92, 0.012), mat("Cloth", "#C8283A", 0.8, sheen=0.4), parent=tbl, loc=(0, 0, 0.59),
        outline=0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("dt_leg%d%d" % (sx, sy), (0.06, 0.06, 0.55), mat("Wood", sets.WOOD, 0.6), parent=tbl,
                loc=(sx * 0.68, sy * 0.38, 0.275), outline=0.005)
    lamp = empty("plamp", (0, 0.2, 1.65))
    cyl("pl_cord", 0.006, 1.5, mat("Cord", "#1A1A24", 0.5), parent=lamp, loc=(0, 0, 0.8), outline=0)
    cone("pl_shade", 0.25, 0.06, 0.2, mat("HShade", "#E8B23A", 0.35, metal=0.3), parent=lamp, loc=(0, 0, 0.1),
         outline=0.006)
    sphere("pl_bulb", 0.05, emit_mat("Bulb", "#FFE3A0", 10), parent=lamp, loc=(0, 0, 0.02), outline=0)
    stage.spot("pl_light", (0, 0.2, 1.6), (0, 0.2, 0.5), "#FFC46B", 220, angle=75, blend=0.6)
    stage.point("pl_fill", (0, 0.2, 1.5), "#FFC46B", 30, radius=0.2, shadow=False, dist=4)
    chair = empty("dchair", (0, 0.85, 0))
    cm = mat("Chair", "#2F6F73", 0.5)
    box("dc_seat", (0.45, 0.42, 0.06), cm, parent=chair, loc=(0, 0, 0.36), bevel=0.02, outline=0.005)
    box("dc_back", (0.45, 0.06, 0.5), cm, parent=chair, loc=(0, 0.2, 0.65), bevel=0.02, outline=0.005)
    # night window
    plane = core.plane("dwin", 0.8, 0.9, core.gradient_emit_mat("DWin", "#24306A", "#0E1636", 1.0, radial=False),
                       loc=(1.1, 1.99, 1.5), rot=(90, 0, 0))
    plane.rotation_euler = (math.radians(90), math.radians(-90), 0)
    sphere("dmoon", 0.08, emit_mat("Moon", "#F6E7A8", 5.0), loc=(1.2, 1.97, 1.7), outline=0)
    return tbl


@shot("5.4a", S("5.4")["start"], W("5.4", "বা") - 1)
def s54a(c):
    f_ra = W("5.4", "রাতের")
    f_ov = W("5.4", "অভ্যাস")
    f_fl = W("5.4", "ফল")
    dining(c)
    a = c.actor("MC", pos=(0, 0.8, 0.02), rot=0, P="sit", ex="E1")
    a.at(f_ra + 10, ex="E4", pop=True)
    a.at(f_ov, ex="E2")
    a.at(f_fl - 2, ex="E2", P="sit")
    a.at(f_fl + 4, ex="E8", pop=True, P="eat")
    a.at(c.f1, P="eat", ex="E8")
    cyl("eplate", 0.15, 0.015, mat("Ceramic", "#FFFFFF", 0.25, coat=0.6), loc=(0, 0.45, 0.605), bevel=0.006,
        outline=0.004)
    bowl, drip = food.sweet_bowl("dbowl")
    fruit = food.fruit_plate("dfruit")
    q = latin_text3d("qmark", "?", size=0.22, depth=0.05, material=mat("QPink", "#E8436F", 0.2, emit="#E8436F",
                                                                         strength=1.0), outline=0.004)
    orange = sphere("seg", 1.0, mat("Orange", "#F7932A", 0.4), scale=(0.035, 0.014, 0.022), outline=0.003)
    c.track(bowl, fruit, q, orange, drip)
    burst = props.Burst("gb", 18, "star", "#3DBE6B", 0.035, center=(0, 0.2, 0.75), speed=0.04, gravity=0.0003, life=18)
    burst.track(c.baker)
    c.rig("L1", (0, 0.6, 0.9), (0.3, -1.2, 1.1), scale=0.8)
    cam = c.camera(50, 2.8)

    def upd(f):
        st = f_ra + 2
        bx = mix(0.9, 0.0, ease_out(prog(f, st, st + 12)))
        sp = ease_in_out(prog(f, f_fl - 8, f_fl))
        ang = 360 * sp
        bowl.location = (bx, 0.2, 0.6)
        bowl.rotation_euler = (0, 0, math.radians(ang))
        bs = 1.0 if f < f_fl - 4 else 0.0
        bowl.scale = (bs, bs, bs)
        fruit.location = (0, 0.2, 0.6)
        fruit.rotation_euler = (0, 0, math.radians(ang))
        fs = 0.0 if f < f_fl - 4 else 1.0
        fruit.scale = (fs, fs, fs)
        drip.scale = (0, 0, 0)
        qs = appear(f, f_ov - 6, 8) * (1.0 if f < f_fl - 6 else 0.0)
        q.location = (0.0, 0.2, 0.95 + 0.03 * math.sin(f * 0.3))
        q.scale = (qs, qs, qs)
        q.rotation_euler = (math.radians(90), 0, math.radians(10 * math.sin(f * 0.2)))
        burst.set(f, f_fl - 3)
        bpy.context.view_layer.update()
        hand = a.mc.arms["R"]["hand"].matrix_world.translation
        oc = 1.0 if f > f_fl + 4 else 0.0
        orange.location = hand + Vector((0, -0.04, -0.03))
        orange.scale = (0.035 * oc, 0.014 * oc, 0.022 * oc)
        lens = snap_lens(f, f_fl, 50, 62) if f >= f_fl else 50
        aim = Vector((0, 0.45, 0.85)) if f < f_fl else Vector((0, 0.35, 0.8))
        t = prog(f, c.f0, c.f1)
        cam.set((mix(0.45, 0.35, t), -1.25, 1.05), tuple(aim), lens=lens, fstop=2.8)
    c.on(upd)


# --------------------------------------------------------------------------- 5.4b night walk


@shot("5.4b", W("5.4", "বা"), S("5.4")["end"])
def s54b(c):
    sets2.street()
    a = c.actor("MC", pos=(-0.5, 0, 0.08), rot=180, P="idle", ex="E8")
    a.walk(c.f0 - 30, c.f1 + 30, cycles=1 / 24)
    a.pos_ease = lambda t: t
    a.at(c.f0 - 2, pos=(-0.5, -0.1, 0.08))
    a.at(c.f1 + 2, pos=(-0.5, 2.7, 0.08))
    pm = mat("Pole", "#2A2E3A", 0.4, metal=0.5)
    for i in range(6):
        cyl("bollard%d" % i, 0.05, 0.9, pm, loc=(0.75, -0.5 + i * 1.1, 0.45), outline=0.005)
        sphere("bollcap%d" % i, 0.06, emit_mat("StreetBulb", "#FFE3A0", 4), loc=(0.75, -0.5 + i * 1.1, 0.92), outline=0)
    tag = empty("steptag")
    box("tag_b", (0.3, 0.03, 0.14), mat("TagG", "#3DBE6B", 0.3, coat=0.5, emit="#3DBE6B", strength=0.4), parent=tag,
        bevel=0.03, outline=0.004)
    text3d("tag_t", "হাঁটা", size=0.08, depth=0.012, material=mat("TagT", "#FFFFFF", 0.4), parent=tag,
           loc=(0, -0.02, 0), outline=0)
    c.track(tag)
    c.rig("L1", (-0.5, 0, 0.7), (1.2, 0, 0.8), scale=0.9)
    sky = core.plane("nsky", 80, 30, core.gradient_emit_mat("NSky", "#24306A", "#0E1636", 1.0, radial=False),
                     loc=(0, 40, 8), rot=(90, 0, 0))
    sphere("nmoon", 1.2, emit_mat("Moon", "#F6E7A8", 4), loc=(-6, 38, 14), outline=0)
    cam = c.camera(35, 2.8)

    def upd(f):
        y = mix(-0.1, 2.7, prog(f, c.f0 - 2, c.f1 + 2))
        tag.location = (-0.15, y - 0.1, 1.35 + 0.03 * math.sin(f * 0.3))
        tag.rotation_euler = (0, 0, math.radians(90))
        cam.set((1.35, y + 0.2, 0.75), (-0.5, y + 0.05, 0.62), lens=35, fstop=2.8)
    c.on(upd)
