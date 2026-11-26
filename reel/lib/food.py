"""Food and tableware props."""

import math
import random

import bpy
from mathutils import Vector

from .core import (mat, emit_mat, glow_disc, sphere, hemi, cyl, cone, box, torus, disc, empty, tube_path, drop_mesh,
                   text3d, hexc)
from . import props
from .sets2 import roshogolla


def teacup(name="cup", loc=(0, 0, 0), s=1.0):
    root = empty(name, loc)
    root.scale = (s, s, s)
    cer = mat("Ceramic", "#FFFFFF", 0.25, coat=0.6)
    cyl(name + "_saucer", 0.13, 0.015, cer, parent=root, loc=(0, 0, 0.008), bevel=0.006, outline=0.004)
    cup = cone(name + "_body", 0.055, 0.075, 0.09, cer, parent=root, loc=(0, 0, 0.06), outline=0.004)
    # interior: tea surface
    tea_p = empty(name + "_teap", (0, 0, 0.095), parent=root)
    cyl(name + "_tea", 0.068, 0.006, mat("Tea", "#8A4B1C", 0.08, coat=1.0), parent=tea_p, outline=0)
    torus(name + "_rim", 0.072, 0.006, cer, parent=root, loc=(0, 0, 0.105), outline=0.003)
    torus(name + "_handle", 0.03, 0.009, cer, parent=root, loc=(0.085, 0, 0.065), rot=(90, 0, 0), outline=0.003)
    steam = []
    sm = mat("Steam", "#FFFFFF", 0.9, alpha=0.35, emit="#FFFFFF", strength=0.3)
    for i in range(4):
        o = sphere(name + "_steam%d" % i, 0.025, sm, parent=root, loc=(0, 0, 0.15), outline=0, seg=12, rings=8)
        steam.append(o)
    root["steam"] = [o.name for o in steam]
    return root, tea_p, steam


def biscuits(name="bisc", loc=(0, 0, 0)):
    root = empty(name, loc)
    bm = mat("Biscuit", "#E3A857", 0.6)
    dot = mat("BiscuitDot", "#A8692E", 0.7)
    sug = emit_mat("SugarGlint", "#FFFFFF", 6.0)
    rnd = random.Random(5)
    layers = []
    for i in range(3):
        p = empty(name + "_l%d" % i, (0, 0, 0.02 + i * 0.036), parent=root, rot=(0, 0, i * 25))
        cyl(name + "_b%d" % i, 0.09, 0.03, bm, parent=p, bevel=0.01, outline=0.004, seg=40)
        for k in range(6):
            a = k * 60 + 15
            sphere(name + "_d%d_%d" % (i, k), 0.007, dot, parent=p,
                   loc=(0.05 * math.cos(math.radians(a)), 0.05 * math.sin(math.radians(a)), 0.014), outline=0, seg=8,
                   rings=4)
        for k in range(8):
            box(name + "_s%d_%d" % (i, k), (0.008, 0.008, 0.008), sug, parent=p,
                loc=(rnd.uniform(-0.06, 0.06), rnd.uniform(-0.06, 0.06), 0.016), rot=(30, 20, k * 40), outline=0)
        layers.append(p)
    return root, layers


def soda_can(name="can", loc=(0, 0, 0)):
    root = empty(name, loc)
    red = mat("CanRed", "#E23B3B", 0.15, metal=0.3, coat=1.0)
    cyl(name + "_body", 0.055, 0.2, red, parent=root, loc=(0, 0, 0.1), bevel=0.01, outline=0.004)
    cyl(name + "_band", 0.0565, 0.035, mat("CanWhite", "#FFFFFF", 0.2, coat=1.0), parent=root, loc=(0, 0, 0.11),
        outline=0, scale=(1, 1, 1))
    cyl(name + "_top", 0.048, 0.008, mat("CanTop", "#C8CDD8", 0.2, metal=1.0), parent=root, loc=(0, 0, 0.202),
        outline=0)
    straw = tube_path(name + "_straw", [(0.01, 0, 0.15), (0.015, 0, 0.3), (0.03, 0, 0.34), (0.08, 0, 0.36)],
                      r=0.007, material=props.stripe_mat("Straw", "#FFFFFF", "#E8436F", 40, axis="Z"), outline=0.003)
    straw.parent = root
    drops = []
    dm = mat("Condense", "#E8F4FF", 0.02, coat=1.0, alpha=0.7)
    rnd = random.Random(11)
    for i in range(14):
        a = rnd.uniform(-1.4, 1.4)
        drops.append(sphere(name + "_cd%d" % i, rnd.uniform(0.003, 0.006), dm, parent=root,
                            loc=(0.056 * math.sin(a), -0.056 * math.cos(a), rnd.uniform(0.03, 0.19)), outline=0,
                            seg=8, rings=4))
    bubbles = []
    bmat = mat("Fizz", "#FFFFFF", 0.1, alpha=0.6, emit="#FFFFFF", strength=1.0)
    for i in range(8):
        bubbles.append(sphere(name + "_fz%d" % i, 0.008, bmat, parent=root, loc=(0, 0, 0.21), outline=0, seg=8,
                              rings=4))
    return root, bubbles


def jilapi(name, r=0.05, parent=None, loc=(0, 0, 0)):
    pts = []
    for i in range(40):
        t = i / 39
        a = t * 3.2 * 2 * math.pi
        rr = r * (0.25 + 0.75 * t)
        pts.append((rr * math.cos(a), rr * math.sin(a), 0.004 * math.sin(a * 2)))
    o = tube_path(name, pts, r=0.011, material=mat("Jilapi", "#F28C28", 0.15, coat=1.0, emit="#F28C28", strength=0.15),
                  outline=0.003)
    o.parent = parent
    o.location = loc
    return o


def sweet_bowl(name="bowl", loc=(0, 0, 0)):
    root = empty(name, loc)
    clay = mat("Clay", "#B5653A", 0.7)
    b = hemi(name + "_b", 0.12, clay, parent=root, keep="bottom", loc=(0, 0, 0.11), scale=(1, 1, 0.75), outline=0.005)
    sol = b.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.012
    b.modifiers.move(len(b.modifiers) - 1, 0)
    cyl(name + "_foot", 0.05, 0.02, clay, parent=root, loc=(0, 0, 0.01), outline=0.004)
    cyl(name + "_syrup", 0.112, 0.006, mat("Syrup", "#F2B04A", 0.05, coat=1.0, alpha=0.85), parent=root,
        loc=(0, 0, 0.085), outline=0)
    balls = []
    for i, (x, y) in enumerate(((-0.04, 0.02), (0.045, 0.025), (0.0, -0.035))):
        balls.append(roshogolla(name + "_r%d" % i, 0.042, loc=(x, y, 0.105), parent=root))
    j = jilapi(name + "_jil", 0.045, parent=root, loc=(0.09, 0.05, 0.125))
    j.rotation_euler = (math.radians(70), 0, math.radians(30))
    drip = drop_mesh(name + "_drip", 0.01, mat("Syrup", "#F2B04A", 0.05), parent=root, loc=(-0.11, -0.03, 0.09),
                     rot=(180, 0, 0), outline=0)
    return root, drip


def fruit_plate(name="fruit", loc=(0, 0, 0)):
    root = empty(name, loc)
    cyl(name + "_plate", 0.2, 0.02, mat("Ceramic", "#FFFFFF", 0.25, coat=0.6), parent=root, loc=(0, 0, 0.01),
        bevel=0.008, outline=0.004)
    # guava halves (green skin, pink inside)
    for i, sx in enumerate((-1, 1)):
        g = hemi(name + "_guava%d" % i, 0.055, mat("GuavaSkin", "#8CCB5E", 0.5), parent=root, keep="bottom",
                 loc=(-0.08 + sx * 0.03, 0.04, 0.075), rot=(0, sx * 60, 0), outline=0.004)
        disc(name + "_gin%d" % i, 0.053, mat("GuavaPink", "#F28CA0", 0.4), parent=g, loc=(0, 0, 0.0005), outline=0)
    banana = tube_path(name + "_banana", [(-0.02, -0.11, 0.04), (0.06, -0.08, 0.06), (0.12, -0.02, 0.06),
                                          (0.14, 0.05, 0.05)], r=0.022, material=mat("Banana", "#FFD84A", 0.5),
                       outline=0.004)
    banana.parent = root
    sphere(name + "_apple", 0.05, mat("Apple", "#E23B3B", 0.25, coat=0.8), parent=root, loc=(0.08, 0.08, 0.07),
           outline=0.004)
    for i in range(4):
        a = math.radians(-120 + i * 25)
        o = sphere(name + "_orange%d" % i, 1.0, mat("Orange", "#F7932A", 0.4), parent=root,
                   loc=(0.0 + 0.04 * math.cos(a), -0.02 + 0.04 * math.sin(a), 0.035), scale=(0.035, 0.014, 0.022),
                   rot=(0, 0, math.degrees(a)), outline=0.003)
    return root


def pudding(name="pudding", loc=(0, 0, 0), s=1.0):
    root = empty(name, loc)
    root.scale = (s, s, s)
    cyl(name + "_plate", 0.15, 0.015, mat("Ceramic", "#FFFFFF", 0.25, coat=0.6), parent=root, loc=(0, 0, 0.008),
        bevel=0.006, outline=0.004)
    body = empty(name + "_body", (0, 0, 0.015), parent=root)
    cone(name + "_custard", 0.09, 0.07, 0.1, mat("Custard", "#F2C46D", 0.3, coat=0.5, sss=0.1), parent=body,
         loc=(0, 0, 0.05), outline=0.004)
    cyl(name + "_caramel", 0.072, 0.014, mat("Caramel", "#8A4B1C", 0.05, coat=1.0), parent=body, loc=(0, 0, 0.104),
        outline=0)
    for i in range(6):
        a = math.radians(i * 60 + 10)
        drop_mesh(name + "_drip%d" % i, 0.012, mat("Caramel", "#8A4B1C", 0.05), parent=body,
                  loc=(0.074 * math.cos(a), 0.074 * math.sin(a), 0.09 - 0.012 * (i % 3)), rot=(180, 0, 0), outline=0)
    return root, body


def water_glass(name="glass", loc=(0, 0, 0)):
    root = empty(name, loc)
    cyl(name + "_g", 0.05, 0.14, mat("GlassCup", "#E6F4FF", 0.03, alpha=0.3, coat=1.0), parent=root,
        loc=(0, 0, 0.07), outline=0.004)
    wp = empty(name + "_wp", (0, 0, 0.005), parent=root)
    cyl(name + "_w", 0.045, 1.0, mat("Water", "#46C8E8", 0.05, alpha=0.75, coat=1.0, emit="#46C8E8", strength=0.2),
        parent=wp, loc=(0, 0, 0.5), outline=0)
    wp.scale = (1, 1, 0.11)
    return root, wp


def protein_plate(name="meal", loc=(0, 0, 0)):
    root = empty(name, loc)
    cyl(name + "_plate", 0.2, 0.02, mat("Ceramic", "#FFFFFF", 0.25, coat=0.6), parent=root, loc=(0, 0, 0.01),
        bevel=0.008, outline=0.004)
    sphere(name + "_white", 1.0, mat("EggWhite", "#FFFFFF", 0.3), parent=root, loc=(-0.07, -0.03, 0.025),
           scale=(0.075, 0.065, 0.012), outline=0.003)
    sphere(name + "_yolk", 0.028, mat("Yolk", "#FFB81C", 0.1, coat=1.0), parent=root, loc=(-0.07, -0.03, 0.035),
           scale=(1, 1, 0.6), outline=0.003)
    hemi(name + "_dalbowl", 0.055, mat("Ceramic", "#FFFFFF", 0.25), parent=root, keep="bottom",
         loc=(0.08, 0.05, 0.07), outline=0.003)
    cyl(name + "_dal", 0.052, 0.006, mat("Dal", "#F2C230", 0.2, coat=0.6), parent=root, loc=(0.08, 0.05, 0.065),
        outline=0)
    sphere(name + "_fish", 1.0, mat("Fish", "#D98A4A", 0.4), parent=root, loc=(0.06, -0.08, 0.03),
           scale=(0.07, 0.03, 0.018), outline=0.003)
    cone(name + "_tail", 0.03, 0.0, 0.04, mat("Fish", "#D98A4A", 0.4), parent=root, loc=(0.14, -0.08, 0.03),
         rot=(0, -90, 0), scale=(1, 0.3, 1), outline=0.003)
    return root


def popcorn_bucket(name="bucket", loc=(0, 0, 0)):
    root = empty(name, loc)
    m = props.stripe_mat("BucketStripe", "#E23B3B", "#FFFFFF", 10.0, axis="X")
    b = cone(name + "_b", 0.07, 0.1, 0.2, m, parent=root, loc=(0, 0, 0.1), outline=0.004, seg=24)
    cubes = []
    for i in range(7):
        r = random.Random(i)
        c = props.sugar_cube(name + "_c%d" % i, 0.035, sparkles=False, parent=root,
                             loc=(r.uniform(-0.05, 0.05), r.uniform(-0.05, 0.05), 0.2 + r.uniform(0, 0.03)),
                             rot=(r.uniform(0, 40), r.uniform(0, 40), r.uniform(0, 90)))
        cubes.append(c)
    return root, cubes
