"""Act 7 continued - Month 3 rewards (scenes 7.4-7.7): scale + tape, shield, coins, the new normal."""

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

# --------------------------------------------------------------------------- 7.4 scale callback + measuring tape


@shot("7.4", S("7.4")["start"], S("7.4")["end"])
def s74(c):
    B = sets2.bathroom()
    f0 = c.f0
    f_wt = W("7.4", "ওজন")
    f_pe = W("7.4", "পেটের")
    a = c.actor("MC", pos=(0, 0.42, 0), P="idle", ex="E7")
    a.at(f0, pos=(0, 0.42, 0))
    a.at(f0 + 8, pos=(0, 0.06, 0.08), pop=True)
    a.walk(f0, f0 + 8, cycles=1 / 12, amp=0.6)
    a.at(f_wt + 14, ex="E8", pop=True, P="P3")
    a.at(f_pe, P="P3", ex="E8")
    a.at(c.f1, P=pose("P3", neck=(14, 0, 0)), ex="E9")
    btn = sets2.shirt_button("button")
    c.track(btn)
    c.track(B["needle"])
    tape = empty("tape")
    tm = props.stripe_mat("TapeY", "#FFD23F", "#2A2E3A", 60.0, axis="X")
    torus("tape_r", 0.17, 0.006, tm, parent=tape, outline=0.002, mseg=6, scale=(1.0, 0.82, 3.5))
    tk = props.tick("ttick", "#3DBE6B", 0.12)
    c.track(tape, tk)
    rig = c.rig("L5", (0, 0.1, 0.6), sets2.SCALE_CAM["pos"], scale=0.7)
    gl = stage.area("waistglow", (0.1, 0.75, 0.5), (0, 0.06, 0.45), "#3DBE6B", 0, size=0.5)
    c.baker.track(gl.data, "energy")
    sp = props.Drift("gsp", 20, (-0.6, -0.4, 0.2), (0.6, 0.4, 1.4), "#F7C948", 0.025, "star", seed=3)
    sp.track(c.baker)
    cam = c.camera(35, 4.0)
    sc = sets2.SCALE_CAM

    def upd(f):
        ang = mix(60, 35, ease_out(prog(f, f0 + 8, f_wt + 14)))
        ang += 5 * math.sin((f - f_wt - 14) * 1.1) * math.exp(-max(0, f - f_wt - 14) / 6) if f > f_wt + 14 else 0
        B["needle"].rotation_euler = (0, 0, math.radians(ang))
        # the button from Act 2 bounces back in and snaps onto the shirt
        bt = prog(f, f_wt + 4, f_wt + 22)
        home = Vector((0.0, -0.105, 0.6))
        start = Vector((0.35, -0.9, 0.02))
        p = start.lerp(home, ease_in_out(bt)) + Vector((0, 0, 0.3 * math.sin(math.pi * bt)))
        btn.location = p
        btn.rotation_euler = (0, 0, (1 - bt) * 8)
        s = 1.0 if f >= f_wt + 4 else 0.0
        btn.scale = (s, s, s)
        # measuring tape spirals in and cinches around the waist
        tt = ease_out(prog(f, f_pe - 2, f_pe + 14))
        tape.location = (0, 0.06, mix(0.15, 0.42, tt))
        r = mix(1.8, 1.0, tt)
        tv = 1.0 if f >= f_pe - 2 else 0.0
        tape.scale = (r * tv, r * tv, tv)
        tape.rotation_euler = (math.radians(6 * (1 - tt)), 0, math.radians(720 * (1 - tt)))
        ks = appear(f, f_pe + 14, 6)
        tk.location = (0.3, -0.1, 0.48)
        tk.scale = (ks, ks, ks)
        gl.data.energy = 60 * ease_out(prog(f, f_pe + 10, f_pe + 18))
        sp.set(f)
        # same camera as the Act 2 scale shot, then tilt down to the waist (50 mm)
        t = ease_in_out(prog(f, f_pe - 6, f_pe + 6))
        pos = Vector(sc["pos"]).lerp(Vector((0.18, -1.0, 0.62)), t)
        tgt = Vector(sc["tgt"]).lerp(Vector((0.0, 0.06, 0.45)), t)
        cam.set(tuple(pos), tuple(tgt), lens=mix(35, 50, t))
    c.on(upd)


# --------------------------------------------------------------------------- 7.5 shield + falling risk bars


@shot("7.5", S("7.5")["start"], S("7.5")["end"])
def s75(c):
    f_jk = W("7.5", "ঝুঁকি")
    stage.world("#141C42", 0.5)
    sets.studio(spot_col="#1F5A3A", spot_pos=(0, 3, 1.3), spot_size=3.0)
    a = c.actor("MC", pos=(-0.5, 0, 0), rot=10, P=pose("fist", shL=(-35, -40, 0), elL=(-50, 0, 0)), ex="E8")
    a.at(c.f0 + 6, ex="E9", pop=True)
    sh = empty("shield")
    sm = mat("ShieldGreen", "#3DBE6B", 0.2, coat=0.8)
    sphere("sh_face", 1.0, sm, parent=sh, scale=(0.26, 0.05, 0.32), outline=0.006)
    torus("sh_rim", 0.27, 0.025, mat("MedalRim", "#E0A020", 0.2, metal=0.9), parent=sh, rot=(90, 0, 0),
          scale=(1, 1.2, 1), outline=0.004)
    heart = props.heart_mesh("sh_heart", 0.16, "#FFFFFF", parent=sh, loc=(0, -0.06, 0.02))
    c.track(sh, heart)
    bars = []
    for i, (lab, icon) in enumerate((("ডায়াবেটিস", "drop"), ("হৃদরোগ", "heart"))):
        p = empty("rbar%d" % i, (0.08, 0.1, 1.3 - i * 0.42))
        p.scale = (0.72, 0.72, 0.72)
        m, b = props.keyable_emit("rbm%d" % i, "#E23B3B", 0.8, base="#E23B3B", rough=0.25)
        fill = empty("rbfill%d" % i, (0.0, 0, 0), parent=p)
        box("rbbox%d" % i, (1.0, 0.16, 0.16), m, parent=fill, loc=(0.5, 0, 0), bevel=0.04, outline=0.005)
        box("rbtrack%d" % i, (1.04, 0.12, 0.12), mat("Track", "#2A3670", 0.5), parent=p, loc=(0.5, 0.05, 0), outline=0.004)
        text3d("rblab%d" % i, lab, size=0.08, depth=0.015, material=mat("BarLab", "#FFFFFF", 0.4), parent=p,
               loc=(0.5, -0.04, 0.16), outline=0.002)
        ic = empty("rbic%d" % i, (-0.12, -0.02, 0), parent=p)
        if icon == "drop":
            drop_mesh("rbdrop", 0.05, mat("BloodRed", "#E23B3B", 0.15, coat=1.0), parent=ic, outline=0.003)
        else:
            props.heart_mesh("rbheart", 0.1, "#E8436F", parent=ic)
        arr = props.arrow("rbarr%d" % i, "#3DBE6B", 0.22, 0.025, glow=1.0, rot=(180, 0, 0))
        bars.append((p, fill, b, arr))
        c.track(fill, arr)
        c.baker.track_input(b.inputs["Base Color"])
        c.baker.track_input(b.inputs["Emission Color"])
    rig = c.rig("L5", (0.1, 0, 0.9), (0.1, -2.6, 0.4), rim="#3DBE6B", scale=1.1)
    cam = c.camera(35, 4.0)

    def upd(f):
        bpy.context.view_layer.update()
        hl = a.mc.arms["L"]["hand"].matrix_world.translation
        hr = a.mc.arms["R"]["hand"].matrix_world.translation
        sh.location = hl + Vector((0.12, -0.08, 0.05))
        sh.rotation_euler = (0, 0, math.radians(-15))
        sh.scale = (0.8, 0.8, 0.8)
        pk = 1 + 0.08 * math.sin(f * 0.25)
        heart.scale = (pk, pk, pk)
        t = ease_in_out(prog(f, f_jk, f_jk + 14))
        for i, (p, fill, b, arr) in enumerate(bars):
            k = appear(f, c.f0 + 2 + i * 6, 8)
            fill.scale = (max(0.001, mix(1.0, 0.33, t) * k), 1, 1)
            col = Vector(hexc("#E23B3B")).lerp(Vector(hexc("#3DBE6B")), t)
            b.inputs["Base Color"].default_value = col
            b.inputs["Emission Color"].default_value = col
            a_ = appear(f, f_jk + 8 + i * 3, 6)
            arr.scale = (a_, a_, a_)
            arr.location = p.location + Vector((0.38, -0.08, 0.02 + 0.03 * math.sin(f * 0.3)))
        az = mix(-12, 13, ease_in_out(prog(f, c.f0, c.f1)))
        pos = stage.orbit_pos((-0.12, 0, 0.75), 2.6, az, -0.35)
        cam.set(pos, (-0.12, 0, 0.85), lens=30)
    c.on(upd)


# --------------------------------------------------------------------------- 7.6 three relief coins


def coin(name, loc, label):
    root = empty(name, loc)
    g = mat("CoinGold", "#F2C440", 0.2, metal=0.85, coat=0.5)
    cyl(name + "_disc", 0.32, 0.06, g, parent=root, rot=(90, 0, 0), bevel=0.015, outline=0.006, seg=56)
    torus(name + "_rim", 0.3, 0.02, mat("MedalRim", "#E0A020", 0.2, metal=0.9), parent=root, rot=(90, 0, 0),
          loc=(0, -0.03, 0), outline=0)
    cyl(name + "_field", 0.27, 0.01, mat("CoinField", "#2A3670", 0.4), parent=root, rot=(90, 0, 0), loc=(0, -0.032, 0),
        outline=0)
    text3d(name + "_lab", label, size=0.08, depth=0.015, material=mat("CoinLab", "#FFFFFF", 0.4), parent=root,
           loc=(0, -0.05, -0.4), outline=0.002)
    return root


def mini_face(name, parent, sleeping=False, s=0.11):
    skin = mat("Skin", "#C88B5A", 0.55, sss=0.08)
    hair = mat("Hair", "#1A1A22", 0.35, coat=0.3)
    dark = mat("FaceDark", "#2A1418", 0.5)
    h = empty(name, parent=parent)
    sphere(name + "_head", s, skin, parent=h, scale=(1.05, 0.5, 1.0), outline=0.003)
    hemi(name + "_hair", s * 1.03, hair, parent=h, keep="top", loc=(0, 0.004, s * 0.25), scale=(1.05, 0.52, 0.8),
         outline=0.003)
    sphere(name + "_bun", s * 0.35, hair, parent=h, loc=(0, 0.01, s * 1.05), outline=0.003)
    for sx in (-1, 1):
        if sleeping:
            torus(name + "_cl%d" % sx, s * 0.16, s * 0.03, dark, parent=h, arc=(200, 340), rot=(90, 0, 0),
                  loc=(sx * s * 0.33, -s * 0.52, s * 0.05), outline=0)
        else:
            sphere(name + "_ew%d" % sx, s * 0.2, mat("EyeWhite", "#FFFFFF", 0.15), parent=h,
                   loc=(sx * s * 0.3, -s * 0.47, s * 0.05), scale=(1, 0.5, 1), outline=0)
            sphere(name + "_ep%d" % sx, s * 0.1, dark, parent=h, loc=(sx * s * 0.3, -s * 0.56, s * 0.05),
                   scale=(1, 0.4, 1), outline=0)
        for k in range(3):
            sphere(name + "_fr%d%d" % (sx, k), s * 0.035, mat("Freckle", "#8A5634", 0.7), parent=h,
                   loc=(sx * s * (0.5 + 0.08 * k), -s * 0.46, -s * (0.25 + 0.06 * (k % 2))), outline=0, seg=8, rings=4)
    torus(name + "_sm", s * 0.22, s * 0.035, dark, parent=h, arc=(200, 340), rot=(90, 0, 0), loc=(0, -s * 0.5, -s * 0.2),
          outline=0)
    return h


@shot("7.6", S("7.6")["start"], S("7.6")["end"])
def s76(c):
    fw = [W("7.6", "ত্বক"), W("7.6", "ঘুম"), W("7.6", "হজম")]
    stage.world("#141C42", 0.5)
    sets.studio(spot_col="#B08A2A", spot_pos=(0, 3, 1.2), spot_size=3.2)
    coins = []
    for i, lab in enumerate(("ত্বক", "ঘুম", "হজম")):
        cn = coin("coin%d" % i, (0, 0, 2.05 - i * 0.95), lab)
        coins.append(cn)
        c.track(cn)
    # coin 1: glowing face with twinkles
    f1 = mini_face("cf1", coins[0])
    f1.location = (0, -0.06, 0.02)
    glow_disc("cf1_glow", 0.24, "#FFE7A0", 1.2, parent=coins[0], loc=(0, -0.04, 0.02), rot=(90, 0, 0))
    tw = [props.sparkle_star("tw%d" % i, 0.035, "#FFFFFF", 6.0, parent=coins[0], loc=(0.1 + 0.05 * i, -0.09, -0.02 - 0.05 * i),
                             rot=(90, 0, 0)) for i in range(3)]
    # coin 2: asleep under the blanket, moon + z
    f2 = mini_face("cf2", coins[1], sleeping=True, s=0.08)
    f2.location = (-0.08, -0.06, 0.0)
    f2.rotation_euler = (0, math.radians(-20), 0)
    box("cf2_blanket", (0.36, 0.05, 0.12), mat("Blanket", "#2E3F8F", 0.85), parent=coins[1], loc=(0.02, -0.07, -0.12),
        bevel=0.04, outline=0.003)
    torus("cf2_moon", 0.05, 0.022, mat("MoonToy", "#F6E7A8", 0.3, emit="#F6E7A8", strength=0.8), parent=coins[1],
          arc=(60, 300), rot=(90, 0, 0), loc=(0.13, -0.06, 0.14), outline=0.002)
    zs = [props.z_letter("cz%d" % i, 0.045) for i in range(2)]
    for i, z in enumerate(zs):
        z.parent = coins[1]
        z.location = (0.02 + 0.06 * i, -0.07, 0.08 + 0.05 * i)
        z.rotation_euler = (math.radians(90), 0, 0)
    # coin 3: happy stomach character with a thumbs-up mitten
    st = empty("stomach", (0, -0.07, 0.0), parent=coins[2])
    sm_ = mat("Stomach", "#F2A07A", 0.25, coat=0.6, sss=0.1)
    sphere("stm_a", 0.11, sm_, parent=st, loc=(-0.03, 0, 0.05), scale=(1.1, 0.5, 0.9), outline=0.003)
    sphere("stm_b", 0.08, sm_, parent=st, loc=(0.06, 0, -0.07), scale=(1.1, 0.5, 0.9), outline=0.003)
    props.face("stm_f", st, s=0.11, y=-0.06, z=0.03, cheeks="#FF8FB8")
    sphere("stm_mit", 0.04, mat("Skin", "#C88B5A", 0.55), parent=st, loc=(0.16, -0.02, 0.06), outline=0.002)
    cyl("stm_thumb", 0.012, 0.04, mat("Skin", "#C88B5A", 0.55), parent=st, loc=(0.16, -0.02, 0.1), outline=0.001)
    bursts = [props.Burst("cb%d" % i, 14, "gstar", size=0.035, center=(0, -0.1, 2.05 - i * 0.95), speed=0.04,
                          gravity=0.0002, life=18, seed=i) for i in range(3)]
    for b in bursts:
        b.track(c.baker)
    c.rig("L5", (0, 0, 1.1), (0, -3, 1.4), rim="#F7C948", scale=1.2)
    cam = c.camera(50, 4.0)

    def upd(f):
        for i, (cn, w, bu) in enumerate(zip(coins, fw, bursts)):
            k = appear(f, w - 4, 9)
            cn.scale = (k, k, k)
            cn.rotation_euler = (0, 0, math.radians(360 * (1 - ease_out(prog(f, w - 4, w + 8))) + 6 * math.sin(f * 0.1 + i)))
            bu.set(f, w)
        for i, s_ in enumerate(tw):
            k = 0.5 + 0.5 * math.sin(f * 0.4 + i * 2)
            s_.scale = (k, k, k)
        # tilt down through the coins as each lands
        idx = 0
        for i, w in enumerate(fw):
            if f >= w - 6:
                idx = i
        prev = 2.05 - max(0, idx - 1) * 0.95
        cur = 2.05 - idx * 0.95
        z = mix(prev, cur, ease_in_out(prog(f, fw[idx] - 6, fw[idx] + 2)))
        if f > fw[2] + 12:
            zz = ease_in_out(prog(f, fw[2] + 12, c.f1))
            cam.set((0.05, mix(-1.8, -3.6, zz), mix(z, 1.15, zz) + 0.05), (0, 0, mix(z, 1.1, zz)), lens=mix(50, 42, zz))
        else:
            cam.set((0.05, -1.8, z + 0.05), (0, 0, z), lens=50)
    c.on(upd)


# --------------------------------------------------------------------------- 7.7 fridge callback, then the new normal


F77_PARK = W("7.7", "এটাই")


@shot("7.7a", S("7.7")["start"], F77_PARK - 1)
def s77a(c):
    K = sets2.kitchen()
    fx, fy, _ = sets2.FRIDGE
    f0 = c.f0
    f_wave = W("7.7", "কষ্ট")
    a = c.actor("MC", pos=(-1.2, -0.05, 0), rot=90, P="idle", ex="E7")
    a.pos_ease = lambda t: t
    a.walk(f0 - 20, c.f1 + 20, cycles=1 / 24)
    a.at(f0, pos=(-1.25, -0.05, 0))
    a.at(c.f1, pos=(1.65, -0.05, 0))

    def wave(f):
        if f_wave - 4 <= f < f_wave + 18:
            k = math.sin(math.pi * prog(f, f_wave - 4, f_wave + 18))
            return {"look": (40 * k, 0), "head_extra": (0, 0, 30 * k)}
        return {}
    a.funcs.append(wave)
    orig_update = a.update
    wave_arm = empty("dummy_wave")

    def update_with_wave(f):
        orig_update(f)
        if f_wave - 4 <= f < f_wave + 18:
            k = math.sin(math.pi * prog(f, f_wave - 4, f_wave + 18))
            sh = a.mc.arms["L"]["sh"]
            sh.rotation_euler = (math.radians(-10 * k), math.radians(-150 * k), math.radians(10 * math.sin(f * 0.8) * k))
            a.mc.arms["L"]["el"].rotation_euler = (0, math.radians(30 * k), 0)
    c.baker.cbs[c.baker.cbs.index(a.update)] = update_with_wave
    cake, rosh = K["cake"], K["rosh"]
    arms = [bpy.data.objects[n] for n in cake["arms"]]
    c.track(K["hinge"], *arms)
    c.baker.track(K["light"].data, "energy")
    K["therm"].track(c.baker)
    c.rig("L5", (0, 0, 0.7), (0, -2.2, 0.7))
    cam = c.camera(24, 4.0)

    def upd(f):
        op = ease_out(prog(f, f_wave - 14, f_wave - 6)) * (1 - ease_in_out(prog(f, f_wave + 16, f_wave + 26)))
        K["hinge"].rotation_euler = (0, 0, math.radians(118 * op))
        K["light"].data.energy = 300 * op
        for i, arm in enumerate(arms):
            arm.rotation_euler = (0, math.radians((60 + 40 * math.sin(f * 0.5 + i)) * (1 if i % 2 else -1) * op), 0)
        K["therm"].set(f, 0.1)
        x = mix(-1.3, 1.55, prog(f, f0, c.f1))
        cam.set((x - 0.1, -2.0, 0.6), (x + 0.15, 0, 0.6), lens=24)
    c.on(upd)


@shot("7.7b", F77_PARK, S("7.7")["end"])
def s77b(c):
    f_nt = W("7.7", "নতুন")
    sets2.park()
    a = c.actor("MC", pos=(0.4, -0.6, 0), rot=150, P="idle", ex="E8")
    a.walk(c.f0 - 20, c.f0 + 14, cycles=1 / 24)
    a.at(c.f0, pos=(0.6, -1.2, 0), rot=150)
    a.at(c.f0 + 14, pos=(0.05, 0.1, 0), rot=150)
    a.at(c.f0 + 22, rot=0, P="P3", ex="E9", pop=True)
    a.at(c.f1, P="P3", ex="E9")
    ring = torus("goldring", 0.62, 0.03, emit_mat("GoldRing", "#F7C948", 6), loc=(0.05, 0.35, 0.65), rot=(90, 0, 0),
                 outline=0)
    halo = glow_disc("halo", 0.9, "#F7C948", 1.2, loc=(0.05, 0.37, 0.65), rot=(90, 0, 0))
    c.track(ring, halo)
    sp = props.Drift("psp", 40, (-0.9, -0.5, 0.2), (0.9, 0.8, 1.8), "#F7C948", 0.03, "star", seed=5, strength=4)
    sp.track(c.baker)
    c.rig("L5", (0.05, 0.1, 0.7), (0.05, -2.0, 0.8), rim="#F7C948")
    stage.sun("sunl", (3, -4, 6), "#FFE7B0", 2.5)
    cam = c.camera(24, 5.6)

    def upd(f):
        k = appear(f, c.f0 + 20, 12)
        ring.scale = (k, k, k)
        halo.scale = (0.9 * k + 0.001, 0.9 * k + 0.001, 0.9 * k + 0.001)
        ring.rotation_euler = (math.radians(90), f * 0.02, 0)
        sp.set(f, vis=k)
        t = ease_in_out(prog(f, c.f0 + 18, c.f1))
        cam.set((mix(0.15, 0.25, t), mix(-1.5, -3.6, t), mix(0.7, 2.2, t)), (0.05, 0.1, mix(0.7, 0.75, t)),
                lens=mix(24, 22, t), fstop=5.6)
    c.on(upd)
