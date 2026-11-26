"""Act 2 - Problem (scenes 2.1-2.5). Night rig, pink/red accents, shakes and snap zooms."""

import math
import random

import bpy
from mathutils import Vector, Euler

from ..lib import core, stage, sets, sets2, props, food
from ..lib.core import (mat, emit_mat, glow_disc, sphere, torus, box, cyl, cone, empty, text3d, ease_in_out, ease_out,
                        ease_in, prog, clamp, mix, hexc, bounce_out, noise1)
from ..lib.mc import pose, blend_pose
from ..lib.actor import E
from .base import shot, S, W, path, snap_lens, drop, appear, cam_shake, vlerp, sq_land

# --------------------------------------------------------------------------- shared table builder


def table_scene(c, all_landed=False):
    sets2.tabletop()
    spots = sets2.TABLE_SPOTS
    cup, tea_p, steam = food.teacup("cup", loc=(spots[0][0], spots[0][1], 0), s=1.25)
    bis, layers = food.biscuits("bisc", loc=(spots[1][0], spots[1][1], 0))
    can, bubbles = food.soda_can("can", loc=(spots[2][0], spots[2][1], 0))
    bowl, drip = food.sweet_bowl("bowl", loc=(spots[3][0], spots[3][1], 0))
    for o in (cup, bis, can, bowl, tea_p, drip) + tuple(steam) + tuple(bubbles):
        c.track(o)
    rig = c.rig("L1", (0, 0, 0.1), (0, -1.4, 1.3), scale=0.5)
    rig.bg.inputs[1].default_value = 0.25
    pink = stage.area("pinkback", (0.0, 1.2, 0.6), (0, 0, 0.1), "#E8436F", 25, size=1.2)
    return dict(cup=cup, tea=tea_p, steam=steam, bis=bis, layers=layers, can=can, bubbles=bubbles, bowl=bowl,
                drip=drip, rig=rig)


def table_cam(c, f, lens=35, az0=-8, az1=7, push=0.0):
    az = mix(az0, az1, prog(f, c.f0, c.f1))
    a = math.radians(az)
    r = 1.75 - push
    el = math.radians(58)
    pos = (r * math.cos(el) * math.sin(a), -r * math.cos(el) * math.cos(a), 0.05 + r * math.sin(el))
    return pos, (0, 0.0, 0.05)


# --------------------------------------------------------------------------- 2.1 four sugary items drop in


@shot("2.1", S("2.1")["start"], S("2.1")["end"])
def s21(c):
    T = table_scene(c)
    sp = sets2.TABLE_SPOTS
    f_cha = W("2.1", "চা")
    f_bis = W("2.1", "বিস্কুট")
    f_can = W("2.1", "কোল্ড")
    f_mis = W("2.1", "মিষ্টি")
    lands = [f_cha, f_bis, f_can, f_mis]
    cubes = [props.sugar_cube("tcube%d" % i, 0.03, sparkles=False) for i in range(3)]
    crowns = [torus("crown%d" % i, 0.05, 0.006, mat("TeaSplash", "#C8834A", 0.1, coat=1.0), outline=0)
              for i in range(3)]
    for o in cubes + crowns:
        c.track(o)
    cam = c.camera(35, 4.0)
    rng = random.Random(3)

    def upd(f):
        # props drop with bounces (start 4 frames before the word so the first impact lands on it)
        for ob, (x, y), fl in ((T["cup"], sp[0], f_cha), (T["bis"], sp[1], f_bis), (T["can"], sp[2], f_can),
                               (T["bowl"], sp[3], f_mis)):
            st = fl - 4
            z = drop(f, st, 0.9, 0.0, dur=12)
            ob.location = (x, y, z if f >= st else 3.0)
            s = 1.0 if f >= st else 0.0
            xy, zz = sq_land(f, fl, 0.3, 8)
            base = 1.25 if ob is T["cup"] else 1.0
            ob.scale = (s * xy * base, s * xy * base, s * zz * base)
        # biscuit wobble
        for i, l in enumerate(T["layers"]):
            l.rotation_euler = (0.08 * math.sin((f - f_bis) * 0.6 + i) * math.exp(-max(0, f - f_bis) / 10)
                                if f > f_bis else 0, 0, math.radians(i * 25))
        # sugar cubes into the tea + splash crowns + slosh
        for i, (cb, cr) in enumerate(zip(cubes, crowns)):
            t0 = f_cha + 5 + i * 5
            top = Vector((sp[0][0] + 0.01 * i, sp[0][1], 0.65))
            bot = Vector((sp[0][0], sp[0][1], 0.12))
            t = prog(f, t0, t0 + 5)
            cb.location = top.lerp(bot, ease_in(t))
            vis = 1.0 if t0 <= f < t0 + 5 else 0.0
            cb.scale = (vis, vis, vis)
            cb.rotation_euler = (f * 0.3, f * 0.2, 0)
            ct = prog(f, t0 + 5, t0 + 13)
            cr.location = (sp[0][0], sp[0][1], 0.125 + 0.03 * ease_out(ct))
            k = math.sin(math.pi * ct) if 0 < ct < 1 else 0.0
            cr.scale = (0.6 + ct, 0.6 + ct, 2.0 * k + 0.001)
        sl = 0.0
        for i in range(3):
            d = f - (f_cha + 10 + i * 5)
            if d >= 0:
                sl += 0.006 * math.sin(d * 0.9) * math.exp(-d / 8)
        T["tea"].location = (0, 0, 0.095 + sl)
        T["tea"].rotation_euler = (sl * 6, sl * 4, 0)
        # steam
        for i, s in enumerate(T["steam"]):
            ph = ((f * 0.025) + i / len(T["steam"])) % 1.0
            s.location = (0.02 * math.sin(f * 0.1 + i * 2), 0.0, 0.13 + ph * 0.3)
            k = math.sin(math.pi * ph) * (1.0 if f >= f_cha + 3 else 0.0)
            s.scale = (k * 1.2, k * 1.2, k * 1.6)
        # fizz
        for i, b in enumerate(T["bubbles"]):
            ph = ((f - f_can) * 0.06 + i / 8) % 1.0 if f > f_can + 3 else 0
            b.location = (0.03 * math.sin(i * 2.1 + f * 0.2), 0.03 * math.cos(i * 1.7), 0.21 + ph * 0.22)
            k = (1 - ph) if f > f_can + 3 else 0.0
            b.scale = (k, k, k)
        # syrup drip slides down the bowl
        dt = prog(f, f_mis + 8, f_mis + 30)
        T["drip"].location = (-0.115, -0.03, 0.09 - 0.07 * dt)
        dk = 1.0 if f > f_mis + 6 else 0.0
        T["drip"].scale = (dk, dk, dk * (1 + 0.6 * dt))
        # camera: slow orbit, snap zoom on each landing
        lens = 35
        for fl in lands:
            if fl <= f < fl + 10:
                lens = snap_lens(f, fl, 35, 46, back_at=fl + 6)
        pos, tgt = table_cam(c, f)
        # bias aim towards the item that just landed
        aim = Vector(tgt)
        for fl, (x, y) in zip(lands, sp):
            k = math.sin(math.pi * prog(f, fl - 2, fl + 12))
            aim = aim.lerp(Vector((x, y, 0.05)), 0.35 * k)
        cam.set(pos, tuple(aim), lens=lens, fstop=4.0)
    c.on(upd)


# --------------------------------------------------------------------------- 2.2a streams of cubes to the centre


@shot("2.2a", S("2.2")["start"], W("2.2", "প্রচুর") - 1)
def s22a(c):
    T = table_scene(c)
    sp = sets2.TABLE_SPOTS
    for ob, (x, y) in zip((T["cup"], T["bis"], T["can"], T["bowl"]), sp):
        ob.location = (x, y, 0)
    T["cup"].scale = (1.25, 1.25, 1.25)
    f_na = W("2.2", "না")
    f_day = W("2.2", "প্রতিদিন")
    days = ["সোম", "মঙ্গল", "বুধ", "বৃহস্পতি", "শুক্র", "শনি", "রবি", "সোম", "মঙ্গল"]
    cal = props.Calendar("dcal", texts=days, loc=(0.55, 0.55, 0.22), w=0.32, h=0.3)
    cal.root.rotation_euler = (0, 0, math.radians(-15))
    cal.track(c.baker)
    # flying cubes
    rnd = random.Random(8)
    fly = []
    pile_pos = []
    k = 0
    for layer in range(5):
        n = max(1, 12 - layer * 3)
        for j in range(n):
            a = 2 * math.pi * j / n + layer
            r = 0.13 * (1 - layer / 5.5)
            pile_pos.append(Vector((r * math.cos(a) * rnd.uniform(0.6, 1.0), r * math.sin(a) * rnd.uniform(0.6, 1.0),
                                    0.018 + layer * 0.032)))
    for i, p in enumerate(pile_pos):
        src = sp[i % 4]
        launch = f_na + (i * 1.15)
        cb = props.sugar_cube("fc%d" % i, 0.034, sparkles=False)
        fly.append((cb, Vector((src[0], src[1], 0.2)), p, launch, Euler((rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3)))))
        c.track(cb)
    cam = c.camera(35, 4.0)

    def upd(f):
        for cb, a, b, l, r in fly:
            t = prog(f, l, l + 10)
            if f < l:
                cb.scale = (0, 0, 0)
                cb.location = a
                continue
            p = a.lerp(b, t) + Vector((0, 0, 0.35 * math.sin(math.pi * t)))
            cb.location = p
            cb.scale = (1, 1, 1)
            spin = (1 - t) * 8
            cb.rotation_euler = (r.x + spin, r.y + spin * 0.7, r.z)
        for i in range(len(days) - 1):
            cal.tear(f, i, f_day - 3 + i * 2.2, dur=8)
        pos, tgt = table_cam(c, f, push=0.25 * prog(f, c.f0, c.f1))
        lens = snap_lens(f, f_day, 35, 40)
        cam.set(pos, (0, 0.02, 0.08), lens=lens, fstop=4.0)
    c.on(upd)


# --------------------------------------------------------------------------- 2.2b sugar mountain


def sugar_mountain(height=3.2, radius=2.1, cs=0.26, center=(0, 0, 0)):
    base = props.sugar_cube("mcube_src", cs, sparkles=False)
    me = base.data
    rnd = random.Random(4)
    obs = []
    z = cs / 2
    ring = 0
    cx, cy, _ = center
    while z < height:
        r = radius * (1 - z / (height + 0.15))
        n = max(1, int(2 * math.pi * r / (cs * 0.95)))
        for j in range(n):
            a = 2 * math.pi * (j + 0.5 * (ring % 2)) / n
            o = bpy.data.objects.new("mc%d_%d" % (ring, j), me)
            core.link(o)
            rr = r * rnd.uniform(0.9, 1.02)
            o.location = (cx + rr * math.cos(a), cy + rr * math.sin(a), z + rnd.uniform(-0.03, 0.03))
            o.rotation_euler = (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), a + rnd.uniform(-0.4, 0.4))
            core.add_outline(o, 0.008)
            obs.append(o)
        z += cs * 0.82
        ring += 1
    bpy.data.objects.remove(base)
    core.cone("mcore", radius * 0.95, 0.05, height, core.mat("SugarCore", "#F4EEF4", 0.6),
              loc=(cx, cy, height / 2), outline=0)
    top = props.sugar_cube("flagcube", cs * 1.1)
    top.location = (cx, cy, height + cs * 0.3)
    top.rotation_euler = (0.2, 0.3, 0.6)
    return obs, top


@shot("2.2b", W("2.2", "প্রচুর"), S("2.2")["end"])
def s22b(c):
    stage.world("#141C42", 0.5)
    sets.studio(color="#1A1440", spot_col="#E8436F", spot_pos=(0, 3, 2.0), spot_size=3.5)
    obs, top = sugar_mountain(center=(0, 1.6, 0))
    a = c.actor("MC", pos=(0.15, -0.65, 0), P="idle", ex="E3", sweat=1.0)
    a.at(c.f0, P=pose("idle", neck=(-30, 0, 0)), ex="E3", pop=True)
    a.at(c.f1, P=pose("P3", neck=(-34, 0, 0)), ex="E3")
    rig = c.rig("L1", (0.15, -0.6, 0.6), (0.4, -2.0, 0.2), scale=0.8)
    for x in (-2.4, 2.4):
        stage.area("mrim%d" % x, (x, 3.2, 2.0), (0, 1.6, 1.2), "#E8436F", 900, size=2.0)
    stage.area("mtop", (0, 1.6, 5.5), (0, 1.6, 2.5), "#FFC0E0", 300, size=2.0)
    dust = props.Drift("sdust", 50, (-2, -1, 0.2), (2, 2.5, 3.8), "#FFFFFF", 0.012, "dust", seed=2, strength=2.5)
    dust.track(c.baker)
    cam = c.camera(18, 5.6)

    def upd(f):
        t = ease_in_out(prog(f, c.f0 + 4, c.f1))
        z = mix(0.12, 3.6, t)
        y = mix(-2.1, -1.2, t)
        tgt = (mix(0.1, 0.0, t), mix(0.0, 1.6, t), mix(0.75, 3.4, t))
        cam.set((0.45, y, z), tgt, lens=18, fstop=5.6)
        dust.set(f, fall=0.004)
        top.rotation_euler.z = 0.6 + 0.02 * f
    c.on(upd)


# --------------------------------------------------------------------------- 2.3 blood sugar roller coaster


def cart_x(f, f_go, f_peak, f_bottom, f_end):
    if f < f_go:
        return -1.0
    if f < f_peak:
        return mix(-1.0, 1.25, ease_in(prog(f, f_go, f_peak)) * 0.6 + prog(f, f_go, f_peak) * 0.4)
    if f < f_bottom:
        return mix(1.25, 2.05, ease_in(prog(f, f_peak, f_bottom)))
    return mix(2.05, 2.9, ease_out(prog(f, f_bottom, f_end)))


def rail_frame(x, mode="spiky"):
    z = sets2.rail_z(x, mode)
    dz = (sets2.rail_z(x + 0.02, mode) - sets2.rail_z(x - 0.02, mode)) / 0.04
    pitch = math.atan(dz)
    return Vector((x, 0, z + 0.04)), pitch


def rail_set(c, mode="spiky", calm_from=1e9, sign=True):
    stage.world("#141C42", 0.45)
    sets.studio(color="#141C42", spot_col="#2A3A80", floor_grid=True, spot_pos=(3, 3, 2.0), spot_size=4.0)
    sets2.rail(mode, calm_from=calm_from)
    if sign:
        s = empty("sign", (-1.75, 0.05, 0))
        cyl("sign_post", 0.025, 1.1, mat("RailDark", "#2A2E3A", 0.4), parent=s, loc=(0, 0, 0.55), outline=0.004)
        box("sign_board", (0.95, 0.05, 0.3), mat("SignBoard", "#F4F4F8", 0.35), parent=s, loc=(0, 0, 1.2), bevel=0.03,
            outline=0.006)
        text3d("sign_txt", "ব্লাড সুগার", size=0.13, depth=0.02, material=mat("SignText", "#1A1A24", 0.4), parent=s,
               loc=(0.07, -0.035, 1.2), outline=0)
        core.drop_mesh("sign_drop", 0.045, mat("BloodRed", "#E23B3B", 0.15, coat=1.0), parent=s, loc=(-0.38, -0.04, 1.18),
                       outline=0.003)


@shot("2.3", S("2.3")["start"], S("2.3")["end"])
def s23(c):
    rail_set(c)
    f_go = W("2.3", "হঠাৎ") - 6
    f_peak = W("2.3", "আবার") + 4
    f_drop = W("2.3", "ধপ")
    f_bottom = W("2.3", "করে") - 2
    f_wide = W("2.3", "নামে")
    cr, body = sets2.cart("cart")
    c.track(cr)
    a = c.actor("MC", pos=(-0.05, 0, 0.05), P="cart", ex="E8")
    a.mc.root.parent = body
    a.at(f_go, ex="E2")
    a.at(f_go + 10, ex="E3", pop=True, P=pose("cart", shL=(-90, 0, -10), shR=(-90, 0, 10)))
    a.at(f_drop, pos=(-0.05, 0, 0.05), ex="E3")
    a.at(f_drop + 2, pos=(-0.05, 0, 0.2), P=pose("cart", shL=(0, -150, 0), shR=(0, 150, 0)), ex="E3")
    a.at(f_drop + 7, pos=(-0.05, 0, 0.05))
    a.at(f_bottom + 4, ex="E5", P="cart")
    a.rot = [(0, 90)]
    up = props.arrow("uparrow", "#E23B3B", 0.6, 0.05, glow=1.0, loc=(1.25, -0.25, 2.65))
    dn = props.arrow("dnarrow", "#E23B3B", 0.6, 0.05, glow=1.0, loc=(2.2, -0.25, 1.0), rot=(180, 0, 0))
    c.track(up, dn)
    rig = c.rig("L7", (1.0, 0, 1.2), (1.0, -3, 1.2), rim="#E8436F", scale=1.5)
    cam = c.camera(35, 4.0)
    f_up = W("2.3", "বাড়ে")

    def upd(f):
        x = cart_x(f, f_go, f_peak, f_bottom, f_wide + 20)
        p, pitch = rail_frame(x)
        cr.location = p
        cr.rotation_euler = (0, -pitch, 0)
        face = p + Vector((0, 0, 0.75))
        if f < f_drop:
            # side tracking camera, tilting up with the climb
            cp = Vector((x - 0.4, -2.3, p.z + 0.35))
            cam.set(tuple(cp), tuple(face + Vector((0.2, 0, -0.1))), lens=35)
        elif f < f_wide:
            # 18 mm on the cart nose looking back at his face
            fwd = Vector((math.cos(pitch), 0, math.sin(pitch)))
            cp = p + fwd * 0.55 + Vector((0, -0.12, 0.42))
            sh = cam_shake(f, [f_bottom], 1.2, 10)
            cam.set(tuple(cp), tuple(face + Vector((0, 0, 0.12))), lens=18, fstop=5.6, shake=sh)
        else:
            t = prog(f, f_wide, c.f1)
            cam.set((mix(2.4, 2.8, t), -5.2, 2.1), (5.2, 0, 1.0), lens=24, fstop=8)
        s = appear(f, f_up, 8)
        up.scale = (s, s, s)
        up.location = (1.25, -0.25, 2.65 + 0.05 * math.sin(f * 0.3))
        s = appear(f, f_drop + 4, 8)
        dn.scale = (s, s, s)
        rig.pulse(f, [(f_bottom, "red")])
    c.on(upd)


# --------------------------------------------------------------------------- 2.4a office slump (callback source)


def z_letters(c, n=3, base=(0, 0, 1.2)):
    zs = [props.z_letter("zz%d" % i, 0.09) for i in range(n)]
    for z in zs:
        c.track(z)
    return zs


@shot("2.4a", S("2.4")["start"], W("2.4", "মিষ্টির") - 1)
def s24a(c):
    O = sets2.office(bright=0.7)
    a = c.actor("MC", pos=sets2.OFFICE_SEAT, P="type", ex="E7")
    f_jh = W("2.4", "ঝিমুনি")
    a.at(c.f0 + 4, P="type", ex="E5")
    a.at(f_jh, P=pose("slump_sit", hips=(16, 0, 0), neck=(12, 0, 0)), ex="E5", head_extra=(4, 0, 8))
    a.at(c.f1, P=pose("slump_sit", hips=(20, 0, 0), neck=(18, 0, 0)), head_extra=(6, 0, 12), lid_override=0.7)
    zs = z_letters(c)
    O["batt"].track(c.baker)
    c.track(O["minute"], O["hour"])
    rig = c.rig("L4", (0, 0.4, 0.8), sets2.OFFICE_CAM["pos"], scale=0.7)
    rig.key.data.energy *= 0.65
    rig.base["key"] = rig.key.data.energy
    rig.bg.inputs[1].default_value = 0.35
    cam = c.camera(50, 2.8)
    oc = sets2.OFFICE_CAM

    def upd(f):
        t = prog(f, c.f0, c.f1)
        pos = Vector(oc["pos"]).lerp(Vector(oc["tgt"]), 0.12 * ease_in_out(t))
        cam.set(tuple(pos), oc["tgt"], lens=oc["lens"], fstop=oc["fstop"])
        lvl = mix(3.0, 1.0, ease_in_out(prog(f, c.f0 + 6, f_jh + 10)))
        O["batt"].set(f, lvl, blink=True)
        for i, z in enumerate(zs):
            ph = ((f - f_jh + i * 12) / 36.0)
            if ph < 0:
                z.scale = (0, 0, 0)
                continue
            ph = ph % 1.0
            z.location = (0.12 + 0.06 * i + 0.05 * math.sin(ph * 6), 0.42, 1.15 + ph * 0.45)
            k = math.sin(math.pi * ph)
            z.scale = (k, k, k)
            z.rotation_euler = (math.radians(90), 0, math.radians(20 * math.sin(f * 0.1 + i)))
    c.on(upd)


# --------------------------------------------------------------------------- 2.4b fridge pulls him by the bun


def rope_between(ob, a, b, r=0.012):
    d = b - a
    ob.location = (a + b) / 2
    ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    ob.scale = (1, 1, max(0.001, d.length))


@shot("2.4b", W("2.4", "মিষ্টির"), W("2.4", "ওজন") - 1)
def s24b(c):
    K = sets2.kitchen()
    fx, fy, _ = sets2.FRIDGE
    a = c.actor("MC", pos=(-0.35, -0.2, 0), rot=-58, P="idle", ex="E4", drool=1.0)
    a.at(c.f0, pos=(-0.5, -0.3, 0), P=pose("idle", hips=(-16, 0, 0), neck=(-10, 0, 0), sh=(-60, 0, 0)), ex="E4",
         pop=True)
    a.at(c.f1, pos=(-0.05, -0.02, 0), P=pose("idle", hips=(-22, 0, 0), neck=(-12, 0, 0), sh=(-80, -20, 0),
                                             hip=(-20, 0, 0), knee=(10, 0, 0)), ex="E4")
    a.extra["pupil_wobble"] = [(0, 1.0)]
    rope = cyl("rope", 0.012, 1.0, emit_mat("RopePink", "#FF5A8F", 5.0), outline=0.003)
    c.track(rope)
    K["therm"].track(c.baker)
    c.track(K["hinge"])
    c.baker.track(K["light"].data, "energy")
    rig = c.rig("L4", (0, 0, 0.7), (-1.2, -2.0, 0.4))
    cam = c.camera(24, 4.0)

    def upd(f):
        K["hinge"].rotation_euler = (0, 0, math.radians(115 * ease_out(prog(f, c.f0 - 4, c.f0 + 4))))
        K["light"].data.energy = 260
        bpy.context.view_layer.update()
        bun = a.mc.bun_p.matrix_world.translation + Vector((0, 0, 0.06))
        src = Vector((fx - 0.1, fy - 0.1, 0.9))
        rope_between(rope, src, bun)
        lv = mix(0.6, 1.0, ease_out(prog(f, c.f0, c.f0 + 14)))
        K["therm"].set(f, lv, flash=max(0, math.sin(f * 0.8)) if f > c.f0 + 12 else 0)
        t = prog(f, c.f0, c.f1)
        cam.set((mix(-0.95, -0.8, t), mix(-1.25, -1.05, t), 0.3), (0.15, 0.1, 0.72), lens=24, fstop=4.0)
    c.on(upd)


# --------------------------------------------------------------------------- 2.4c bathroom scale (puff + button)


@shot("2.4c", W("2.4", "ওজন"), S("2.4")["end"])
def s24c(c):
    B = sets2.bathroom()
    f0 = c.f0
    f_bara = W("2.4", "বাড়া")
    a = c.actor("MC", pos=(0, 0.35, 0), P="idle", ex="E1")
    a.at(f0, pos=(0, 0.42, 0))
    a.at(f0 + 6, pos=(0, 0.06, 0.08), pop=True)
    a.walk(f0, f0 + 6, cycles=1 / 12, amp=0.6)
    a.at(f_bara - 4, ex="E2", puff=1.0)
    a.at(f_bara + 2, ex="E3", pop=True, puff=1.13)
    a.at(f_bara + 5, puff=1.1)
    a.at(f_bara + 8, puff=1.13)
    a.at(c.f1, puff=1.12, P=pose("idle", sh=(0, -24, 0)))
    btn = sets2.shirt_button("button")
    c.track(btn)
    c.track(B["needle"])
    rig = c.rig("L4", (0, 0.1, 0.6), sets2.SCALE_CAM["pos"], scale=0.7)
    cam = c.camera(35, 4.0)
    sc = sets2.SCALE_CAM

    def upd(f):
        ang = mix(60, -45, ease_out(prog(f, f0 + 6, f_bara + 4)))
        ang += 6 * math.sin(f * 1.3) * math.exp(-max(0, f - f_bara - 4) / 6) if f > f_bara else 0
        B["needle"].rotation_euler = (0, 0, math.radians(ang))
        # button pops off the belly and bounces toward the camera
        fb = f_bara + 3
        start = Vector((0.0, -0.08, 0.62))
        if f < fb:
            btn.scale = (0, 0, 0)
            btn.location = start
        else:
            t = (f - fb)
            x = 0.12 * min(t / 20, 1)
            y = -0.08 - 0.035 * t
            hop = abs(math.sin(t * 0.35)) * 0.25 * math.exp(-t / 14)
            z = max(0.012, 0.62 - 0.02 * t * t if t < 6 else 0.012 + hop)
            btn.location = (x, y, z)
            btn.rotation_euler = (t * 0.5, 0, t * 0.4)
            btn.scale = (1, 1, 1)
        focus_t = ease_in_out(prog(f, fb + 4, fb + 14))
        bpos = btn.location if f >= fb else start
        fd = mix((Vector((0, 0.06, 0.8)) - Vector(sc["pos"])).length, (Vector(bpos) - Vector(sc["pos"])).length,
                 focus_t)
        cam.set(sc["pos"], sc["tgt"], lens=sc["lens"], focus=fd, fstop=2.8)
    c.on(upd)


# --------------------------------------------------------------------------- 2.5a fly into the forehead


@shot("2.5a", S("2.5")["start"], S("2.5")["start"] + 11)
def s25a(c):
    stage.world("#2A1E4A", 0.5)
    sets.studio(color="#2A1E4A", spot_col="#E8436F", spot_pos=(0, 3, 1.2), spot_size=2.0)
    a = c.actor("MC", pos=(0, 0, 0), P="idle", ex="E4", drool=1.0)
    a.extra["pupil_wobble"] = [(0, 1.0)]
    c.rig("L1", (0, 0, 0.95), (0, -1.0, 1.0), rim="#E8436F")
    cam = c.camera(50, 4.0)

    def upd(f):
        t = ease_in(prog(f, c.f0, c.f1 + 1))
        head = Vector((0, 0, 1.0))
        pos = Vector((0.0, -0.9, 1.02)).lerp(Vector((0, -0.05, 1.0)), t)
        cam.set(tuple(pos), tuple(head + Vector((0, 0.2, 0))), lens=50)
    c.on(upd)


# --------------------------------------------------------------------------- 2.5b inside: the brain loves sugar


@shot("2.5b", S("2.5")["start"] + 12, S("2.5")["end"])
def s25b(c):
    H = sets2.headroom()
    br = sets2.Brain("brain", loc=(0, 0.42, 0.62), s=0.3)
    c.track(br.root, br.body, *br.arms.values())
    bucket, cubes = food.popcorn_bucket("bucket", loc=(0.32, 0.18, 0.5))
    offs = []
    for cb in cubes:
        offs.append(Vector(cb.location))
        cb.parent = None
        cb.location = Vector((0.32, 0.18, 0.5)) + Vector(cb.location)
    c.track(bucket, *cubes)
    f_ch = W("2.5", "চিনির")
    f_ov = W("2.5", "অভ্যস্ত")
    bites = [f_ch, f_ch + 8, f_ch + 16, f_ch + 24]
    words = []
    for i in range(len(bites)):
        w = text3d("dopa%d" % i, "ডোপামিন", size=0.06, depth=0.02, bevel=0.003,
                   material=mat("DopaGold", "#F7C948", 0.2, emit="#F7C948", strength=1.5), outline=0.003)
        words.append(w)
        c.track(w)
    bursts = [props.Burst("bb%d" % i, 10, "star", "#F7C948", 0.03, center=(0, 0.2, 0.75), speed=0.03,
                          gravity=0.0003, life=16, seed=i) for i in range(len(bites))]
    for b in bursts:
        b.track(c.baker)
    # ring of three curved arrows
    ring = empty("loop", (0, 0.42, 0.68))
    pk = mat("LoopPink", "#E8436F", 0.2, emit="#E8436F", strength=2.0)
    for i in range(3):
        p = empty("lp%d" % i, parent=ring, rot=(0, 0, i * 120))
        torus("la%d" % i, 0.55, 0.022, pk, parent=p, arc=(0, 95), outline=0.004)
        cone("lh%d" % i, 0.06, 0.0, 0.12, pk, parent=p, loc=(0.55 * math.cos(math.radians(97)),
                                                              0.55 * math.sin(math.radians(97)), 0),
             rot=(-90, 0, 97 + 90), outline=0.004)
    ring.rotation_euler = (math.radians(75), 0, 0)
    c.track(ring)
    cheeks = br.cheeks
    rig = c.rig("L1", (0, 0.4, 0.7), (0, -1.6, 1.0), rim="#E8436F", scale=0.8)
    stage.area("hr_purple", (0, -0.5, 2.6), (0, 0.4, 0.6), "#B48AFF", 200, size=2.0)
    motes = props.Drift("hrd", 30, (-1.2, -0.6, 0.2), (1.2, 1.2, 2.2), "#E8C8FF", 0.008, seed=4)
    motes.track(c.baker)
    cam = c.camera(50, 4.0)
    mouth = Vector((0, 0.42 - 0.27, 0.6))

    def upd(f):
        # bites: right arm brings a cube from the bucket to the mouth
        arm = br.arms[1]
        armL = br.arms[-1]
        reach = 0.0
        for i, b in enumerate(bites):
            k = prog(f, b - 6, b)
            back = prog(f, b, b + 4)
            reach = max(reach, math.sin(math.pi * k * 0.5) * (1 - back))
        arm.rotation_euler = (math.radians(-60 * reach - 10), math.radians(30 * reach), 0)
        armL.rotation_euler = (math.radians(-10), 0, math.radians(-10))
        for i, cb in enumerate(cubes):
            home = Vector((0.32, 0.18, 0.5)) + offs[i]
            if i < len(bites):
                b = bites[i]
                t = prog(f, b - 6, b)
                cb.location = home.lerp(mouth, ease_in_out(t))
                s = 0.0 if f >= b else 1.0
            else:
                cb.location = home
                s = 0.0 if f > f_ov else 1.0
            cb.scale = (s, s, s)
        for i, (b, w, bu) in enumerate(zip(bites, words, bursts)):
            bu.center = mouth + Vector((0, -0.05, 0.05))
            bu.set(f, b)
            t = prog(f, b, b + 24)
            vis = 1.0 if b <= f < b + 24 else 0.0
            w.location = (0.28 * (i % 2 * 2 - 1), 0.25, 0.95 + 0.4 * t)
            k = vis * (1 - t * t) * min(1, (f - b + 1) / 4)
            w.scale = (k, k, k)
        # chewing + happy bounce
        chew = 0.04 * abs(math.sin(f * 0.6)) if bites[0] <= f < bites[-1] + 6 else 0
        br.body.scale = (1 + chew * 0.5, 1 + chew * 0.5, 1 - chew)
        br.body.location = (0, 0, 0.02 * math.sin(f * 0.15))
        # bucket: then flipped upside down and peered into
        tf = ease_in_out(prog(f, f_ov + 4, f_ov + 16))
        bucket.location = vlerp((0.32, 0.18, 0.5), (0.0, 0.05, 1.05), tf)
        bucket.rotation_euler = (math.radians(-160 * tf), 0, 0)
        br.body.rotation_euler = (math.radians(-18 * tf), 0, 0)
        # loop arrows assemble + spin
        s = ease_out(prog(f, f_ov - 4, f_ov + 8))
        ring.scale = (s, s, s)
        ring.rotation_euler = (math.radians(75), 0, -f * 0.08)
        motes.set(f)
        az = mix(-15, 15, ease_in_out(prog(f, c.f0, c.f1)))
        pos = stage.orbit_pos((0, 0.42, 0.7), 2.3, az, 0.3)
        cam.set(pos, (0, 0.42, 0.75), lens=50 if f < f_ov else snap_lens(f, f_ov, 50, 42))
    c.on(upd)
