"""Act 1 - Hook (scenes 1.1-1.3)."""

import math

import bpy
from mathutils import Vector

from ..lib import core, stage, sets, props
from ..lib.core import (mat, emit_mat, glow_disc, sphere, torus, box, cyl, empty, ease_in_out, ease_out, ease_in,
                        prog, clamp, mix, hexc)
from ..lib.mc import pose, blend_pose
from .base import shot, S, W, path, snap_lens, drop, appear, cam_shake, vlerp, sq_land

# --------------------------------------------------------------------------- 1.1 macro cube -> no sign


@shot("1.1", S("1.1")["start"], S("1.1")["end"])
def s11(c):
    f_pull = 9
    f_sugar = W("1.1", "চিনি")
    f_no = W("1.1", "একদম")
    f_land = f_no + 6
    H = sets.bedroom("night")
    a = c.actor("MC", pos=sets.SIT, P="P1", ex="E2")
    mc = a.mc
    hand = mc.arms["R"]["hand"]
    cube = props.sugar_cube("cube", 0.045)
    eat = pose("eat", shR=(-58, 0, 40), elR=(-112, 0, 0))
    a.at(0, P=eat, ex="E2", look=(0, 0))
    a.at(f_pull + 14, look=(0, 0))
    a.at(f_sugar, look=(0, 0), ex="E2")
    a.at(f_sugar + 4, look=(14, -14))  # eyes cross toward the cube (both look down-inward handled below)
    a.at(f_no - 2, P=eat, ex="E2", look=(14, -14), head_extra=(0, 0, 0))
    a.at(f_land, P=eat, ex="E3", pop=True, look=(0, 0), head_extra=(-14, 0, 0))
    a.at(f_land + 10, P=pose("P1", shR=(-20, 10, 0), shL=(-20, -10, 0)), head_extra=(-8, 0, 0))
    a.at(c.f1, head_extra=(-6, 0, 0))

    def cross(f):
        # eyes cross: left eye looks right, right eye looks left
        if f_sugar + 2 <= f < f_land:
            k = clamp((f - f_sugar - 2) / 5)
            for s, sx in (("L", -1), ("R", 1)):
                e = mc.eyes[s]["look"]
            return {"look": (0, -12 * k)}
        return {}
    a.funcs.append(cross)

    # no-sign + shatter
    ns = props.no_sign("nosign", 0.11)
    c.track(ns)
    pieces = props.Burst("bits", 6, "cube", size=0.02, center=(0, 0, 0), speed=0.03, gravity=0.0018, life=40, seed=4)
    dust = props.Burst("dust", 22, "dust", "#FFFFFF", size=0.008, center=(0, 0, 0), speed=0.03, gravity=0.0002,
                       life=26, seed=7)
    pieces.track(c.baker)
    dust.track(c.baker)
    c.track(cube)
    cam = c.camera(100, 2.8)
    rig = c.rig("L1", (0.35, 0.42, 0.95), (0.6, -1.4, 1.05))
    pink = stage.area("pinkrim", (0.2, 0.9, 1.25), (0.3, 0.3, 0.9), "#E8436F", 40, size=0.4, dist=3)
    c.baker.track(pink.data, "energy")
    st = {}

    def upd(f):
        bpy.context.view_layer.update()
        if f < f_land or "cp" not in st:
            mit = mc.arms["R"]["mit"].matrix_world.translation
            st["cp"] = mit + Vector((0.018, -0.062, 0.03))
        cp = st["cp"]
        cube.location = cp
        head = mc.head_c.matrix_world.translation.copy()
        d = Vector((0.16, -1.0, 0.08)).normalized()
        # camera: macro on cube, pull back + widen, then snap in on face+cube
        t = ease_out(prog(f, f_pull, f_pull + 14))
        lens = mix(100, 35, t)
        dist = mix(0.42, 1.62, t)
        aim = cp.lerp(head.lerp(cp, 0.35), ease_in_out(prog(f, f_pull + 6, f_pull + 20)))
        lens = snap_lens(f, f_sugar, lens if f < f_sugar else 35, 60) if f >= f_sugar else lens
        pos = aim + d * dist + Vector((0, 0, 0.02 * math.sin(f / 40)))
        if f >= f_sugar:
            pos = pos + d * (-0.08 * ease_in_out(prog(f, f_sugar, c.f1)))
        focus_t = ease_in_out(prog(f, f_pull + 14, f_pull + 24))
        fd = mix((cp - pos).length, (head - pos).length, focus_t)
        if f >= f_sugar:
            fd = (head.lerp(cp, 0.3) - pos).length
        sh = cam_shake(f, [f_land], 0.6, 8)
        cam.set(tuple(pos), tuple(aim), lens=lens, focus=fd, fstop=2.8 if f < f_pull + 14 else 4.0, shake=sh)
        cube.scale = (1, 1, 1) if f < f_land else (0, 0, 0)
        cube.rotation_euler = (0.3, 0.5 + f * 0.012, 0.2)
        # no sign drop
        top = cp + Vector((0, -0.07, 0.9))
        rest = cp + Vector((0, -0.07, 0.0))
        p = drop(f, f_no, top, rest, dur=14)
        ns.location = p if f >= f_no else top + Vector((0, 0, 2))
        s = 1.0 if f >= f_no else 0.0
        ns.scale = (s, s, s)
        ns.rotation_euler = (math.radians(90 - 90), 0, 0)
        pieces.center = cp
        dust.center = cp
        pieces.set(f, f_land)
        dust.set(f, f_land)
        rig.pulse(f, [(f_land, "red")])
        pk = 40 * (1 + 1.5 * max(0, math.sin(math.pi * prog(f, f_sugar, f_sugar + 8))) +
                   1.5 * max(0, math.sin(math.pi * prog(f, f_sugar + 10, f_sugar + 18))))
        pink.data.energy = pk if f < f_land else 10
    c.on(upd)


# --------------------------------------------------------------------------- 1.2 calendar riffle + transformation


@shot("1.2a", S("1.2")["start"], W("1.2", "আপনার") - 1)
def s12a(c):
    f0 = c.f0
    f_tin = W("1.2", "তিন")
    stage.world("#141C42", 0.5)
    sets.studio(spot_col="#3A4FA0")
    nums = ["১", "২", "৩", "৪", "৫", "৬", "৭", "৮", "৯", "১০", "১১", "১২", "১৩", "১৪"]
    cal = props.Calendar("cal", texts=nums + ["৩ মাস"], loc=(0, 0, 1.2), w=0.9, h=1.0)
    n = len(cal.pages)
    cal.track(c.baker)
    c.track(cal.root)
    cam = c.camera(50, 4.0)
    c.rig("L7", (0, 0, 1.2), (0, -3, 1.2))
    burst = props.Burst("gold", 18, "gstar", size=0.05, center=(0, -0.1, 1.2), speed=0.05, gravity=0.0004, life=22)
    burst.track(c.baker)

    def upd(f):
        # front-most page is index n-1? hinge y offsets: higher index = closer to camera
        for idx in range(n - 1):  # index 0 is the front page; the last page ("৩ মাস") stays
            cal.tear(f, idx, f0 + 2 + idx * ((f_tin - f0 - 12) / (n - 1)), dur=12)
        cal.tear(f, n - 1, 10 ** 6)
        cal.root.rotation_euler = (0, 0, math.radians(4 * math.sin(f / 15)))
        lens = snap_lens(f, f_tin, 42, 52)
        z = 1.2 + 0.02 * math.sin(f / 20)
        cam.set((0.05, -2.6 + 0.2 * prog(f, f0, c.f1), z + 0.05), (0, 0, z - 0.02), lens=lens)
        burst.set(f, f_tin)
    c.on(upd)


@shot("1.2b", W("1.2", "আপনার"), S("1.2")["end"])
def s12b(c):
    f_bod = W("1.2", "বদলে")
    stage.world("#141C42", 0.4)
    st = sets.studio(spot_col="#2A3A80", spot_pos=(0, 3, 1.4))
    sets.pedestal("ped", (0, 0, 0), r=0.5, h=0.2, glow="#46C8E8")
    a = c.actor("MC", pos=(0, 0, 0.2), P="P4", ex="E5")
    a.at(f_bod + 4, P="P4", ex="E5")
    a.at(f_bod + 12, P="P3", ex="E8", pop=True)
    a.at(c.f1, P="P3")
    cam = c.camera(35, 4.0)
    # half/half lighting
    cool = stage.area("cool", (-2.2, -1.5, 2.2), (0, 0, 0.6), "#3A4A7A", 120, size=1.5)
    warm = stage.area("warm", (2.2, -1.5, 2.2), (0, 0, 0.6), "#F7C948", 260, size=1.5)
    rim = stage.area("rim", (0.6, 2.2, 2.2), (0, 0, 0.8), "#8FD3FF", 160, size=1.0)
    for l in (cool, warm, rim):
        c.baker.track(l.data, "energy", "color")
    haze = glow_disc("haze", 0.7, "#E8436F", 1.2, loc=(0, 0.35, 0.75), rot=(90, 0, 0))
    c.track(haze)
    ring = torus("scan", 0.36, 0.012, emit_mat("ScanCyan", "#46C8E8", 10), loc=(0, 0, 1.4), outline=0)
    c.track(ring)
    sparks = props.Drift("gsp", 26, (-0.6, -0.4, 0.2), (0.6, 0.4, 1.5), "#F7C948", 0.025, "star", seed=5)
    sparks.track(c.baker)
    pinkd = props.Drift("pd", 20, (-0.5, -0.3, 0.2), (0.5, 0.3, 1.3), "#E8436F", 0.01, "dust", seed=9)
    pinkd.track(c.baker)

    def upd(f):
        t = prog(f, f_bod, f_bod + 14)
        az = mix(-20, 20, ease_in_out(prog(f, c.f0, c.f1)))
        pos = stage.orbit_pos((0, 0, 0.55), 2.1, az, 0.05 - 0.15)
        cam.set(pos, (0, 0, 0.62), lens=35)
        ring.location = (0, 0, mix(1.35, 0.15, t))
        rs = 1.0 if 0 < t < 1 else 0.0
        ring.scale = (rs, rs, rs)
        g = ease_in_out(t)
        cool.data.color = Vector(hexc("#3A4A7A")[:3]).lerp(Vector(hexc("#F7C948")[:3]), g)
        cool.data.energy = mix(120, 200, g)
        warm.data.energy = mix(260, 320, g)
        rim.data.color = Vector(hexc("#8FD3FF")[:3]).lerp(Vector(hexc("#F7C948")[:3]), g)
        hz = 1 - g
        haze.scale = (0.7 * hz + 0.001, 0.7 * hz + 0.001, 0.7 * hz + 0.001)
        sparks.set(f, vis=g)
        pinkd.set(f, vis=1 - g)
    c.on(upd)


# --------------------------------------------------------------------------- 1.3 point + run, cube wipe


@shot("1.3", S("1.3")["start"], S("1.3")["end"])
def s13(c):
    f_ch = W("1.3", "চলুন")
    f_de = W("1.3", "দেখি")
    stage.world("#141C42", 0.4)
    sets.studio(spot_col="#B08A2A", spot_pos=(0, 3, 1.2), spot_size=2.0)
    a = c.actor("MC", pos=(0, 0, 0), P="P3", ex="E8")
    a.at(c.f0, P="P7", ex="E9")
    a.at(f_de - 1, P="P7", ex="E9", pos=(0, 0, 0), rot=0)
    a.at(f_de + 8, P="idle", ex="E8", rot=90, pos=(0.15, 0, 0))
    a.at(c.f1, rot=90, pos=(1.4, 0, 0))
    a.walk(f_de + 6, c.f1 + 2, cycles=1 / 12, jog=True, amp=1.2)
    cam = c.camera(24, 2.0)
    c.rig("L5", (0, 0, 0.7), (0, -1.2, 0.5))
    burst = props.Burst("gb", 20, "gstar", size=0.04, center=(0, 0.2, 0.95), speed=0.05, gravity=0.0003, life=20,
                        spread=(1, 0.3, 1))
    burst.track(c.baker)
    big = props.sugar_cube("bigcube", 0.5, sparkles=False)
    c.track(big)

    def upd(f):
        # low close camera, mitten near lens
        if f < f_de:
            pos = (0.12, -0.75 + 0.05 * prog(f, c.f0, f_de), 0.55)
            tgt = (0.0, 0.0, 0.85)
            cam.set(pos, tgt, lens=24, focus=0.85, fstop=2.0)
        else:
            t = ease_in_out(prog(f, f_de, f_de + 6))
            yaw_t = (mix(0.0, 1.2, ease_in(prog(f, f_de + 4, c.f1))), 0.0, 0.8)
            tgt = vlerp((0.0, 0.0, 0.85), yaw_t, t)
            cam.set((0.12, -0.75, 0.55), tgt, lens=24, focus=0.9, fstop=2.0)
        burst.set(f, f_ch)
        # giant tumbling cube sweeps across the lens at the end
        t = prog(f, c.f1 - 8, c.f1 + 1)
        big.location = (mix(-0.9, 0.9, t), -0.45, 0.6)
        big.rotation_euler = (f * 0.25, f * 0.18, f * 0.1)
        s = 1.0 if 0 < t < 1 else 0.0
        big.scale = (s, s, s)
    c.on(upd)
