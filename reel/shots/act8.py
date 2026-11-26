"""Act 8 - Close and comment call (scenes 8.1-8.4). Golden hour, calm then one last pop."""

import math
import random

import bpy
from mathutils import Vector

from ..lib import core, stage, sets, sets2, props
from ..lib.core import (mat, emit_mat, glow_disc, sphere, hemi, torus, box, cyl, cone, empty, text3d, latin_text3d,
                        ease_in_out, ease_out, ease_in, prog, clamp, mix, hexc, tube_path, drop_mesh, prefetch_text)
from ..lib.mc import pose
from ..lib.actor import E
from .base import shot, S, W, path, snap_lens, drop, appear, cam_shake, vlerp, sq_land

SAND = "#F7C948"


def golden_studio():
    stage.world("#3A2E5A", 0.55)
    sets.studio(color="#2A2450", spot_col="#E8A040", spot_pos=(0, 3, 1.2), spot_size=4.0)


# --------------------------------------------------------------------------- 8.1 three hourglasses


class Hourglass:
    def __init__(self, name, loc, h=0.7):
        self.root = empty(name, loc)
        g = mat("HgGold", "#E0B030", 0.2, metal=0.85)
        glass = mat("HgGlass", "#F0F6FF", 0.03, alpha=0.18, coat=1.0)
        sand = mat("HgSand", SAND, 0.4, emit=SAND, strength=1.2)
        self.h = h
        for z in (0.03, h - 0.03):
            cyl(name + "_cap%d" % int(z * 100), 0.22, 0.06, g, parent=self.root, loc=(0, 0, z), bevel=0.015,
                outline=0.005)
        for i in range(3):
            a = math.radians(i * 120 + 30)
            cyl(name + "_post%d" % i, 0.015, h, g, parent=self.root, loc=(0.19 * math.cos(a), 0.19 * math.sin(a), h / 2),
                outline=0.003)
        cone(name + "_gt", 0.16, 0.02, h / 2 - 0.06, glass, parent=self.root, loc=(0, 0, h * 0.75 - 0.015),
             rot=(180, 0, 0), outline=0.003)
        cone(name + "_gb", 0.16, 0.02, h / 2 - 0.06, glass, parent=self.root, loc=(0, 0, h * 0.25 + 0.015), rot=(180, 0, 0),
             outline=0.003)
        bpy.data.objects[name + "_gb"].rotation_euler = (0, 0, 0)
        self.top = empty(name + "_topp", (0, 0, h / 2 + 0.01), parent=self.root)
        cone(name + "_st", 0.135, 0.02, 1.0, sand, parent=self.top, loc=(0, 0, 0.5), rot=(180, 0, 0), outline=0)
        self.bot = empty(name + "_botp", (0, 0, 0.065), parent=self.root)
        cone(name + "_sb", 0.14, 0.0, 1.0, sand, parent=self.bot, loc=(0, 0, 0.5), outline=0)
        self.stream = cyl(name + "_stream", 0.006, h / 2 - 0.08, emit_mat("HgStream", SAND, 3.0), parent=self.root,
                          loc=(0, 0, h / 4 + 0.04), outline=0)

    def set(self, f, level):
        lv = clamp(level)
        hh = self.h / 2 - 0.09
        self.top.scale = (0.4 + 0.6 * lv, 0.4 + 0.6 * lv, max(0.001, hh * lv))
        self.bot.scale = (1, 1, max(0.001, hh * 0.8 * (1 - lv)))
        s = 1.0 if 0.02 < lv < 0.99 else 0.0
        self.stream.scale = (s * (1 + 0.15 * math.sin(f * 1.3)), s, s)

    def track(self, c):
        c.track(self.top, self.bot, self.stream)


@shot("8.1", S("8.1")["start"], S("8.1")["end"])
def s81(c):
    f_ek = W("8.1", "একরকম")
    golden_studio()
    hgs = [Hourglass("hg%d" % i, (x, 0, 0.0)) for i, x in enumerate((-0.62, 0.0, 0.62))]
    for h in hgs:
        h.track(c)
    a = c.actor("MC", pos=(0.0, 0.42, -0.6), rot=0, P="idle", ex="E2")
    a.at(f_ek - 6, pos=(0.0, 0.42, -0.6))
    a.at(f_ek + 2, pos=(0.0, 0.42, 0.0), pop=True)
    a.funcs.append(lambda f: {"look": (30 * math.sin((f - f_ek) * 0.12), 4)} if f >= f_ek else {})
    rig = c.rig("L6", (0, 0, 0.6), (0, -2.5, 0.7))
    cam = c.camera(50, 2.8)
    rates = (1 / 30, 1 / 70, 1 / 160)

    def upd(f):
        for h, r in zip(hgs, rates):
            h.set(f, 0.95 - ((f - c.f0) * r) % 0.9)
        x = mix(-0.35, 0.25, ease_in_out(prog(f, c.f0, c.f1)))
        hg = Vector((0, 0, 0.4))
        bpy.context.view_layer.update()
        face = a.mc.head_c.matrix_world.translation
        pos = Vector((x, -1.8, 0.55))
        fd = mix((hg - pos).length, (face - pos).length, ease_in_out(prog(f, f_ek + 2, f_ek + 12)))
        cam.set(tuple(pos), (x * 0.6, 0, 0.5), lens=50, focus=fd, fstop=2.8)
    c.on(upd)


# --------------------------------------------------------------------------- 8.2 life-size journey runway

FLAGS = [(2.0, "দিন ৩", "#E23B3B"), (4.0, "সপ্তাহ ৪", "#3DBE6B"), (6.0, "মাস ৩", "#F7C948")]
SIGNS = ["৩ দিন = কঠিন", "১ মাস = অভ্যস্ত", "৩ মাস = বদলে যাওয়া"]


@shot("8.2", S("8.2")["start"], S("8.2")["end"])
def s82(c):
    fp = [W("8.2", "প্রথম"), W("8.2", "এক"), W("8.2", "তিন", 0)]
    third = [f for w, f in S("8.2")["words"] if w.startswith("তিন")][1]
    fp[2] = third
    prefetch_text(SIGNS + [t for _, t, _ in FLAGS])
    golden_studio()
    for nm in ("cyc", "cyc_spot"):
        bpy.data.objects[nm].location.y += 8.0
    plane = core.plane("floor_gold", 30, 30, mat("GoldFloor", "#6A4A3A", 0.6), loc=(0, 5, 0.001))
    L = 6.6
    glass = mat("JBGlass", "#DDEBFF", 0.05, alpha=0.25, coat=1.0)
    gold = mat("JBGold", "#E0B030", 0.25, metal=0.85)
    box("rw_glass", (0.6, L, 0.08), glass, loc=(0, L / 2 - 0.3, 0.04), bevel=0.03, outline=0.006)
    for s in (-1, 1):
        box("rw_rail%d" % s, (0.05, L, 0.1), gold, loc=(s * 0.32, L / 2 - 0.3, 0.05), outline=0.004)
    fill_p = empty("rw_fillp", (0, -0.3, 0.04))
    fm, fb = props.keyable_emit("rw_fill", "#E23B3B", 1.5, base="#E23B3B", rough=0.15)
    box("rw_fill", (0.5, 1.0, 0.06), fm, parent=fill_p, loc=(0, 0.5, 0), outline=0)
    c.track(fill_p)
    c.baker.track_input(fb.inputs["Base Color"])
    c.baker.track_input(fb.inputs["Emission Color"])
    signs = []
    for i, (y, lab, col) in enumerate(FLAGS):
        fl = empty("flag%d" % i, (0.55, y, 0))
        cyl("flag_post%d" % i, 0.03, 1.6, gold, parent=fl, loc=(0, 0, 0.8), outline=0.004)
        box("flag_cloth%d" % i, (0.03, 0.4, 0.26), mat("Flag_" + col, col, 0.4, emit=col, strength=0.4), parent=fl,
            loc=(0, -0.21, 1.45), outline=0.004)
        sg = empty("sign%d" % i, (-0.75, y, 1.0))
        box("sign_b%d" % i, (0.95, 0.05, 0.3), mat("SignBoard", "#F4F4F8", 0.35), parent=sg, bevel=0.04, outline=0.006)
        t = text3d("sign_t%d" % i, SIGNS[i], size=0.075, depth=0.012, material=mat("SignText", "#1A1A24", 0.4),
                   parent=sg, loc=(0.05, -0.035, 0), outline=0)
        if t["text_width"] > 0.75:
            k = 0.75 / t["text_width"]
            t.scale = (k, k, k)
        ic = empty("sign_ic%d" % i, (-0.42, -0.04, 0.0), parent=sg)
        if i == 0:
            props.storm_cloud("sic_cloud", 0.07).parent = ic
        elif i == 1:
            props.tick("sic_tick", "#3DBE6B", 0.1, parent=ic)
        else:
            props.trophy("sic_trophy", 0.12, parent=ic, loc=(0, 0, -0.06))
        signs.append(sg)
        c.track(sg)
    tro = props.trophy("bigtrophy", 0.5, loc=(0.75, L - 0.3, 0.1))
    rays = props.light_rays("trays", 12, 1.4, "#FFE7A0", 2.5, loc=(0.75, L, 0.9))
    c.track(tro, rays)
    a = c.actor("MC", pos=(0, -0.2, 0.08), rot=180, P="idle", ex="E7")
    a.pos_ease = lambda t: t
    stops = [(c.f0, -0.2), (fp[0] - 12, -0.2), (fp[0] + 6, 1.7), (fp[1] - 8, 1.7), (fp[1] + 8, 3.7), (fp[2] - 8, 3.7),
             (fp[2] + 8, 5.9)]
    for f, y in stops:
        a.at(f, pos=(0, y, 0.08))
    a.walk(fp[0] - 12, fp[0] + 6, cycles=1 / 18)
    a.walk(fp[1] - 8, fp[1] + 8, cycles=1 / 16)
    a.walk(fp[2] - 8, fp[2] + 8, cycles=1 / 14, jog=True)
    jump = fp[2] + 10
    a.at(jump, pos=(0, 5.9, 0.08), P=pose("P8"), ex="E9")
    a.at(jump + 6, pos=(0, 6.0, 0.55))
    a.at(jump + 12, pos=(0, 6.05, 0.08), rot=180, pop=True)
    a.at(jump + 26, rot=200, P="P3", ex="E9")
    a.at(c.f1, rot=200, P="P3")
    sp = props.Burst("tsp", 26, "gstar", size=0.05, center=(0, L, 1.0), speed=0.06, gravity=0.0004, life=26)
    sp.track(c.baker)
    rig = c.rig("L6", (0, 3, 0.6), (0, -2, 1.6), scale=1.6)
    cam = c.camera(24, 5.6)

    def upd(f):
        # fill under him: red -> green -> gold
        bpy.context.view_layer.update()
        y = a.mc.root.matrix_world.translation.y
        empty_t = ease_in_out(prog(f, c.f0, c.f0 + 10))
        fill_len = max(0.001, (y + 0.3) if f > fp[0] - 12 else (1 - empty_t) * 1.5)
        fill_p.scale = (1, fill_len, 1)
        col = "#E23B3B"
        if f > fp[1] - 2:
            col = "#3DBE6B"
        if f > fp[2] - 2:
            col = "#F7C948"
        fb.inputs["Base Color"].default_value = hexc(col)
        fb.inputs["Emission Color"].default_value = hexc(col)
        for i, sg in enumerate(signs):
            k = appear(f, fp[i] + 2, 8)
            sg.scale = (k, k, k)
            sg.rotation_euler = (0, 0, math.radians(15))
        tk = ease_out(prog(f, fp[2] + 4, fp[2] + 16))
        tro.location = (0.75, L - 0.3, mix(-0.6, 0.1, tk))
        rays.scale = (tk, tk, tk)
        rays.rotation_euler = (0, f * 0.02, 0)
        sp.set(f, jump + 12)
        if f < jump:
            cp = Vector((0.35, y - 1.9, 1.5))
            cam.set(tuple(cp), (0, y + 1.2, 0.5), lens=24, fstop=5.6)
        else:
            t = ease_in_out(prog(f, jump, jump + 34))
            ang = math.radians(mix(180, 300, t))
            ctr = Vector((0, 6.0, 0.6))
            cp = ctr + Vector((math.sin(ang) * 2.2, math.cos(ang) * 2.2, 0.75 - 0.3 * t))
            lens = snap_lens(f, jump + 26, 24, 32)
            cam.set(tuple(cp), tuple(ctr.lerp(Vector((0.4, 6.2, 0.6)), t)), lens=lens, fstop=5.6)
    c.on(upd)


# --------------------------------------------------------------------------- 8.3 today's page


@shot("8.3", S("8.3")["start"], S("8.3")["end"])
def s83(c):
    f_sh = W("8.3", "শুরু")
    H = sets.bedroom("golden")
    a = c.actor("MC", pos=(0.35, -1.0, 0), rot=0, P="P5", ex="E7")
    a.at(f_sh - 2, P="P5", ex="E7")
    a.at(f_sh + 4, ex="E2", pop=True, P=pose("P5", hips=(10, 0, 0), neck=(-4, 0, 6)))
    page = empty("page")
    box("pg_paper", (0.3, 0.01, 0.24), mat("Paper", "#FBF8F0", 0.75), parent=page, outline=0.004)
    box("pg_head", (0.3, 0.012, 0.05), mat("CalRed", "#C8283A", 0.3), parent=page, loc=(0, -0.002, 0.095), outline=0)
    for r in range(3):
        for k in range(4):
            box("pg_sq%d%d" % (r, k), (0.055, 0.004, 0.045), mat("PgSq", "#E8E0D0", 0.7), parent=page,
                loc=(-0.1 + k * 0.067, -0.007, 0.035 - r * 0.06), outline=0)
    text3d("pg_today", "আজ", size=0.03, depth=0.004, material=mat("PgToday", "#C8283A", 0.4), parent=page,
           loc=(0.034, -0.012, -0.025), outline=0)
    segs = []
    rm = mat("Marker", "#E23B3B", 0.3, emit="#E23B3B", strength=0.5)
    for i in range(14):
        a0 = i * 360 / 14
        s_ = torus("mk%d" % i, 0.038, 0.004, rm, parent=page, arc=(a0, a0 + 360 / 14 + 4), rot=(90, 0, 0),
                   loc=(0.034, -0.012, -0.025), scale=(1.1, 1, 0.8), outline=0)
        segs.append(s_)
        c.track(s_)
    q = latin_text3d("q", "?", size=0.16, depth=0.04, material=mat("QGold", "#F7C948", 0.2, metal=0.5, emit="#F7C948",
                                                                     strength=0.8), outline=0.004)
    c.track(page, q)
    c.rig("L6", (0.35, -1.0, 0.9), (0.35, -2.2, 1.0), scale=0.8)
    cam = c.camera(50, 2.8)

    def upd(f):
        bpy.context.view_layer.update()
        hl = a.mc.arms["L"]["hand"].matrix_world.translation
        hr = a.mc.arms["R"]["hand"].matrix_world.translation
        page.location = (hl + hr) / 2 + Vector((0, -0.06, 0.06))
        for i, s_ in enumerate(segs):
            on = 1.0 if f >= c.f0 + 4 + i * 0.9 else 0.0
            s_.scale = (1.1 * on, on, 0.8 * on)
        head = a.mc.head_c.matrix_world.translation
        qs = appear(f, f_sh + 6, 8)
        q.location = head + Vector((0.28, -0.05, 0.1 + 0.02 * math.sin(f * 0.3)))
        q.rotation_euler = (math.radians(90), 0, math.radians(-10))
        q.scale = (qs, qs, qs)
        t = ease_in_out(prog(f, c.f0, c.f1))
        cam.set((0.4, mix(-2.75, -2.5, t), 0.92), (0.35, -1.0, mix(0.72, 0.8, t)), lens=50, fstop=2.8)
    c.on(upd)


# --------------------------------------------------------------------------- 8.4 comment box: শুরু


@shot("8.4", S("8.4")["start"], S("8.4")["end"])
def s84(c):
    f_sh = W("8.4", '"শুরু"')
    H = sets.bedroom("golden")
    a = c.actor("MC", pos=(0.35, -0.75, 0), rot=0, P="P3", ex="E8")
    a.at(f_sh + 8, P="P3", ex="E8")
    a.at(f_sh + 12, P="P8", ex="E9", pop=True)
    cb = empty("cbox")
    box("cb_slab", (0.62, 0.06, 0.2), mat("CbWhite", "#FFFFFF", 0.15, coat=1.0), parent=cb, bevel=0.08, outline=0.006)
    cyl("cb_avatar", 0.07, 0.02, mat("Avatar", "#9AA0B0", 0.4), parent=cb, loc=(-0.23, -0.035, 0), rot=(90, 0, 0),
        outline=0.003)
    sphere("cb_avh", 0.025, mat("AvatarH", "#C8CCD8", 0.4), parent=cb, loc=(-0.23, -0.05, 0.015), outline=0)
    send = empty("cb_send", (0.24, -0.04, 0), parent=cb)
    cyl("cb_btn", 0.07, 0.03, mat("BtnGold", "#E0B030", 0.25, metal=0.8, emit="#F7C948", strength=0.3), parent=send,
        rot=(90, 0, 0), outline=0.003)
    cone("cb_arrow", 0.035, 0.0, 0.06, mat("CbWhite", "#FFFFFF", 0.2), parent=send, loc=(0.005, -0.02, 0),
         rot=(0, 90, 0), outline=0)
    clusters = ["শু", "রু"]
    letters = []
    gold = mat("WordGold", "#F7C948", 0.2, metal=0.4, emit="#F7C948", strength=0.8)
    for i, ch in enumerate(clusters):
        o = text3d("cb_l%d" % i, ch, size=0.13, depth=0.03, material=gold, parent=None, outline=0.003)
        letters.append(o)
        c.track(o)
    cursor = box("cb_cursor", (0.008, 0.01, 0.1), mat("Cursor", "#1A1A24", 0.4), outline=0)
    bubble = sphere("cb_bubble", 0.14, mat("GoldBubble", "#F7C948", 0.05, alpha=0.5, coat=1.0, emit="#F7C948", strength=1.5),
                    outline=0.004)
    c.track(cb, send, cursor, bubble)
    trail = props.Burst("trail", 24, "gstar", size=0.035, speed=0.03, gravity=-0.0003, life=20, seed=6)
    trail.track(c.baker)
    rig = c.rig("L6", (0.35, -0.8, 0.8), (0.35, -2.4, 0.9), scale=0.8)
    cam = c.camera(35, 4.0)
    f_send = f_sh + 9
    f_launch = f_send + 3

    def upd(f):
        rise = ease_out(prog(f, c.f0, c.f0 + 10))
        base = Vector((0.35, -1.25, mix(0.1, 0.55, rise)))
        cb.location = base
        typed_x = -0.2
        for i, o in enumerate(letters):
            ft = f_sh - 2 + i * 4
            k = 1.0 if f >= ft else 0.0
            z = drop(f, ft, 0.25, 0.0, 8)
            o.location = base + Vector((-0.1 + 0.12 * i, -0.06, z if f < f_launch else 0))
            o.scale = (k, k, k)
            if f >= ft:
                typed_x = -0.04 + 0.12 * i
            if f >= f_launch:
                o.scale = (0, 0, 0)
        blink = 1.0 if (int(f / 8) % 2 == 0 and f < f_launch) else 0.0
        cursor.location = base + Vector((typed_x + 0.02, -0.06, 0))
        cursor.scale = (blink * rise, blink * rise, blink * rise)
        pr = math.sin(math.pi * prog(f, f_send - 3, f_send + 3))
        pulse = 1 + 0.12 * math.sin(f * 0.6) if f < f_send - 3 else 1.0
        send.scale = (pulse * (1 - 0.3 * pr), pulse * (1 - 0.5 * pr), pulse * (1 - 0.3 * pr))
        lt = prog(f, f_launch, c.f1 - 2)
        bp = base + Vector((-0.1, -0.06, 0.0)) + Vector((0.1 * lt, 0.0, 1.4 * ease_in(lt)))
        bubble.location = bp
        bs = 1.0 if f >= f_launch else 0.0
        bubble.scale = (bs, bs, bs)
        for i, o in enumerate(letters):
            if f >= f_launch:
                o.scale = (0.8, 0.8, 0.8)
                o.location = bp + Vector((-0.065 + 0.13 * i, -0.15, -0.03))
        trail.center = bp
        trail.set(f, f_launch)
        lens = snap_lens(f, f_launch, 35, 44)
        tz = mix(0.85, 0.85 + 0.9 * ease_in_out(lt), 1.0 if f >= f_launch else 0.0)
        t = ease_in_out(prog(f, c.f0, c.f1))
        fd = (bubble.location - Vector((0.38, -2.55, 0.95))).length if f >= f_launch else 1.5
        cam.set((0.38, mix(-2.65, -2.5, t), 0.95), (0.35, -1.0, tz), lens=lens, focus=fd)
    c.on(upd)
