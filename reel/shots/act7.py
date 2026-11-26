"""Act 7 - Month 3, the real reward (scenes 7.1-7.3). Gold rig, sparkles everywhere."""

import math
import random

import bpy
from mathutils import Vector

from ..lib import core, stage, sets, sets2, props, food
from ..lib.core import (mat, emit_mat, glow_disc, sphere, hemi, torus, box, cyl, cone, empty, text3d, latin_text3d,
                        ease_in_out, ease_out, ease_in, prog, clamp, mix, hexc, tube_path, drop_mesh, prefetch_text)
from ..lib.mc import pose
from ..lib.actor import E
from .base import shot, S, W, path, snap_lens, drop, appear, cam_shake, vlerp, sq_land
from .common import stage_open

F71_ROOM = W("7.1", "আসল") - 1
F72_IN = S("7.2")["start"] + 11


@shot("7.1a", S("7.1")["start"], F71_ROOM - 1)
def s71a(c):
    stage_open(c, "সপ্তাহ ৪", "মাস ৩", 4, "#F7C948", gold=True, tear_at=c.f0 + 1)


@shot("7.1b", F71_ROOM, S("7.1")["end"])
def s71b(c):
    H = sets.bedroom("gold")
    a = c.actor("MC", pos=sets.SIT, P="P1", ex="E8")
    a.at(c.f0 + 1, P="P2", ex="E8", pop=True)
    a.at(c.f1, P="P2", ex="E9")
    rig = c.rig("L5", (0.35, 0.42, 0.98), (0.4, -1.6, 0.9))
    stage.volume_haze(0.008, "#FFE7B0")
    if "sun" in H:
        H["sun"].scale = (1.5, 1.5, 1.5)
    gs = props.Drift("gold", 50, (-0.6, -1.4, 0.3), (1.4, 0.8, 2.2), "#F7C948", 0.03, "star", seed=7, strength=4)
    gs.track(c.baker)
    cam = c.camera(35, 4.0)

    def upd(f):
        t = ease_in_out(prog(f, c.f0, c.f1))
        pos = Vector((0.45, -2.3, 0.25)).lerp(Vector((0.4, -1.3, 1.15)), t)
        tgt = Vector((0.35, 0.3, 0.75)).lerp(Vector((0.35, 0.42, 1.02)), t)
        cam.set(tuple(pos), tuple(tgt), lens=mix(35, 50, t))
        gs.set(f, fall=0.006)
        rig.pulse(f, [(c.f0, "gold")])
    c.on(upd)


# --------------------------------------------------------------------------- 7.2 fly into the mouth: tongue reset


@shot("7.2a", S("7.2")["start"], F72_IN - 1)
def s72a(c):
    H = sets.bedroom("gold")
    a = c.actor("MC", pos=sets.SIT, P="P2", ex=E("E8", mouth="wide"))
    c.rig("L5", (0.35, 0.42, 0.98), (0.4, -1.3, 1.0))
    cam = c.camera(50, 4.0)

    def upd(f):
        bpy.context.view_layer.update()
        m = a.mc.mouth_p.matrix_world.translation
        t = ease_in(prog(f, c.f0, c.f1 + 1))
        pos = Vector((0.42, -0.7, 1.0)).lerp(m + Vector((0, -0.02, 0.0)), t)
        cam.set(tuple(pos), tuple(m + Vector((0, 0.1, 0))), lens=50)
    c.on(upd)


class Tongue:
    def __init__(self, name="tongue", loc=(0, 0, 0)):
        self.root = empty(name, loc)
        self.body = empty(name + "_b", parent=self.root)
        tm = mat("TongueC", "#E06A6A", 0.2, coat=0.8, sss=0.2)
        sphere(name + "_m", 1.0, tm, parent=self.body, scale=(0.55, 0.42, 0.22), loc=(0, 0, 0.12), outline=0.006)
        self.buds = []
        rnd = random.Random(3)
        for i in range(26):
            u = rnd.uniform(-1, 1)
            v = rnd.uniform(-1, 1)
            if u * u + v * v > 0.85:
                continue
            m, b = props.keyable_emit(name + "_bm%d" % i, "#3DBE6B", 0.0, base="#F08A8A", rough=0.3)
            o = sphere(name + "_bud%d" % i, 0.035, m, parent=self.body,
                       loc=(0.5 * u * 0.55 / 0.55 * 0.9, 0.38 * v, 0.12 + 0.18 * math.sqrt(max(0, 1 - u * u - v * v)) * 0.95),
                       outline=0, seg=12, rings=8)
            self.buds.append((o, b, Vector((u, v))))
        props.face(name + "_f", self.body, s=0.3, y=-0.4, z=0.2, cheeks="#FF8FB8")

    def track(self, c):
        c.track(self.root, self.body)
        for o, b, _ in self.buds:
            c.baker.track_input(b.inputs["Emission Strength"])
            c.baker.track_input(b.inputs["Base Color"])


@shot("7.2b", F72_IN, S("7.2")["end"])
def s72b(c):
    f_rs = W("7.2", "রিসেট")
    stage.world("#5A1A2A", 0.5)
    cave = sphere("cave", 3.0, mat("Cave", "#B0405A", 0.5, sss=0.2), loc=(0, 0.5, 0.8), outline=0, seg=48, rings=24)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(cave.data)
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(cave.data)
    bm.free()
    plane = core.plane("cavefloor", 6, 6, mat("CaveFloor", "#8A2A40", 0.5), loc=(0, 0, 0))
    for i in range(5):
        sphere("tooth%d" % i, 0.16, mat("Teeth", "#FFFFFF", 0.3), loc=(-0.9 + i * 0.45, 1.6, 2.1), outline=0.006,
               scale=(1, 0.8, 1.3))
    tg = Tongue("tongue", loc=(0, 0.3, 0))
    tg.root.rotation_euler = (math.radians(-22), 0, 0)
    tg.track(c)
    btn = empty("button", (0.75, -0.1, 0))
    cyl("btn_base", 0.18, 0.12, mat("BtnGold", "#E0B030", 0.25, metal=0.8), parent=btn, loc=(0, 0, 0.06), bevel=0.02,
        outline=0.005)
    cap = empty("btn_capP", (0, 0, 0.12), parent=btn)
    cyl("btn_cap", 0.13, 0.08, mat("BtnRed", "#E23B3B", 0.15, coat=1.0), parent=cap, loc=(0, 0, 0.04), bevel=0.03,
        outline=0.005)
    text3d("btn_lab", "রিসেট", size=0.08, depth=0.02, material=mat("BtnLab", "#FFFFFF", 0.3), parent=btn,
           loc=(0, -0.2, 0.08), rot=(90, 0, 0), outline=0.002)
    c.track(btn, cap)
    arm = empty("reach")
    cyl("reach_arm", 0.05, 0.9, mat("Shirt", "#4B5268", 0.8), parent=arm, loc=(0, 0, 0.45), outline=0.005)
    sphere("reach_mit", 0.08, mat("Skin", "#C88B5A", 0.55), parent=arm, loc=(0, 0, 0.0), outline=0.005)
    c.track(arm)
    ring = empty("refresh", (0, 0.3, 0.25))
    gm = mat("Refresh", "#3DBE6B", 0.2, emit="#3DBE6B", strength=4)
    torus("rf_arc", 0.7, 0.025, gm, parent=ring, arc=(0, 300), outline=0)
    cone("rf_head", 0.07, 0.0, 0.14, gm, parent=ring, loc=(0.7 * math.cos(math.radians(302)), 0.7 * math.sin(math.radians(302)), 0),
         rot=(-90, 0, 302 + 90), outline=0)
    c.track(ring)
    sp = props.Drift("csp", 30, (-1, -0.6, 0.2), (1, 1, 1.4), "#FFE7A0", 0.02, "star", seed=4)
    sp.track(c.baker)
    c.rig("L5", (0, 0.3, 0.3), (0, -1.6, 0.8), rim="#F7C948", scale=0.9)
    stage.point("cavewarm", (0, -0.4, 1.4), "#FFB0B0", 80, radius=0.3)
    cam = c.camera(50, 4.0)

    def upd(f):
        rise = ease_out(prog(f, c.f0, c.f0 + 10))
        btn.location = (0.75, -0.1, mix(-0.3, 0.0, rise))
        press = math.sin(math.pi * prog(f, f_rs - 3, f_rs + 5))
        cap.scale = (1 + 0.1 * press, 1 + 0.1 * press, 1 - 0.6 * press)
        at = ease_in_out(prog(f, f_rs - 10, f_rs - 1)) * (1 - ease_in_out(prog(f, f_rs + 6, f_rs + 14)))
        arm.location = (0.75 + 0.6 * (1 - at), -0.1 - 0.5 * (1 - at), 0.27 + 0.6 * (1 - at))
        arm.rotation_euler = (math.radians(-35), math.radians(30), 0)
        rt = prog(f, f_rs + 2, f_rs + 12)
        ring.rotation_euler = (0, 0, -2 * math.pi * rt)
        rs = 1.0 if 0 < rt < 1 else 0.0
        ring.scale = (rs, rs, rs)
        for o, b, uv in tg.buds:
            d = uv.length
            on = 1.0 if f > f_rs + 4 + d * 10 else 0.0
            b.inputs["Emission Strength"].default_value = 2.5 * on
            b.inputs["Base Color"].default_value = hexc("#3DBE6B") if on else hexc("#F08A8A")
        g = 0.03 * math.sin(f * 0.25)
        tg.body.scale = (1 + g, 1 + g, 1 - g)
        sp.set(f)
        t = ease_in_out(prog(f, c.f0, c.f1))
        m = ease_in_out(prog(f, f_rs + 4, c.f1))
        cam.set((mix(0.3, 0.05, t), mix(-1.7, -1.05, t), mix(1.05, 0.75, t)), (mix(0.3, 0.0, t), 0.2, 0.28),
                lens=mix(42, 80, m), fstop=4.0)
    c.on(upd)


# --------------------------------------------------------------------------- 7.3 the study: lab bench infographic


def lab_bench(c):
    stage.world("#141C42", 0.45)
    sets.studio(spot_col="#2A3A80", spot_pos=(0, 3, 1.4), spot_size=3.2)
    box("bench", (3.0, 1.0, 0.08), mat("Bench", "#DCE2EE", 0.35), loc=(0, 0.1, 0.72), bevel=0.02, outline=0.007)
    box("bench_base", (2.9, 0.9, 0.7), mat("BenchBase", "#2A3670", 0.5), loc=(0, 0.12, 0.35), bevel=0.02, outline=0.006)
    c.rig("L7", (0, 0.1, 1.0), (0, -2.5, 1.4), rim="#46C8E8", scale=1.2)
    stage.area("benchtop", (0, -0.4, 2.6), (0, 0.1, 0.8), "#FFFFFF", 60, size=2.5)


@shot("7.3a", S("7.3")["start"], W("7.3", "তিন") - 1)
def s73a(c):
    lab_bench(c)
    cb = empty("lclip", (-0.15, 0.25, 0.76))
    box("lc_board", (0.6, 0.04, 0.75), mat("Clipboard", "#F7EFD9", 0.6), parent=cb, loc=(0, 0, 0.38), rot=(-12, 0, 0),
        bevel=0.02, outline=0.006)
    text3d("lc_title", "গবেষণা", size=0.12, depth=0.02, material=mat("LcTitle", "#2A3670", 0.4), parent=cb,
           loc=(0, -0.08, 0.62), rot=(78, 0, 0), outline=0.003)
    ul = empty("lc_ulp", (-0.2, -0.085, 0.53), parent=cb, rot=(-12, 0, 0))
    box("lc_ul", (1.0, 0.01, 0.02), emit_mat("UnderGold", "#F7C948", 4), parent=ul, loc=(0.5, 0, 0), outline=0)
    for i in range(3):
        box("lc_line%d" % i, (0.4, 0.01, 0.015), mat("CbLine", "#D8CBA8", 0.6), parent=cb, loc=(0, -0.04, 0.42 - i * 0.09),
            rot=(-12, 0, 0), outline=0)
    c.track(ul)
    fl = empty("flask", (0.42, 0.1, 0.76))
    cone("fl_body", 0.16, 0.05, 0.25, mat("GlassCup", "#E6F4FF", 0.03, alpha=0.3, coat=1.0), parent=fl, loc=(0, 0, 0.125),
         outline=0.005)
    cyl("fl_neck", 0.045, 0.16, mat("GlassCup", "#E6F4FF", 0.03, alpha=0.3, coat=1.0), parent=fl, loc=(0, 0, 0.32),
        outline=0.004)
    cone("fl_liq", 0.145, 0.08, 0.15, mat("CyanLiq", "#46C8E8", 0.05, emit="#46C8E8", strength=1.2), parent=fl,
         loc=(0, 0, 0.075), outline=0)
    bubbles = [sphere("flb%d" % i, 0.015, mat("Fizz", "#FFFFFF", 0.1, alpha=0.6, emit="#FFFFFF", strength=1.0),
                      parent=fl, outline=0, seg=8, rings=4) for i in range(7)]
    for b in bubbles:
        c.track(b)
    mg = empty("magnifier", (-0.65, -0.05, 0.78), rot=(0, 0, 30))
    torus("mg_ring", 0.1, 0.014, mat("Bezel", "#C9A24A", 0.2, metal=0.9), parent=mg, loc=(0, 0, 0.02), outline=0.004)
    cyl("mg_glass", 0.09, 0.006, mat("GlassCup", "#E6F4FF", 0.03, alpha=0.3), parent=mg, loc=(0, 0, 0.02), outline=0)
    box("mg_handle", (0.03, 0.16, 0.03), mat("Handle2", "#2A2E3A", 0.4), parent=mg, loc=(0, -0.17, 0.02), outline=0.003)
    cam = c.camera(35, 4.0)

    def upd(f):
        ul.scale = (ease_out(prog(f, c.f0 + 6, c.f0 + 18)) * 0.4 + 0.001, 1, 1)
        for i, b in enumerate(bubbles):
            ph = ((f * 0.04) + i / 7) % 1.0
            b.location = (0.04 * math.sin(i * 2 + f * 0.1), 0.03 * math.cos(i), 0.04 + ph * 0.38)
            k = 1 - ph
            b.scale = (k, k, k)
        t = ease_in_out(prog(f, c.f0, c.f1))
        cam.set((mix(-0.1, 0.05, t), mix(-2.0, -1.55, t), mix(1.75, 1.45, t)), (0.0, 0.15, 0.95), lens=35)
    c.on(upd)


@shot("7.3b", W("7.3", "তিন"), W("7.3", "পুডিং") - 1)
def s73b(c):
    lab_bench(c)
    cal = props.Calendar("mcal", texts=["৩ মাস"], loc=(-0.35, 0.25, 1.02), w=0.36, h=0.38)
    cube = props.sugar_cube("shrink", 0.16)
    cube.location = (0.18, 0.05, 0.84)
    dn = props.arrow("dn", "#3DBE6B", 0.3, 0.03, glow=1.0, rot=(180, 0, 0))
    c.track(cube, dn)
    f_km = W("7.3", "কম")
    cam = c.camera(50, 2.8)

    def upd(f):
        k = mix(1.0, 0.4, ease_in_out(prog(f, f_km - 2, f_km + 14)))
        cube.scale = (k, k, k)
        cube.location = (0.18, 0.05, 0.76 + 0.08 * k)
        cube.rotation_euler = (0, 0, f * 0.02)
        s = appear(f, f_km, 8)
        dn.scale = (s, s, s)
        dn.location = (0.42, 0.05, 1.15 - 0.03 * math.sin(f * 0.3))
        t = prog(f, c.f0, c.f1)
        cam.set((mix(-0.2, -0.05, t), -1.55, 1.2), (-0.08, 0.15, 0.98), lens=40, fstop=2.8)
    c.on(upd)


@shot("7.3c", W("7.3", "পুডিং"), W("7.3", "৪০%") - 1)
def s73c(c):
    lab_bench(c)
    pd, body = food.pudding("pud", loc=(0, 0.05, 0.76), s=1.6)
    c.track(pd, body)
    cam = c.camera(50, 2.8)
    f0 = c.f0

    def upd(f):
        pd.location = (0, 0.05, drop(f, f0 - 2, 1.4, 0.76, 10))
        d = f - (f0 + 3)
        w = 0.12 * math.sin(d * 0.9) * math.exp(-d / 9) if d > 0 else 0
        body.scale = (1 + w, 1 + w, 1 - w * 1.4)
        t = ease_in_out(prog(f, f0, c.f1))
        fd = mix(0.7, 1.15, t)
        cam.set((0.25, -0.95, 1.15), (0.0, 0.05, 0.9), lens=50, focus=mix(0.55, 1.18, ease_in_out(prog(f, f0, f0 + 10))),
                fstop=2.8)
    c.on(upd)


@shot("7.3d", W("7.3", "৪০%"), S("7.3")["end"])
def s73d(c):
    f_40 = W("7.3", "৪০%")
    f_be = W("7.3", "বেশি")
    lab_bench(c)
    nums = ["+%s%%" % "".join("০১২৩৪৫৬৭৮৯"[int(d)] for d in str(n)) for n in range(0, 41)]
    prefetch_text(nums + ["আগে", "৩ মাস পরে"])
    bars = []
    for i, (lab, col, x) in enumerate((("আগে", "#8A90A0", -0.32), ("৩ মাস পরে", "#F2C440", 0.32))):
        p = empty("barp%d" % i, (x, 0.15, 0.76))
        box("bar%d" % i, (0.38, 0.3, 1.0), mat("Bar_" + col, col, 0.2, metal=0.4 if i else 0, coat=0.8,
                                              emit=col if i else None, strength=0.3 if i else 0),
            parent=p, loc=(0, 0, 0.5), bevel=0.03, outline=0.006)
        text3d("barlab%d" % i, lab, size=0.075, depth=0.015, material=mat("BarLab", "#FFFFFF", 0.4),
               loc=(x, -0.02, 0.85), rot=(90, 0, 0), outline=0.002)
        bars.append(p)
        c.track(p)
    gold = mat("CounterGold", "#F7C948", 0.2, metal=0.5, coat=0.8, emit="#F7C948", strength=0.8)
    counters = []
    for i, n in enumerate(nums):
        o = text3d("cnt%d" % i, n, size=0.17, depth=0.05, bevel=0.006, material=gold, outline=0.005)
        counters.append(o)
        c.track(o)
    burst = props.Burst("gb", 30, "gstar", size=0.045, center=(0.32, 0.15, 1.6), speed=0.06, gravity=0.0006, life=30)
    burst.track(c.baker)
    sp = props.Drift("gs", 30, (-1, -0.4, 0.8), (1, 0.6, 2.2), "#F7C948", 0.025, "star", seed=9)
    sp.track(c.baker)
    cam = c.camera(40, 4.0)
    f_lock = f_40 + 18

    def upd(f):
        g = ease_out(prog(f, f_40 - 2, f_40 + 16))
        h0 = 0.55 * ease_out(prog(f, f_40 - 6, f_40 + 4))
        bars[0].scale = (1, 1, max(0.001, h0))
        bars[1].scale = (1, 1, max(0.001, h0 * (1 + 0.4 * (g if f >= f_40 else 0))))
        val = int(round(40 * g)) if f >= f_40 else 0
        top = 0.76 + bars[1].scale.z + 0.2
        for i, o in enumerate(counters):
            on = 1.0 if (i == val and f >= f_40 - 2) else 0.0
            pk = 1.0 + 0.25 * math.sin(math.pi * prog(f, f_lock, f_lock + 8)) if i == 40 else 1.0
            o.scale = (on * pk, on * pk, on * pk)
            o.location = (0.32, 0.0, top)
        burst.center = Vector((0.32, 0.1, top))
        burst.set(f, f_lock)
        sp.set(f, vis=prog(f, f_lock, f_lock + 10))
        lens = snap_lens(f, f_lock, 40, 52)
        t = ease_in_out(prog(f, c.f0, c.f1))
        cam.set((mix(0.0, 0.12, t), -2.4, mix(1.45, 1.6, t)), (0.12, 0.15, mix(1.15, 1.5, ease_in_out(prog(f, f_40, f_lock)))),
                lens=lens)
    c.on(upd)
