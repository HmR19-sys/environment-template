"""Act 4 - Day 3, the hardest point (scenes 4.1-4.5)."""

import math
import random

import bpy
from mathutils import Vector

from ..lib import core, stage, sets, sets2, props, food
from ..lib.core import (mat, emit_mat, glow_disc, sphere, torus, box, cyl, cone, empty, text3d, latin_text3d,
                        ease_in_out, ease_out, ease_in, prog, clamp, mix, hexc, tube_path, drop_mesh)
from ..lib.mc import pose
from ..lib.actor import E
from .base import shot, S, W, path, snap_lens, drop, appear, cam_shake, vlerp, sq_land
from .common import stage_open
from .act2 import rail_set, rail_frame

F41_BED = W("4.1", "সবচেয়ে") - 2
EDGE = (sets.BED_X - 0.66, -0.25, 0.04)  # MC root sitting on the left edge of the bed, facing -X


def storm_bedroom(c, lightning=(), cloud=True, rain_on=True, brighten=None):
    H = sets.bedroom("storm")
    a = c.actor("MC", pos=EDGE, rot=-90, P="sit", ex="E5")
    rig = c.rig("L2", (EDGE[0], EDGE[1], 0.85), (-1.9, -1.3, 1.45), scale=0.9)
    flash = stage.area("lightning", (1.25, 2.4, 2.2), (0, 0, 0.8), "#DDE6FF", 0, size=3.0)
    c.baker.track(flash.data, "energy")
    out = dict(H=H, a=a, rig=rig, flash=flash)
    if cloud:
        cl = props.storm_cloud("cloud", 0.22)
        c.track(cl)
        drops = []
        dm = mat("RainDrop", "#BFE6FF", 0.05, coat=1.0, alpha=0.8)
        for i in range(8):
            d = drop_mesh("rd%d" % i, 0.012, dm, outline=0)
            drops.append(d)
            c.track(d)
        out.update(cloud=cl, drops=drops)
    if rain_on and "rain" in H:
        for o, sp, z in H["rain"]:
            c.track(o)

    def upd(f):
        e = 0.0
        for lf in lightning:
            if 0 <= f - lf < 2:
                e = 1600.0
        flash.data.energy = e
        if rain_on and "rain" in H:
            for o, sp, z in H["rain"]:
                o.location.z = 1.55 + 0.55 - ((z - 1.0 + f * sp) % 1.15)
        if cloud:
            bpy.context.view_layer.update()
            head = a.mc.head_c.matrix_world.translation
            cl = out["cloud"]
            cl.location = head + Vector((0, 0, 0.45 + 0.03 * math.sin(f * 0.15)))
            for i, d in enumerate(out["drops"]):
                ph = ((f * 0.07) + i / len(out["drops"])) % 1.0
                d.location = cl.location + Vector((0.12 * math.sin(i * 2.4), 0.1 * math.cos(i * 1.7), -0.05 - 0.4 * ph))
                k = (1 - ph) * (out.get("rain_k", lambda f: 1.0)(f))
                d.scale = (k, k, k)
                d.rotation_euler = (math.pi, 0, 0)
    c.on(upd)
    return out


# --------------------------------------------------------------------------- 4.1 calendar -> storm bedroom


@shot("4.1a", S("4.1")["start"], F41_BED - 1)
def s41a(c):
    stage_open(c, "দিন ১", "দিন ৩", 1, "#B02030", tear_at=c.f0 + 1)


@shot("4.1b", F41_BED, S("4.1")["end"])
def s41b(c):
    f_k = W("4.1", "কঠিন")
    st = storm_bedroom(c, lightning=(f_k, f_k + 5))
    a = st["a"]
    a.at(c.f0, P=pose("sit", hips=(10, 0, 0), neck=(6, 0, 0), sh=(-20, -4, 0)), ex="E5")
    a.at(f_k, ex="E5", pop=True)
    cam = c.camera(35, 4.0)

    def upd(f):
        lens = snap_lens(f, f_k, 35, 52)
        t = prog(f, c.f0, c.f1)
        cam.set((-1.8, mix(-1.35, -1.2, t), 1.2), (EDGE[0], EDGE[1], 0.8), lens=lens)
    c.on(upd)


# --------------------------------------------------------------------------- 4.2 four symptom dioramas

BOX_W, BOX_H, BOX_D = 1.3, 1.4, 1.0
BOXES = [(-0.67, 1.98), (0.67, 1.98), (-0.67, 0.55), (0.67, 0.55)]  # centres (x, floor z) TL, TR, BL, BR
BOX_COL = ["#3A2A5A", "#2A3A5A", "#5A2A3A", "#2A4A4A"]


def diorama(i, x, z):
    root = empty("box%d" % i, (x, 0, z))
    wm = mat("BoxWall%d" % i, BOX_COL[i], 0.85)
    fm = mat("BoxFloor%d" % i, "#2A2440", 0.85)
    box("bx_back%d" % i, (BOX_W, 0.04, BOX_H), wm, parent=root, loc=(0, BOX_D / 2, BOX_H / 2), outline=0)
    box("bx_floor%d" % i, (BOX_W, BOX_D, 0.04), fm, parent=root, loc=(0, 0, 0.0), outline=0.006)
    box("bx_top%d" % i, (BOX_W, BOX_D, 0.04), wm, parent=root, loc=(0, 0, BOX_H), outline=0.006)
    for sx in (-1, 1):
        box("bx_side%d_%d" % (i, sx), (0.04, BOX_D, BOX_H), wm, parent=root, loc=(sx * BOX_W / 2, 0, BOX_H / 2),
            outline=0.006)
    lt = stage.area("bx_light%d" % i, (x, -0.9, z + BOX_H + 0.2), (x, 0.1, z + 0.5), "#FFE6D0", 45, size=0.8, dist=2.5)
    return root


@shot("4.2", S("4.2")["start"], S("4.2")["end"])
def s42(c):
    fw = [W("4.2", "মাথাব্যথা"), W("4.2", "ক্লান্তি"), W("4.2", "খিটখিটে"), W("4.2", "মনোযোগে")]
    f_all = W("4.2", "হতে")
    stage.world("#141C42", 0.4)
    sets.studio(spot_col="#5A1A2A", spot_pos=(0, 3, 1.2), spot_size=3.0)
    roots = [diorama(i, x, z) for i, (x, z) in enumerate(BOXES)]
    for r in roots:
        c.track(r)
    actors = []
    seats = []
    # box 1: headache
    a1 = c.actor("M1", seed=1, pos=(BOXES[0][0], 0.05, BOXES[0][1] + 0.02), P="head_clutch", ex=E("E5", lid=1.0, mouth="zigzag"))
    bolts = []
    red = mat("Bolt", "#E23B3B", 0.2, emit="#FF3030", strength=4)
    for s in (-1, 1):
        pts = [(0, 0, 0), (0.06 * s, 0, 0.04), (0.03 * s, 0, 0.07), (0.1 * s, 0, 0.12)]
        b = tube_path("bolt%d" % s, pts, r=0.012, material=red, outline=0.003, res=1)
        bolts.append(b)
        c.track(b)
    # box 2: melting tiredness onto a pillow
    pil = box("bigpillow", (0.6, 0.4, 0.14), mat("Pillow", "#C9CDD6", 0.85), loc=(BOXES[1][0], 0.05, BOXES[1][1] + 0.09),
              bevel=0.06, outline=0.005)
    a2 = c.actor("M2", seed=2, pos=(BOXES[1][0], 0.05, BOXES[1][1] + 0.16), P="P4", ex="E5")
    b2 = props.Battery("b2", loc=(BOXES[1][0] + 0.38, -0.05, BOXES[1][1] + 0.55), scale=0.28)
    b2.track(c.baker)
    # box 3: irritable at a buzzing phone
    phone = box("phone", (0.12, 0.22, 0.02), mat("Phone", "#1A1A24", 0.3, emit="#7CC4FF", strength=0.4),
                loc=(BOXES[2][0] + 0.25, -0.05, BOXES[2][1] + 0.06), bevel=0.01, outline=0.004)
    c.track(phone)
    a3 = c.actor("M3", seed=3, pos=(BOXES[2][0] - 0.15, 0.05, BOXES[2][1] + 0.02), rot=-25, P="P3", ex="E6", anger=1.0)
    puffs = []
    sm = mat("SteamPuff", "#FFFFFF", 0.9, alpha=0.7, emit="#FFFFFF", strength=0.3)
    for i in range(6):
        p = sphere("puff%d" % i, 0.035, sm, outline=0, seg=12, rings=8)
        puffs.append(p)
        c.track(p)
    # box 4: concentration drifting away
    lap = empty("lap4", (BOXES[3][0] + 0.18, -0.1, BOXES[3][1] + 0.02))
    box("lap4_base", (0.3, 0.2, 0.02), mat("LapBody", "#5A6070", 0.35), parent=lap, loc=(0, 0, 0.01), outline=0.004)
    box("lap4_lid", (0.3, 0.015, 0.2), mat("LapBody", "#5A6070", 0.35), parent=lap, loc=(0, 0.1, 0.11), rot=(-10, 0, 0),
        outline=0.004)
    box("lap4_scr", (0.27, 0.004, 0.17), emit_mat("Screen", "#BFD8FF", 1.8), parent=lap, loc=(0, 0.09, 0.11),
        rot=(-10, 0, 0), outline=0)
    a4 = c.actor("M4", seed=4, pos=(BOXES[3][0] - 0.2, 0.0, BOXES[3][1] + 0.02), rot=30, P="P3", ex="E2")
    letters = []
    lm = mat("Letter", "#FFFFFF", 0.3, emit="#BFD8FF", strength=1.0)
    for i, ch in enumerate("ABCDEF"):
        o = latin_text3d("let%d" % i, ch, size=0.07, depth=0.015, material=lm, outline=0.002)
        letters.append(o)
        c.track(o)
    spirals = []
    for s in "LR":
        pts = [(0.02 * (k / 14) * math.cos(k * 0.9), 0, 0.02 * (k / 14) * math.sin(k * 0.9)) for k in range(15)]
        sp = tube_path("spiral" + s, pts, r=0.0018, material=mat("Spiral", "#FFFFFF", 0.3, emit="#FFFFFF", strength=1),
                       outline=0)
        sp.parent = a4.mc.eyes[s]["ec"]
        sp.location = (0, -0.05, 0)
        sp.rotation_euler = (0, 0, 0)
        spirals.append(sp)
        c.track(sp)
    th = props.Thermometer("th42", loc=(1.62, -0.1, 0.1), h=0.7, scale=1.0)
    th.track(c.baker)
    c.rig("L7", (0, 0, 1.1), (0, -3, 1.2), rim="#E23B3B", scale=1.3)
    cam = c.camera(50, 4.0)

    def box_center(i):
        x, z = BOXES[i]
        return Vector((x, 0.05, z + 0.62))

    def upd(f):
        # box 1: throbs on a heartbeat (3 throbs)
        thr = 0.0
        for k in range(3):
            d = f - (fw[0] + 2 + k * 8)
            if 0 <= d < 6:
                thr = math.sin(math.pi * d / 6)
        bpy.context.view_layer.update()
        hc = a1.mc.head_c.matrix_world.translation
        for s, b in zip((-1, 1), bolts):
            b.location = hc + Vector((s * 0.19, -0.03, 0.04))
            k = 0.4 + thr * 1.1 if f >= fw[0] else 0
            b.scale = (k, k, k)
        roots[0].location = (BOXES[0][0] + 0.012 * thr * math.sin(f * 3), 0, BOXES[0][1])
        # box 2: melt onto pillow
        mt = ease_in_out(prog(f, fw[1], fw[1] + 14))
        a2.mc.root.scale = (1 + 0.2 * mt, 1 + 0.2 * mt, 1 - 0.3 * mt)
        b2.set(f, 1.0, blink=True)
        # box 3: buzzing phone, ear steam
        buzz = math.sin(f * 3.0) * (1 if int(f / 6) % 2 == 0 else 0)
        phone.location = (BOXES[2][0] + 0.25 + 0.008 * buzz, -0.05, BOXES[2][1] + 0.06)
        phone.rotation_euler = (0, 0, 0.1 * buzz)
        hc3 = a3.mc.head_c.matrix_world.translation
        for i, p in enumerate(puffs):
            side = -1 if i % 2 else 1
            ph = ((f - fw[2]) * 0.06 + i / 6) % 1.0 if f >= fw[2] else 0
            p.location = hc3 + Vector((side * (0.19 + 0.12 * ph), 0, 0.02 + 0.08 * ph))
            k = (math.sin(math.pi * ph) * 1.4) if f >= fw[2] else 0
            p.scale = (k, k, k)
        # box 4: letters lift off the screen, pupils spin
        for i, l in enumerate(letters):
            ph = ((f - fw[3]) * 0.03 + i / 6) % 1.0 if f >= fw[3] - 20 else 0
            l.location = (BOXES[3][0] + 0.18 + 0.15 * math.sin(i * 2 + f * 0.05), -0.12 - 0.1 * ph,
                          BOXES[3][1] + 0.2 + 0.6 * ph)
            k = math.sin(math.pi * ph)
            l.scale = (k, k, k)
            l.rotation_euler = (math.radians(90), 0, f * 0.05 + i)
        for sp in spirals:
            sp.rotation_euler = (0, f * 0.3, 0)
            k = 1.0 if f >= fw[3] else 0.0
            sp.scale = (k, k, k)
        th.set(f, 0.85)
        # camera: close on each box, whip pan between, pull back at the end
        idx = 0
        for i, w in enumerate(fw):
            if f >= w - 2:
                idx = i
        if f < f_all:
            prev = box_center(max(0, idx - 1))
            cur = box_center(idx)
            t = ease_out(prog(f, fw[idx] - 3, fw[idx] + 3)) if idx > 0 else 1.0
            aim = prev.lerp(cur, t)
            pos = aim + Vector((0.05, -2.05, 0.1))
            cam.set(tuple(pos), tuple(aim), lens=50)
        else:
            t = ease_in_out(prog(f, f_all, f_all + 12))
            aim = box_center(3).lerp(Vector((0.2, 0, 1.35)), t)
            pos = aim + Vector((0.05, -mix(2.05, 5.6, t), 0.1))
            cam.set(tuple(pos), tuple(aim), lens=mix(50, 38, t))
    c.on(upd)


# --------------------------------------------------------------------------- 4.3 boxes wipe away, stamp


@shot("4.3", S("4.3")["start"], S("4.3")["end"])
def s43(c):
    f_sw = W("4.3", "স্বাভাবিক")
    st = storm_bedroom(c)
    a = st["a"]
    a.at(c.f0, P=pose("sit", hips=(14, 0, 0), neck=(12, 0, 0)), ex="E5")
    a.at(c.f0 + 14, P=pose("sit", hips=(-4, 0, 0), chest=(-6, 0, 0), neck=(-8, 0, 0)), ex="E5")
    a.at(c.f0 + 26, P="sit", ex="E7", pop=True)
    st["rain_k"] = lambda f: max(0.0, 1 - prog(f, c.f0 + 6, c.f0 + 16))
    panels = []
    for i, (dx, dz) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
        p = box("panel%d" % i, (0.62, 0.02, 0.62), mat("BoxWall%d" % i, BOX_COL[i], 0.85), outline=0.006)
        panels.append((p, dx, dz))
        c.track(p)
    badge = props.badge("badge", "স্বাভাবিক", "#3DBE6B", 0.26)
    ring = torus("dustring", 0.3, 0.02, mat("DustRing", "#E8E0D0", 0.9, alpha=0.6), outline=0)
    c.track(badge, ring)
    cam = c.camera(50, 4.0)
    cam_pos = Vector((-1.75, -1.0, 1.1))
    tgt = Vector((EDGE[0], EDGE[1], 0.8))
    fwd = (tgt - cam_pos).normalized()
    right = fwd.cross(Vector((0, 0, 1))).normalized()

    def upd(f):
        cl = st["cloud"]
        k = mix(1.0, 0.5, ease_in_out(prog(f, c.f0 + 4, c.f0 + 16)))
        cl.scale = (k, k, k)
        t = ease_in(prog(f, c.f0, c.f0 + 9))
        for p, dx, dz in panels:
            base = cam_pos + fwd * 0.35 + right * (0.08 * dx) + Vector((0, 0, 0.08 * dz))
            p.location = base + (right * dx * 0.9 + Vector((0, 0, dz * 0.9))) * t
            p.rotation_euler = (math.radians(90) - 0.0, 0, math.atan2(fwd.y, fwd.x) + math.pi / 2)
            p.rotation_euler = (0, 0, math.atan2(fwd.y, fwd.x) + math.pi / 2)
            s = 0.0 if t >= 1 else 0.22
            p.scale = (s, s, s)
        pos = cam_pos + fwd * (0.25 * ease_in_out(prog(f, c.f0, c.f1)))
        cam.set(tuple(pos), tuple(tgt), lens=50)
        # stamp
        stamp_pos = Vector((EDGE[0] - 0.42, EDGE[1] - 0.12, 0.62))
        badge.location = drop(f, f_sw - 5, stamp_pos + Vector((0, 0, 1.2)), stamp_pos, 10)
        s = 1.0 if f >= f_sw - 5 else 0.0
        badge.scale = (s, s, s)
        badge.rotation_euler = (0, 0, math.atan2(fwd.y, fwd.x) + math.pi / 2 + math.pi)
        rt = prog(f, f_sw - 1, f_sw + 12)
        ring.location = stamp_pos - Vector((0, 0, 0.27))
        rk = (0.5 + 2.0 * rt) if 0 < rt < 1 else 0
        ring.scale = (rk, rk, 1)
    c.on(upd)


# --------------------------------------------------------------------------- 4.4 the 3-tips clipboard


@shot("4.4", S("4.4")["start"], S("4.4")["end"])
def s44(c):
    f_pa = W("4.4", "পানি")
    f_kh = W("4.4", "খান")
    f_pr = W("4.4", "প্রতি")
    f_pro = W("4.4", "প্রোটিন")
    f_rk = W("4.4", "রাখুন")
    f_va = W("4.4", "ভালো")
    f_gh = W("4.4", "ঘুমান")
    stage.world("#141C42", 0.45)
    sets.studio(spot_col="#2A3A80", spot_pos=(0.3, 3, 1.3))
    cb = empty("clipboard", (0.32, 0.15, 0.0))
    box("cb_board", (1.05, 0.05, 1.5), mat("Clipboard", "#F7EFD9", 0.6), parent=cb, loc=(0, 0, 0.95), bevel=0.04,
        outline=0.008)
    box("cb_clip", (0.36, 0.08, 0.12), mat("Clip", "#E0B030", 0.25, metal=0.8), parent=cb, loc=(0, -0.01, 1.68),
        bevel=0.03, outline=0.005)
    text3d("cb_title", "সহজ করার ৩ উপায়", size=0.1, depth=0.015, material=mat("CbTitle", "#2A3670", 0.4),
           parent=cb, loc=(0, -0.035, 1.5), outline=0.002)
    rows_z = [1.18, 0.78, 0.38]
    ticks = []
    for i, z in enumerate(rows_z):
        box("cb_line%d" % i, (0.95, 0.01, 0.006), mat("CbLine", "#D8CBA8", 0.6), parent=cb, loc=(0, -0.03, z - 0.17),
            outline=0)
        tb = box("cb_box%d" % i, (0.13, 0.02, 0.13), mat("CbBox", "#FFFFFF", 0.4), parent=cb, loc=(-0.38, -0.035, z),
                 outline=0.004)
        box("cb_ledge%d" % i, (0.6, 0.12, 0.02), mat("Wood", sets.WOOD, 0.6), parent=cb, loc=(0.12, -0.08, z - 0.11),
            outline=0.004)
        tk = props.tick("cbtick%d" % i, "#3DBE6B", 0.17, parent=cb, loc=(-0.38, -0.06, z + 0.01))
        ticks.append(tk)
        c.track(tk)
    c.track(cb)
    glass, wl = food.water_glass("glass1", loc=(0.45, 0.07, rows_z[0] - 0.1))
    glass.parent = None
    meal = food.protein_plate("meal", loc=(0.45, 0.07, rows_z[1] - 0.1))
    meal.rotation_euler = (math.radians(-60), 0, 0)
    moon = empty("moontoy", (0.45, 0.07, rows_z[2] + 0.02))
    mm = mat("MoonToy", "#F6E7A8", 0.3, emit="#F6E7A8", strength=0.5)
    torus("mt_body", 0.08, 0.04, mm, parent=moon, arc=(60, 300), rot=(90, 0, 0), outline=0.004)
    torus("mt_eye", 0.012, 0.003, mat("FaceDark", "#2A1418", 0.5), parent=moon, arc=(200, 340), loc=(-0.06, -0.045, 0.02),
          rot=(90, 0, 0), outline=0)
    zs = [props.z_letter("mz%d" % i, 0.05) for i in range(3)]
    tags = []
    for i, (t, dx) in enumerate((("সকাল", -0.2), ("দুপুর", 0.05), ("রাত", 0.28))):
        tg = empty("tag%d" % i, (0.32 + dx + 0.0, 0.0, rows_z[1] + 0.17))
        box("tagb%d" % i, (0.22, 0.02, 0.08), mat("Tag", "#46C8E8", 0.3, coat=0.5), parent=tg, bevel=0.02, outline=0.003)
        text3d("tagt%d" % i, t, size=0.055, depth=0.01, material=mat("TagT", "#FFFFFF", 0.4), parent=tg,
               loc=(0, -0.016, 0.0), outline=0)
        tags.append(tg)
    for o in [glass, wl, meal, moon] + zs + tags:
        c.track(o)
    a = c.actor("MC", pos=(-0.55, -0.1, 0), rot=12, P=pose("P3"), ex="E7")
    point = pose("idle", shL=(0, -95, 10), elL=(0, 10, 0), hips=(0, 0, -6))
    a.at(c.f0 + 4, P=point, ex="E8", pop=True)
    a.at(f_kh - 2, P=point)
    a.at(f_kh + 2, P="drink", ex=E("E7", lid=0.6))
    a.at(f_pr - 2, P="drink")
    a.at(f_pr + 4, P=point, ex="E8")
    a.at(f_va + 2, P=point)
    a.at(f_gh, P=pose("P8", shR=(0, 150, 0)), ex="E9", pop=True)
    a.at(c.f1, P="P8")
    g2, wl2 = food.water_glass("glass2")
    c.track(g2, wl2)
    c.rig("L7", (0, 0, 0.9), (0, -3, 1.2), rim="#3DBE6B", scale=1.1)
    stage.area("mcfill", (-1.6, -1.6, 1.6), (-0.55, 0, 0.6), "#FFFFFF", 160, size=1.5)
    cam = c.camera(35, 4.0)

    def upd(f):
        cb.location = (0.32, 0.15, 0.04 * max(0, math.sin(math.pi * prog(f, f_gh + 2, f_gh + 12))))
        s = appear(f, f_pa - 3, 8)
        glass.scale = (s, s, s)
        glass.location = (0.45, 0.07, rows_z[0] - 0.1)
        s = appear(f, f_pro - 8, 8)
        meal.scale = (s, s, s)
        meal.location = (0.45, 0.07, rows_z[1] - 0.06)
        s = appear(f, f_va, 8)
        moon.scale = (s, s, s)
        moon.rotation_euler = (0, math.radians(10 * math.sin(f * 0.15)), 0)
        for i, z in enumerate(zs):
            ph = ((f - f_va) * 0.04 + i / 3) % 1.0 if f > f_va else 0
            z.location = (0.55 + 0.05 * i, 0.02, rows_z[2] + 0.1 + 0.25 * ph)
            k = math.sin(math.pi * ph)
            z.scale = (k, k, k)
            z.rotation_euler = (math.radians(90), 0, 0)
        for i, tg in enumerate(tags):
            k = appear(f, f_pro + 3 + i * 3, 6)
            tg.scale = (k, k, k)
        for i, (tk, tf) in enumerate(zip(ticks, (f_kh + 4, f_rk, f_gh + 2))):
            k = appear(f, tf, 6)
            tk.scale = (k, k, k)
        # second glass in his hand, water level drops while he drinks
        bpy.context.view_layer.update()
        hand = a.mc.arms["R"]["hand"].matrix_world.translation
        g2.location = hand + Vector((0.0, -0.04, -0.06))
        gs = 1.0 if f_kh - 3 <= f < f_pr + 2 else 0.0
        g2.scale = (gs, gs, gs)
        g2.rotation_euler = (math.radians(-35 * ease_in_out(prog(f, f_kh, f_kh + 6))), 0, 0)
        wl2.scale = (1, 1, mix(0.11, 0.02, prog(f, f_kh + 2, f_pr - 2)))
        wl.scale = (1, 1, 0.11)
        t = prog(f, c.f0, c.f1)
        lens = 35
        for zf in (f_pa, f_pro, f_va):
            if zf <= f < zf + 14:
                lens = snap_lens(f, zf, 35, 44, back_at=zf + 9)
        cam.set((-0.06, mix(-3.45, -3.15, t), 1.0), (-0.08, 0.1, 0.92), lens=lens)
    c.on(upd)


# --------------------------------------------------------------------------- 4.5 good news: banner, then surfing


@shot("4.5a", S("4.5")["start"], W("4.5", "ব্লাড") - 1)
def s45a(c):
    f_v = W("4.5", "ভালো")
    st = storm_bedroom(c, rain_on=False)
    a = st["a"]
    a.at(c.f0, P="sit", ex="E7")
    a.at(f_v + 8, P=pose("sit", shL=(0, -120, 0), shR=(0, 120, 0)), ex="E8", pop=True)
    st["rain_k"] = lambda f: 0.0
    puffs = []
    pm = mat("CloudWhite", "#FFFFFF", 0.9)
    for i in range(6):
        p = sphere("wp%d" % i, 0.06, pm, outline=0.003)
        puffs.append(p)
        c.track(p)
    cam = c.camera(35, 4.0)
    cam_pos = Vector((-1.85, -1.15, 1.25))
    tgt = Vector((EDGE[0], EDGE[1], 0.95))
    fwd = (tgt - cam_pos).normalized()
    right = fwd.cross(Vector((0, 0, 1))).normalized()
    upv = right.cross(fwd).normalized()
    banner = empty("banner")
    bm = mat("RibbonGold", "#F2C440", 0.25, metal=0.6, coat=0.6)
    rb = box("ribbon", (0.9, 0.02, 0.16), bm, parent=banner, bevel=0.01, outline=0.005)
    for sx in (-1, 1):
        box("ribbon_end%d" % sx, (0.14, 0.02, 0.14), mat("RibbonDark", "#C8962A", 0.3, metal=0.5), parent=banner,
            loc=(sx * 0.5, 0.02, -0.03), rot=(0, sx * 15, 0), outline=0.004)
    text3d("ribbon_txt", "ভালো খবর!", size=0.1, depth=0.012, material=mat("RibbonTxt", "#7A2030", 0.4), parent=banner,
           loc=(0, -0.016, 0.0), outline=0)
    c.track(banner)
    conf = props.Burst("conf", 24, "confetti", ["#F7C948", "#E8436F", "#46C8E8", "#3DBE6B"], 0.025,
                       center=(0, 0, 0), speed=0.03, gravity=0.0008, life=30, seed=5)
    conf.track(c.baker)
    rig = st["rig"]

    def upd(f):
        # cloud breaks into small white puffs that drift away
        cl = st["cloud"]
        brk = prog(f, f_v + 2, f_v + 6)
        k = 1.0 if brk < 1 else 0.0
        cl.scale = (k, k, k)
        for i, p in enumerate(puffs):
            t = prog(f, f_v + 4, f_v + 40)
            d = Vector((math.cos(i * 1.05), math.sin(i * 1.05) * 0.5, 0.4 + 0.2 * (i % 2)))
            p.location = cl.location + d * 0.9 * ease_out(t)
            s = (1 - t) * (1.0 if f >= f_v + 4 else 0.0)
            p.scale = (s, s, s)
        bpos = cam_pos + fwd * 1.9 + upv * 0.62
        banner.location = bpos
        banner.rotation_euler = (math.radians(-8), 0, math.atan2(fwd.y, fwd.x) - math.pi / 2)
        u = ease_out(prog(f, f_v - 2, f_v + 8))
        k = 0.75 if f >= f_v - 2 else 0.0
        banner.scale = (max(0.001, u) * k, k, k)
        conf.center = bpos
        conf.set(f, f_v + 4)
        rig.pulse(f, [(f_v, "gold")])
        rig.key.data.energy = rig.base["key"] * mix(1.0, 1.8, prog(f, f_v, f_v + 12))
        cam.set(tuple(cam_pos), tuple(tgt), lens=35)
    c.on(upd)


@shot("4.5b", W("4.5", "ব্লাড"), S("4.5")["end"])
def s45b(c):
    rail_set(c, mode="calm", sign=False)
    board = empty("surf")
    sphere("board", 1.0, props.stripe_mat("Surf", "#FFFFFF", "#46C8E8", 6, axis="X"), parent=board,
           scale=(0.38, 0.13, 0.025), loc=(0, 0, 0.02), outline=0.004 / 0.1)
    c.track(board)
    a = c.actor("MC", pos=(0, 0, 0.05), rot=90, P="surf", ex="E7")
    a.mc.root.parent = board
    a.at(c.f1, P=pose("surf", neck=(-8, 0, 6)), ex="E8")
    c.rig("L7", (1, 0, 1.0), (2.6, -1.8, 1.4), rim="#46C8E8", scale=1.4)
    spray = props.Drift("spray", 16, (-0.5, -0.16, 0.0), (-0.3, 0.16, 0.14), "#BFF4FF", 0.012, seed=8)
    for ob, *_ in spray.items:
        ob.parent = board
    spray.track(c.baker)
    cam = c.camera(35, 4.0)

    def upd(f):
        x = mix(-0.6, 1.8, prog(f, c.f0, c.f1))
        p, pitch = rail_frame(x, "calm")
        board.location = p + Vector((0, 0, 0.04))
        board.rotation_euler = (math.radians(6 * math.sin(f * 0.2)), -pitch, 0)
        az = mix(38, 58, ease_in_out(prog(f, c.f0, c.f1)))
        cp = stage.orbit_pos((x, 0, p.z + 0.5), 2.1, az, 0.2)
        cam.set(cp, (x + 0.1, 0, p.z + 0.5), lens=35)
        spray.set(f)
    c.on(upd)
