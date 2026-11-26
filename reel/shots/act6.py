"""Act 6 - Week 4 (scenes 6.1-6.5). Full day light, green and cyan accents."""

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
from .act5 import Blob

F61_ROOM = W("6.1", "বেশিরভাগ") - 1


@shot("6.1a", S("6.1")["start"], F61_ROOM - 1)
def s61a(c):
    stage_open(c, "সপ্তাহ ১", "সপ্তাহ ৪", 3, "#3DBE6B", tear_at=c.f0 + 1)


def symptom_icon(kind, parent, s=0.07):
    red = mat("IconRed", "#E23B3B", 0.2, emit="#E23B3B", strength=1.0)
    white = mat("IconWhite", "#FFFFFF", 0.3)
    if kind == 0:  # head with lightning bolt
        sphere("ic_head", s * 0.8, mat("Skin", "#C88B5A", 0.55), parent=parent, outline=0.002)
        tube_path("ic_bolt", [(0, -s * 0.8, s * 0.5), (s * 0.3, -s * 0.8, s * 0.1), (-s * 0.1, -s * 0.8, 0.0),
                              (s * 0.2, -s * 0.8, -s * 0.5)], r=s * 0.12, material=red, outline=0, res=1).parent = parent
    elif kind == 1:  # empty battery
        b = props.Battery("ic_batt", scale=s * 1.6)
        b.root.parent = parent
        b.set(0, 1.0)
    elif kind == 2:  # anger mark
        for i in range(4):
            a = i * 90
            cyl("ic_ang%d" % i, s * 0.12, s * 0.6, red, parent=parent,
                loc=(s * 0.35 * math.cos(math.radians(a)), -s * 0.2, s * 0.35 * math.sin(math.radians(a))),
                rot=(0, a + 90, 0), outline=0)
    else:  # spiral
        pts = [(s * (k / 20) * math.cos(k * 0.8), -s * 0.3, s * (k / 20) * math.sin(k * 0.8)) for k in range(21)]
        tube_path("ic_spiral", pts, r=s * 0.08, material=white, outline=0).parent = parent


@shot("6.1b", F61_ROOM, S("6.1")["end"])
def s61b(c):
    f_ch = W("6.1", "চলে")
    H = sets.bedroom("day")
    a = c.actor("MC", pos=(0.35, -1.0, 0), rot=0, P="P3", ex="E7")
    a.at(f_ch + 18, P="P3", ex="E7")
    a.at(f_ch + 21, P="P8", ex="E8", pop=True)
    bubbles = []
    gm = mat("Bubble", "#E23B3B", 0.02, alpha=0.45, coat=1.0, emit="#E23B3B", strength=0.3)
    for i in range(4):
        b = empty("bub%d" % i)
        sphere("bub_s%d" % i, 0.14, gm, parent=b, outline=0.004)
        icp = empty("bub_ic%d" % i, parent=b)
        symptom_icon(i, icp)
        bubbles.append(b)
        c.track(b)
    bursts = [props.Burst("gb%d" % i, 12, "star", "#3DBE6B", 0.03, speed=0.04, gravity=0.0002, life=16, seed=i)
              for i in range(4)]
    ticks = [props.tick("gt%d" % i, "#3DBE6B", 0.12) for i in range(4)]
    for b in bursts:
        b.track(c.baker)
    for t in ticks:
        c.track(t)
    rg = c.rig("L4", (0.35, -1.0, 0.6), (0.35, -2.6, 0.3))
    rg.key.data.energy *= 1.6
    rg.base["key"] = rg.key.data.energy
    cam = c.camera(24, 4.0)

    def upd(f):
        for i, (b, bu, tk) in enumerate(zip(bubbles, bursts, ticks)):
            ang = f * 0.06 + i * math.pi / 2
            p = Vector((0.35 + 0.62 * math.cos(ang), -1.0 + 0.62 * math.sin(ang), 0.36 + 0.06 * math.sin(f * 0.1 + i)))
            b.location = p
            b.rotation_euler = (0, 0, -ang)
            pf = f_ch + i * 5
            s = appear(f, c.f0 + i * 2, 8) if f < pf else 0.0
            b.scale = (s, s, s)
            bu.center = p
            bu.set(f, pf)
            tk.location = p + Vector((0, 0, 0.05))
            k = appear(f, pf, 6) * (1 - prog(f, pf + 14, pf + 20))
            tk.scale = (k, k, k)
            tk.rotation_euler = (0, 0, 0)
        az = -f * 0.25
        pos = stage.orbit_pos((0.35, -1.0, 0.5), 1.6, mix(15, -20, prog(f, c.f0, c.f1)), -0.15)
        cam.set(pos, (0.35, -1.0, 0.68), lens=24)
    c.on(upd)


# --------------------------------------------------------------------------- 6.2 cravings only with stress / habit


@shot("6.2a", S("6.2")["start"], W("6.2", "স্ট্রেসে") - 1)
def s62a(c):
    H = sets.bedroom("day")
    a = c.actor("MC", pos=(0.1, -1.0, 0), rot=10, P="P3", ex="E7")
    th = props.Thermometer("tth", loc=(0.62, -1.05, 0.15), h=0.8, scale=1.0)
    th.track(c.baker)
    c.rig("L4", (0.35, -1.0, 0.7), (0.35, -2.6, 0.8))
    cam = c.camera(35, 4.0)

    def upd(f):
        th.set(f, 0.15 + 0.01 * math.sin(f * 0.3))
        t = ease_in_out(prog(f, c.f0, c.f1))
        cam.set((0.4, mix(-3.0, -2.6, t), 0.8), (0.38, -1.0, 0.65), lens=35)
    c.on(upd)


@shot("6.2b", W("6.2", "স্ট্রেসে"), W("6.2", "পুরনো") - 1)
def s62b(c):
    O = sets2.office(bright=1.2)
    f0 = c.f0
    a = c.actor("MC", pos=sets2.OFFICE_SEAT, P="type", ex="E7")
    a.at(f0 + 3, ex="E3", pop=True, sweat=1.0)
    a.at(f0 + 16, ex="E7", P=pose("type", neck=(-4, 0, 6)))
    stack = empty("stack")
    pm = mat("PaperW", "#FBF8F0", 0.7)
    for i in range(10):
        box("ppr%d" % i, (0.3, 0.22, 0.02), pm, parent=stack, loc=(0.005 * math.sin(i * 1.7), 0.004 * math.cos(i), 0.01 + i * 0.021),
            rot=(0, 0, 3 * math.sin(i * 2.1)), outline=0.003)
    stamp = box("stamp", (0.26, 0.1, 0.008), mat("StampRed", "#E23B3B", 0.4), parent=stack, loc=(0, 0, 0.22),
                outline=0.002)
    text3d("stamp_t", "ডেডলাইন", size=0.05, depth=0.004, material=mat("StampTxt", "#FFFFFF", 0.4), parent=stack,
           loc=(0, 0, 0.226), rot=(0, 0, 0), outline=0)
    c.track(stack)
    flutter = []
    for i in range(4):
        p = box("fl%d" % i, (0.2, 0.14, 0.004), pm, outline=0.002)
        flutter.append(p)
        c.track(p)
    th = props.Thermometer("dth", loc=(-0.45, 0.05, 0.545), h=0.4, scale=0.55)
    th.track(c.baker)
    bl = Blob("blob", loc=(0.55, -0.32, 0.3), s=0.13, hold=False)
    bl.track(c)
    c.rig("L4", (0, 0.4, 0.8), sets2.OFFICE_CAM["pos"], scale=0.7)
    cam = c.camera(50, 2.8)
    oc = sets2.OFFICE_CAM

    def upd(f):
        stack.location = (0.3, -0.1, drop(f, f0 - 3, 1.4, 0.545, 10))
        s = 1.0 if f >= f0 - 3 else 0
        stack.scale = (s, s, s)
        for i, p in enumerate(flutter):
            t = prog(f, f0 + 1, f0 + 25)
            p.location = (0.3 + (0.4 * t) * math.cos(i * 1.6), -0.1 - 0.2 * t + 0.05 * math.sin(i), 0.8 + 0.3 * math.sin(math.pi * t) - 0.2 * t)
            p.rotation_euler = (t * 4 + i, t * 3, t * 2 * i)
            k = 1.0 if 0 < t < 1 else 0.0
            p.scale = (k, k, k)
        lv = 0.15 + 0.3 * math.sin(math.pi * prog(f, f0, f0 + 18))
        th.set(f, lv)
        bl.root.location = (0.55, -0.32, mix(0.25, 0.42, ease_out(prog(f, f0 + 8, f0 + 14))))
        bl.wobble(f, 0.04)
        lens = snap_lens(f, f0, 50, 60)
        cam.set(oc["pos"], (0.12, 0.1, 0.75), lens=lens, fstop=oc["fstop"])
    c.on(upd)


@shot("6.2c", W("6.2", "পুরনো"), S("6.2")["end"])
def s62c(c):
    f0 = c.f0
    sets.plank_floor(-3, 3, -3, 1.0)
    sets.wall("tw", -4, 4, 0, 3, 1.0, "#A9B7D6")
    ck = empty("wclock", (0.0, 0.97, 1.55))
    cyl("wc_face", 0.2, 0.04, mat("ClockFace", "#FFFDF5", 0.4), parent=ck, rot=(90, 0, 0), outline=0.006)
    torus("wc_rim", 0.2, 0.025, mat("ClockRim", "#2A2E3A", 0.3), parent=ck, rot=(90, 0, 0), loc=(0, -0.01, 0),
          outline=0.004)
    for i in range(12):
        a_ = math.radians(i * 30)
        box("wc_t%d" % i, (0.012, 0.01, 0.035 if i % 3 == 0 else 0.02), mat("ClockTick", "#2A2E3A", 0.4), parent=ck,
            loc=(0.16 * math.sin(a_), -0.025, 0.16 * math.cos(a_)), rot=(0, math.degrees(a_), 0), outline=0)
    hm = mat("ClockHand", "#1A1A24", 0.3)
    hp = empty("wc_hour", (0, -0.03, 0), parent=ck)
    box("wc_h", (0.016, 0.008, 0.1), hm, parent=hp, loc=(0, 0, 0.045), outline=0)
    mp = empty("wc_min", (0, -0.035, 0), parent=ck)
    box("wc_m", (0.012, 0.008, 0.15), hm, parent=mp, loc=(0, 0, 0.065), outline=0)
    c.track(hp, mp)
    tbl = box("ttable", (1.2, 0.7, 0.05), mat("Wood", sets.WOOD, 0.6), loc=(0, 0.45, 0.55), bevel=0.015, outline=0.006)
    cup, tea, steam = food.teacup("cup", loc=(-0.05, 0.45, 0.575), s=1.3)
    c.track(*steam)
    bisc, _ = food.biscuits("bisc", loc=(0.22, 0.5, 0.575))
    bisc.scale = (0.7, 0.7, 0.7)
    th = props.Thermometer("cth", loc=(-0.4, 0.5, 0.575), h=0.4, scale=0.55)
    th.track(c.baker)
    bl = Blob("blob", loc=(0.0, 0.6, 0.575), s=0.1, hold=False)
    bl.track(c)
    a = c.actor("MC", pos=(0.42, 0.15, 0.0), rot=-35, P=pose("idle", hips=(0, 0, 0)), ex="E7")
    a.at(f0 + 24, ex=E("E7", mouth="smile", brow_rl=0.01), P="P3")
    a.funcs.append(lambda f: {"head_extra": (0, 0, 14 * math.sin((f - f0 - 26) * 0.5)) if f0 + 26 <= f < f0 + 40 else (0, 0, 0)})
    c.rig("L4", (0.2, 0.4, 0.9), (0.0, -1.8, 1.0), scale=0.8)
    cam = c.camera(50, 2.0)

    def upd(f):
        mins = mix(-20, 0, ease_out(prog(f, f0, f0 + 6)))
        mp.rotation_euler = (0, math.radians(mins * 6), 0)
        hp.rotation_euler = (0, math.radians(150), 0)
        for i, s in enumerate(steam):
            ph = ((f * 0.025) + i / len(steam)) % 1.0
            s.location = (0.02 * math.sin(f * 0.1 + i * 2), 0.0, 0.13 + ph * 0.3)
            k = math.sin(math.pi * ph)
            s.scale = (k * 1.2, k * 1.2, k * 1.6)
        th.set(f, 0.15 + 0.25 * math.sin(math.pi * prog(f, f0 + 8, f0 + 20)))
        bl.root.location = (-0.05, 0.62, 0.575 + 0.06 * ease_out(prog(f, f0 + 10, f0 + 16)))
        bl.wobble(f, 0.05)
        for arm in bl.arms:
            arm.rotation_euler = (0, math.radians(40 * math.sin(f * 0.6)), 0)
        t = ease_in_out(prog(f, f0 + 4, f0 + 16))
        aim = Vector((0.0, 0.97, 1.55)).lerp(Vector((0.22, 0.4, 0.85)), t)
        fd_clock = 1.55
        pos = Vector((0.05, -0.6, 1.5)).lerp(Vector((0.1, -1.0, 1.05)), t)
        fd = mix((Vector((0, 0.97, 1.55)) - pos).length, (Vector((0, 0.45, 0.7)) - pos).length, t)
        cam.set(tuple(pos), tuple(aim), lens=mix(70, 40, t), focus=fd, fstop=2.0)
    c.on(upd)


# --------------------------------------------------------------------------- 6.3 too sweet now!


@shot("6.3", S("6.3")["start"], S("6.3")["end"])
def s63(c):
    f_be = W("6.3", "বেশি")
    K = sets2.kitchen()
    a = c.actor("MC", pos=(-0.2, -0.6, 0), rot=-10, P="eat", ex="E8")
    a.at(c.f0 + 10, P="eat", ex=E("E8", lid=0.3))
    a.at(f_be - 3, P="eat", ex=E("E7", lid=0.4))
    a.at(f_be, ex=E("E3", pupil=0.9, mouth="zigzag", lid=0.0), pop=True, P=pose("idle", sh=(0, -60, 0), el=(0, 40, 0)))
    a.at(f_be + 12, ex=E("E3", pupil=0.9, mouth="zigzag", lid=0.0))
    a.at(c.f1, ex=E("E6", mouth="wavy", brow_a=10))
    rosh = sets2.roshogolla("bite", 0.05)
    drip = drop_mesh("sdrip", 0.012, mat("Syrup", "#F2B04A", 0.05, coat=1.0), outline=0, rot=(180, 0, 0))
    c.track(rosh, drip)
    stars = props.Burst("pstars", 20, "star", ["#E8436F", "#FF8FB8"], 0.04, speed=0.06, gravity=0.0002, life=22, seed=3)
    stars.track(c.baker)
    bub = empty("bubble")
    box("bub_b", (0.62, 0.05, 0.24), mat("BubbleW", "#FFFFFF", 0.3), parent=bub, bevel=0.1, outline=0.006)
    cone("bub_tail", 0.06, 0.0, 0.12, mat("BubbleW", "#FFFFFF", 0.3), parent=bub, loc=(-0.2, 0, -0.15), rot=(0, 160, 0),
         outline=0.005, seg=3)
    text3d("bub_t", "উফ! অনেক মিষ্টি!", size=0.065, depth=0.012, material=mat("BubT", "#E8436F", 0.3), parent=bub,
           loc=(0, -0.03, 0.0), outline=0)
    c.track(bub)
    gauge = props.Thermometer("sweet", loc=(-0.72, -0.55, 0.0), h=0.6, scale=0.9)
    gauge.track(c.baker)
    over = props.Burst("over", 16, "star", "#E8436F", 0.03, speed=0.05, gravity=0.0006, life=20, seed=5)
    over.track(c.baker)
    c.rig("L4", (-0.2, -0.6, 0.9), (0.0, -1.9, 1.0), scale=0.8)
    cam = c.camera(50, 2.8)

    def upd(f):
        bpy.context.view_layer.update()
        hand = a.mc.arms["R"]["hand"].matrix_world.translation
        mouth = a.mc.mouth_p.matrix_world.translation
        rosh.location = hand + Vector((0.0, -0.05, -0.02))
        rs = 1.0 if f < f_be - 1 else 0.0
        rosh.scale = (rs, rs, rs)
        slow = prog(f, c.f0 + 4, c.f0 + 4 + 16 * 2)
        drip.location = rosh.location + Vector((0, 0, -0.05 - 0.12 * slow))
        ds = 1.0 if c.f0 + 4 <= f < f_be else 0.0
        drip.scale = (ds, ds, ds * (1 + slow))
        head = a.mc.head_c.matrix_world.translation
        stars.center = head
        stars.set(f, f_be)
        bs = appear(f, f_be + 3, 8)
        bub.location = head + Vector((0.35, -0.1, 0.32))
        bub.scale = (bs, bs, bs)
        bub.rotation_euler = (0, 0, math.radians(-10))
        gauge.set(f, min(1.0, mix(0.3, 1.0, ease_out(prog(f, f_be, f_be + 6)))), flash=1.0 if f > f_be + 4 else 0)
        over.center = Vector((-0.72, -0.55, 0.72))
        over.set(f, f_be + 5)
        lens = snap_lens(f, f_be, 45, 60)
        sh = cam_shake(f, [f_be], 0.8, 10)
        cam.set((0.1, -1.8, 1.0), (-0.12, -0.6, 0.92), lens=lens, fstop=2.8, shake=sh)
    c.on(upd)


# --------------------------------------------------------------------------- 6.4 park jog


@shot("6.4", S("6.4")["start"], S("6.4")["end"])
def s64(c):
    f_mon = W("6.4", "মন")
    sets2.park()
    a = c.actor("MC", pos=(0.0, 0, 0), rot=180, P="idle", ex="E8")
    a.walk(c.f0 - 40, c.f1 + 40, cycles=1 / 16, jog=True)
    a.pos_ease = lambda t: t
    y0, y1 = 0.0, 3.4

    def xp(y):
        return 1.2 * math.sin(((y + 3) / 30) * 3.0)
    a.at(c.f0 - 2, pos=(xp(y0), y0, 0))
    a.at(c.f1 + 2, pos=(xp(y1), y1, 0))
    bt = props.Battery("pbatt", scale=0.3, color="#3DBE6B")
    bt.track(c.baker)
    heart = props.heart_mesh("pheart", 0.14, "#E8436F", face=True)
    c.track(heart)
    c.rig("L4", (0, 1.5, 0.8), (2.0, 0.0, 1.0), scale=1.0)
    stage.sun("sunl", (3, -4, 6), "#FFF2D6", 2.5)
    fg = [sphere("fgbush%d" % i, 0.2, mat("Canopy2", "#36A85E", 0.6), loc=(1.0, -0.8 + i * 1.3, 0.12),
                 scale=(1, 1.4, 0.8), outline=0.006) for i in range(5)]
    cam = c.camera(35, 4.0)

    def upd(f):
        t = prog(f, c.f0 - 2, c.f1 + 2)
        y = mix(y0, y1, t)
        x = xp(y)
        bt.root.location = (x, y, 1.35 + 0.04 * math.sin(f * 0.4))
        bt.root.rotation_euler = (0, 0, math.radians(90))
        bt.set(f, 5.0, color="#3DBE6B")
        hs = appear(f, f_mon - 2, 8)
        heart.location = (x + 0.25, y, 1.32 + 0.04 * math.sin(f * 0.4 + 1))
        heart.rotation_euler = (0, 0, math.radians(90))
        heart.scale = (hs, hs, hs)
        rise = ease_in_out(prog(f, f_mon, c.f1))
        cam.set((x + 1.35, y - 0.9, mix(0.85, 1.35, rise)), (x, y + 0.3 + 0.6 * rise, mix(0.8, 0.95, rise)), lens=35)
    c.on(upd)


# --------------------------------------------------------------------------- 6.5 three gauges to green


class Gauge:
    def __init__(self, name, loc, icon):
        self.root = empty(name, loc)
        cyl(name + "_body", 0.32, 0.12, mat("GaugeBody", "#F4F4F8", 0.3, coat=0.6), parent=self.root, rot=(90, 0, 0),
            outline=0.006, seg=48)
        torus(name + "_bezel", 0.32, 0.035, mat("Bezel", "#C9A24A", 0.2, metal=0.9), parent=self.root, rot=(90, 0, 0),
              loc=(0, -0.06, 0), outline=0.004, seg=48)
        for i, (a0, a1, col) in enumerate(((120, 180, "#E23B3B"), (60, 120, "#FFD23F"), (0, 60, "#3DBE6B"))):
            torus(name + "_z%d" % i, 0.24, 0.035, mat("Zone_" + col, col, 0.4, emit=col, strength=0.5),
                  parent=self.root, arc=(a0, a1), rot=(90, 0, 0), loc=(0, -0.065, -0.05), outline=0, scale=(1, 1, 0.4))
        self.needle = empty(name + "_needle", (0, -0.075, -0.05), parent=self.root)
        box(name + "_nd", (0.02, 0.008, 0.22), mat("Needle", "#2A2E3A", 0.3), parent=self.needle, loc=(0, 0, 0.1),
            outline=0.002)
        sphere(name + "_nc", 0.03, mat("Needle", "#2A2E3A", 0.3), parent=self.needle, outline=0.002)
        self.glow = glow_disc(name + "_glow", 0.55, "#3DBE6B", 1.4, parent=self.root, loc=(0, 0.08, 0), rot=(90, 0, 0))
        ic = empty(name + "_icon", (-0.48, -0.02, 0), parent=self.root)
        red = mat("BloodRed", "#E23B3B", 0.15, coat=1.0)
        if icon == "drop":
            drop_mesh(name + "_drop", 0.07, red, parent=ic, outline=0.004)
        elif icon == "heart":
            props.heart_mesh(name + "_heart", 0.14, "#E8436F", parent=ic)
            drop_mesh(name + "_hd", 0.03, mat("FatYellow", "#FFD23F", 0.2, coat=1.0), parent=ic, loc=(0.06, -0.06, -0.05),
                      outline=0.002)
        else:
            box(name + "_cuff", (0.16, 0.06, 0.1), mat("Cuff2", "#46C8E8", 0.4), parent=ic, bevel=0.02, outline=0.004)
            tube_path(name + "_tube", [(0.08, 0, 0), (0.12, 0, -0.06), (0.1, 0, -0.12)], r=0.01,
                      material=mat("Tube", "#2A2E3A", 0.4), outline=0).parent = ic
            sphere(name + "_bulb", 0.035, mat("BulbR", "#E23B3B", 0.3), parent=ic, loc=(0.1, 0, -0.15), outline=0.003,
                   scale=(1, 1, 1.4))

    def set(self, f, start, hold=None):
        t = prog(f, start, start + 14)
        ang = mix(60, -55, ease_out(t))
        if t >= 1:
            ang += 8 * math.sin((f - start - 14) * 0.9) * math.exp(-(f - start - 14) / 6)
        self.needle.rotation_euler = (0, math.radians(ang), 0)


@shot("6.5", S("6.5")["start"], S("6.5")["end"])
def s65(c):
    fg = [W("6.5", "ব্লাড"), W("6.5", "কোলেস্টেরল"), W("6.5", "প্রেশারও")]
    f_all = W("6.5", "ভালোর")
    stage.world("#141C42", 0.45)
    sets.studio(spot_col="#1F5A3A", spot_pos=(0, 3, 1.3), spot_size=3.0)
    gauges = [Gauge("g%d" % i, (0.1, 0, 1.75 - i * 0.78), ic) for i, ic in enumerate(("drop", "heart", "cuff"))]
    for g in gauges:
        c.track(g.root, g.needle, g.glow)
    arrow = props.arrow("bigup", "#3DBE6B", 1.2, 0.07, glow=1.5)
    c.track(arrow)
    a = c.actor("MC", pos=(0.72, -0.35, -1.2), rot=-15, P="P8", ex="E9")
    a.at(f_all + 2, pos=(0.72, -0.35, -1.2))
    a.at(f_all + 10, pos=(0.72, -0.35, 0.0), pop=True)
    sp = props.Burst("gsp", 20, "gstar", size=0.04, center=(0.72, -0.35, 1.0), speed=0.05, gravity=0.0003, life=20)
    sp.track(c.baker)
    rig = c.rig("L7", (0.1, 0, 1.0), (0, -3, 1.2), rim="#3DBE6B", scale=1.3)
    cam = c.camera(50, 4.0)

    def upd(f):
        for i, (g, st) in enumerate(zip(gauges, fg)):
            k = appear(f, st - 4, 8)
            g.root.scale = (k, k, k)
            g.root.location = (0.1, 0, 1.75 - i * 0.78 + 0.3 * (1 - k))
            g.set(f, st + 2)
            gl = 0.001 + (1.0 if f >= f_all + 2 else 0.35 * prog(f, st + 10, st + 16))
            g.glow.scale = (0.55 * gl, 0.55 * gl, 0.55 * gl)
        t = ease_in_out(prog(f, f_all - 2, f_all + 14))
        at = prog(f, f_all + 2, f_all + 16)
        arrow.location = (mix(-1.2, 1.3, at), -0.5, mix(0.1, 2.2, at))
        arrow.rotation_euler = (0, math.radians(45), 0)
        s = 1.0 if 0 < at < 1 else 0.0
        arrow.scale = (s, s, s)
        sp.set(f, f_all + 10)
        if f < f_all:
            idx = 0
            for i, st in enumerate(fg):
                if f >= st - 6:
                    idx = i
            aim = Vector((0.0, 0, 1.75 - idx * 0.78))
            prev = Vector((0.0, 0, 1.75 - max(0, idx - 1) * 0.78))
            tt = ease_out(prog(f, fg[idx] - 6, fg[idx]))
            aim = prev.lerp(aim, tt)
            cam.set((-0.05, -2.2, aim.z + 0.05), tuple(aim - Vector((0.12, 0, 0))), lens=50)
        else:
            aim = Vector((0.0, 0, 1.75 - 2 * 0.78)).lerp(Vector((0.3, 0, 1.0)), t)
            cam.set((0.15, mix(-1.9, -3.9, t), aim.z + 0.1), tuple(aim), lens=mix(50, 40, t))
        rig.pulse(f, [(f_all + 2, "green")])
    c.on(upd)
