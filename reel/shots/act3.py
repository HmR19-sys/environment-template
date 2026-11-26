"""Act 3 - Day 1 (scenes 3.1-3.3)."""

import math

import bpy
from mathutils import Vector

from ..lib import core, stage, sets, sets2, props
from ..lib.core import (mat, emit_mat, glow_disc, sphere, torus, box, cyl, cone, empty, text3d, ease_in_out, ease_out,
                        ease_in, prog, clamp, mix, hexc)
from ..lib.mc import pose
from ..lib.actor import E
from .base import shot, S, W, path, snap_lens, drop, appear, cam_shake, vlerp, sq_land
from .common import stage_open, bedroom_shot
from .act2 import rail_set, rope_between

F31 = S("3.1")["start"]
F31_BED = F31 + 14
F31_RAIL = W("3.1", "রক্তের") + 6


@shot("3.1a", F31, F31_BED - 1)
def s31a(c):
    stage_open(c, "আজ", "দিন ১", 0, "#E23B3B", gauges=(0.6, 3), tear_at=c.f0 - 1)


@shot("3.1b", F31_BED, F31_RAIL - 1)
def s31b(c):
    H, a, rig = bedroom_shot(c, "day", "L4", dict(pos=sets.SIT, P="P1", ex="E7"))
    a.at(c.f0 + 2, P="P2", ex="E8", pop=True)
    a.at(c.f1, P="P2", ex="E8")
    cam = c.camera(35, 4.0)

    def upd(f):
        t = prog(f, c.f0, c.f1)
        cam.set((0.45, mix(-1.75, -1.55, t), 1.05), (0.35, 0.42, 1.0), lens=35)
    c.on(upd)


@shot("3.1c", F31_RAIL, S("3.1")["end"])
def s31c(c):
    rail_set(c, mode="transition", calm_from=2.4, sign=False)
    tk = props.tick("tick", "#3DBE6B", 0.35, loc=(5.2, -0.2, 1.55))
    c.track(tk)
    c.rig("L7", (3, 0, 1.0), (3, -4, 1.4), rim="#46C8E8", scale=1.6)
    cam = c.camera(24, 8)
    f_st = W("3.1", "স্থির")

    def upd(f):
        t = ease_in_out(prog(f, c.f0, c.f1 - 6))
        x = mix(-0.2, 4.4, t)
        cam.set((x, -3.2, 1.55), (x + 0.6, 0, 0.95), lens=24, fstop=8)
        s = appear(f, c.f1 - 16, 8)
        tk.scale = (s, s, s)
        tk.rotation_euler = (0, 0, math.radians(8 * math.sin(f * 0.2)))
    c.on(upd)


# --------------------------------------------------------------------------- 3.2 kitchen: the fridge calls


@shot("3.2a", S("3.2")["start"], W("3.2", "জোরালো") - 1)
def s32a(c):
    K = sets2.kitchen()
    f_mis = W("3.2", "মিষ্টির")
    fx, fy, _ = sets2.FRIDGE
    a = c.actor("MC", pos=(-1.1, -0.05, 0), rot=90, P="idle", ex="E7")
    a.walk(c.f0, f_mis + 2, cycles=1 / 24)
    a.at(c.f0, pos=(-1.1, -0.05, 0))
    a.at(f_mis + 2, pos=(-0.05, -0.05, 0), ex="E7")
    a.at(f_mis + 5, ex="E4", pop=True, rot=60, P=pose("idle", hips=(-6, 0, 0), sh=(-20, -30, 0)))
    a.at(c.f1, ex="E4", rot=55, drool=1.0)
    a.extra["pupil_wobble"] = [(0, 0.0), (f_mis + 5, 1.0)]
    a.extra["drool"] = [(0, 0.0), (f_mis + 8, 0.0), (f_mis + 14, 1.0)]
    cake, rosh = K["cake"], K["rosh"]
    arms = [bpy.data.objects[n] for n in cake["arms"]]
    rarm = [o for o in bpy.data.objects if o.name.startswith("roshc_arm") and o.type == "EMPTY"]
    c.track(K["hinge"], *arms, *rarm)
    c.baker.track(K["light"].data, "energy")
    hearts = props.Burst("hearts", 10, "heart", "#FF5A8F", 0.06, center=(fx - 0.1, fy - 0.3, 0.8), speed=0.025,
                         gravity=-0.0002, life=40, spread=(1.2, 0.6, 0.6), seed=3)
    hearts.track(c.baker)
    K["therm"].track(c.baker)
    c.rig("L4", (0, 0, 0.7), (0, -2.2, 0.7))
    cam = c.camera(24, 4.0)

    def upd(f):
        op = ease_out(prog(f, f_mis - 2, f_mis + 4))
        K["hinge"].rotation_euler = (0, 0, math.radians(118 * op))
        K["light"].data.energy = 300 * op
        for i, arm in enumerate(arms + rarm):
            arm.rotation_euler = (0, math.radians((60 + 40 * math.sin(f * 0.5 + i)) * (1 if i % 2 else -1) * op), 0)
        hearts.center = Vector((fx - 0.1, fy - 0.3, 0.8))
        hearts.set(f, f_mis + 3)
        K["therm"].set(f, mix(0.35, 0.6, prog(f, f_mis, c.f1)))
        if f < f_mis:
            x = mix(-1.2, -0.2, prog(f, c.f0, f_mis))
            cam.set((x - 0.1, -2.0, 0.6), (x + 0.15, 0, 0.6), lens=24)
        else:
            lens = snap_lens(f, f_mis + 4, 24, 40)
            cam.set((-0.75, -1.9, 0.65), (0.25, 0.1, 0.85), lens=lens, fstop=4.0)
    c.on(upd)


@shot("3.2b", W("3.2", "জোরালো"), S("3.2")["end"])
def s32b(c):
    K = sets2.kitchen()
    fx, fy, _ = sets2.FRIDGE
    K["hinge"].rotation_euler = (0, 0, math.radians(118))
    K["light"].data.energy = 300
    f0 = c.f0
    # horizontal rubber-stretch: hands on the door frame (left), feet pulled toward the fridge (right)
    a = c.actor("MC", pos=(-0.15, 0.0, 0.55), rot=0, P="grip", ex="E4", drool=1.0)
    grip = pose("idle", sh=(0, -172, 0), el=(0, 0, 0), neck=(-10, 0, 0))
    a.at(f0, P=grip, stretch=1.0, tilt=(0, -78), pos=(-0.55, 0.15, 0.55), ex="E4", pop=True)
    a.at(f0 + 8, stretch=1.32, pos=(-0.2, 0.15, 0.6))
    a.at(f0 + 12, stretch=1.24)
    a.at(c.f1, stretch=1.3, tilt=(0, -82), pos=(-0.18, 0.15, 0.62))
    a.extra["pupil_wobble"] = [(0, 1.0)]
    K["therm"].track(c.baker)
    rig = c.rig("L4", (-0.7, 0.1, 0.7), (-0.7, -2.4, 0.9), rim="#E8436F")
    cam = c.camera(18, 5.6)
    hearts = props.Drift("hd", 8, (fx - 0.6, -0.3, 0.4), (fx, 0.3, 1.4), "#FF5A8F", 0.02, "star", seed=6)
    hearts.track(c.baker)

    def upd(f):
        K["therm"].set(f, mix(0.6, 0.92, ease_out(prog(f, f0, f0 + 10))),
                       flash=max(0, math.sin(f * 0.9)) if f > f0 + 6 else 0)
        sh = cam_shake(f, [f0 + 2], 0.5, 8)
        cam.set((-0.55, -1.35, 0.72), (-0.5, 0.1, 0.72), lens=18, fstop=5.6, shake=sh)
        rig.pulse(f, [(f0, "pink")])
        hearts.set(f)
    c.on(upd)


# --------------------------------------------------------------------------- 3.3 two MCs: tired vs restless


@shot("3.3", S("3.3")["start"], S("3.3")["end"])
def s33(c):
    f_kl = W("3.3", "ক্লান্ত")
    f_os = W("3.3", "অস্থির")
    f_lag = W("3.3", "লাগতে")
    stage.world("#141C42", 0.45)
    sets.studio(spot_col="#2A3060", spot_pos=(0, 3, 1.2))
    sets.pedestal("pedL", (-0.62, 0, 0), r=0.42, h=0.18, color="#2A3A6A", glow="#46C8E8")
    sets.pedestal("pedR", (0.62, 0, 0), r=0.42, h=0.18, color="#4A2A5A", glow="#B07AE8")
    box("divider", (0.035, 0.035, 1.6), emit_mat("GoldBar", "#F7C948", 6), loc=(0, 0.1, 0.85), outline=0)
    A = c.actor("MCL", seed=2, pos=(-0.62, 0, 0.18), P="idle", ex="E5")
    B = c.actor("MCR", seed=5, pos=(0.62, 0, 0.18), P="idle", ex="E1")
    # tired: big yawn
    A.at(f_kl - 2, P="idle", ex="E5")
    A.at(f_kl + 4, P="yawn", ex=E("E5", mouth="oval", lid=0.85), mouth_open=1.6)
    A.at(f_kl + 16, P="yawn", mouth_open=1.6)
    A.at(f_kl + 22, P="P4", ex="E5", mouth_open=1.0)
    A.at(c.f1, P="P4")
    # restless: tapping foot, rubbing hands, darting pupils, sweat
    B.at(f_os - 2, P="rub", ex="E2", pop=True, sweat=0.0)
    B.at(f_os + 4, sweat=1.0)
    B.at(c.f1, P="rub", sweat=1.0)

    def restless(f):
        if f < f_os - 2:
            return {}
        k = 1.0
        tap = max(0, math.sin(f * 1.4)) * 18
        jit = 1.2 * math.sin(f * 2.3)
        P = pose("rub", hipL=(-tap, 0, 0), kneeL=(tap * 1.2, 0, 0), shL=(-45 + jit * 3, 0, -26 + 6 * math.sin(f * 1.1)),
                 shR=(-45 - jit * 3, 0, 26 - 6 * math.sin(f * 1.1)))
        return {"P": P, "look": (25 * math.sin(f * 0.7) * (1 if int(f / 7) % 2 else -1), 6 * math.sin(f * 0.5)),
                "head_extra": (0, 0, jit)}
    B.funcs.append(restless)
    batt = props.Battery("tb", loc=(-0.62, 0, 1.35), scale=0.3)
    batt.track(c.baker)
    spotL = stage.spot("spL", (-0.62, -1.2, 2.6), (-0.62, 0, 0.6), "#7C93FF", 500, angle=35, blend=0.4)
    spotR = stage.spot("spR", (0.62, -1.2, 2.6), (0.62, 0, 0.6), "#C08AFF", 500, angle=35, blend=0.4)
    for l in (spotL, spotR):
        c.baker.track(l.data, "energy")
    stage.area("fillc", (0, -2.5, 1.2), (0, 0, 0.6), "#FFFFFF", 40, size=2)
    cam = c.camera(35, 4.0)

    def upd(f):
        kL = 1.0 if f < f_os - 1 else (0.4 if f < f_lag else 1.0)
        kR = 0.4 if f < f_os - 1 else 1.0
        spotL.data.energy = 500 * kL
        spotR.data.energy = 500 * kR
        batt.set(f, mix(3, 2, ease_in_out(prog(f, f_kl + 6, f_kl + 14))))
        batt.root.location = (-0.62, 0, 1.38 + 0.02 * math.sin(f * 0.2))
        sb = appear(f, f_kl, 8) * (1.0 if f < f_os + 10 else max(0, 1 - (f - f_os - 10) / 6))
        batt.root.scale = (0.3 * sb, 0.3 * sb, 0.3 * sb)
        if f < f_os - 1:
            yaw = -10 * ease_out(prog(f, f_kl - 1, f_kl + 5))
        elif f < f_lag:
            yaw = mix(-10, 10, ease_out(prog(f, f_os - 1, f_os + 5)))
        else:
            yaw = mix(10, 0, ease_in_out(prog(f, f_lag, f_lag + 10)))
        a = math.radians(yaw)
        dist = mix(2.6, 2.2, ease_in_out(prog(f, f_lag, c.f1)))
        tgt = Vector((1.3 * math.sin(a), 0, 0.68))
        cam.set((0, -dist, 0.78), tuple(tgt), lens=35)
    c.on(upd)
