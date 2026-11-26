"""More sets: table top, office, kitchen, bathroom, brain head-room, blood-sugar rail, park, street, dining."""

import math
import random

import bpy
import bmesh
from mathutils import Vector

from .core import (mat, emit_mat, glow_mat, glow_disc, gradient_emit_mat, sphere, hemi, cyl, cone, box, torus, plane,
                   disc, empty, tube_path, text3d, latin_text3d, star_mesh, drop_mesh, _mesh_obj, hexc, link, clamp,
                   mix)
from . import stage, props
from .sets import plank_floor, wall, curtain, WOOD, WOOD_D

# ============================================================================ checker floor


def checker(name, x0, x1, y0, y1, s, c1, c2, z=0.0, rough=0.5):
    m1 = mat(name + "_a", c1, rough)
    m2 = mat(name + "_b", c2, rough)
    nx = int((x1 - x0) / s)
    ny = int((y1 - y0) / s)
    bm1, bm2 = bmesh.new(), bmesh.new()
    for i in range(nx):
        for j in range(ny):
            bm = bm1 if (i + j) % 2 == 0 else bm2
            xa, ya = x0 + i * s, y0 + j * s
            g = s * 0.02
            vs = [bm.verts.new((xa + g, ya + g, z)), bm.verts.new((xa + s - g, ya + g, z)),
                  bm.verts.new((xa + s - g, ya + s - g, z)), bm.verts.new((xa + g, ya + s - g, z))]
            bm.faces.new(vs)
    _mesh_obj(name + "_1", bm1, m1, smooth=False, outline=0)
    _mesh_obj(name + "_2", bm2, m2, smooth=False, outline=0)
    box(name + "_grout", (x1 - x0, y1 - y0, 0.01), mat(name + "_g", "#8A8478", 0.8), loc=((x0 + x1) / 2, (y0 + y1) / 2, z - 0.006),
        outline=0)


# ============================================================================ table top (2.1 / 2.2)

TABLE_SPOTS = [(-0.2, 0.24), (0.2, 0.24), (-0.2, -0.22), (0.2, -0.22)]  # TL, TR, BL, BR (camera at -Y)


def tabletop():
    wood = mat("Wood", WOOD, 0.6)
    top = box("table", (2.2, 1.6, 0.08), wood, loc=(0, 0, -0.04), bevel=0.02, outline=0.006)
    gm = mat("WoodDark", WOOD_D, 0.6)
    for i in range(-3, 4):
        box("grain%d" % i, (2.1, 0.012, 0.004), gm, loc=(0, i * 0.21, 0.001), outline=0)
    # spot marks (soft circles)
    sm = mat("SpotMark", "#6A4428", 0.7)
    for i, (x, y) in enumerate(TABLE_SPOTS):
        cyl("spot%d" % i, 0.13, 0.003, sm, loc=(x, y, 0.0015), outline=0)
    # hanging lamp
    lamp = empty("hanglamp", (0, 0.05, 1.5))
    cyl("cord", 0.006, 2.0, mat("Cord", "#1A1A24", 0.5), parent=lamp, loc=(0, 0, 1.1), outline=0)
    shade = cone("hshade", 0.32, 0.07, 0.24, mat("HShade", "#E8B23A", 0.35, metal=0.3), parent=lamp,
                 loc=(0, 0, 0.12), outline=0.006)
    sphere("hbulb", 0.06, emit_mat("Bulb", "#FFE3A0", 10.0), parent=lamp, loc=(0, 0, 0.02), outline=0)
    L = stage.spot("lampspot", (0, 0.05, 1.45), (0, 0, 0), "#FFC46B", 55, angle=80, blend=0.6, radius=0.12)
    # dark floor far below + back wall for bokeh
    plane("floor", 20, 20, mat("FloorDark", "#1A1420", 0.9), loc=(0, 0, -0.9))
    wall("kwall", -6, 6, -1, 4, 2.6, "#241C3A")
    for i in range(6):
        r = random.Random(i)
        glow_disc("bok%d" % i, r.uniform(0.15, 0.3), r.choice(["#E8436F", "#FFC46B", "#7C93FF"]), 1.2,
                  loc=(r.uniform(-1.6, 1.6), 2.55, r.uniform(0.2, 1.6)), rot=(90, 0, 0))
    return dict(top=top, lamp=L)


# ============================================================================ office (2.4, 5.3, 6.2)

OFFICE_CAM = dict(pos=(-0.78, -1.75, 0.74), tgt=(0.02, 0.3, 0.8), lens=50, fstop=2.8)
OFFICE_SEAT = (0.0, 0.42, 0.06)  # MC root when seated (hips ~0.36)


def office(bright=1.0, window="#FFE7B0"):
    wallc = "#A9B7D6"
    wall("owall", -4, 4, 0, 3.2, 1.0, wallc)
    plank_floor(-3, 3, -3, 1.0)
    box("obase", (8.0, 0.04, 0.1), mat("Baseboard2", "#6F7FA6", 0.7), loc=(0, 0.98, 0.05), outline=0)
    # window with afternoon sun (right)
    wx, wz = 1.05, 1.45
    fr = mat("WinFrame", "#E8D9B0", 0.55)
    plane("owin_sky", 0.8, 0.9, gradient_emit_mat("OSky", "#FFE9B8", "#8FC0EA", 1.2, radial=False), loc=(wx, 0.99, wz),
          rot=(90, 0, 0))
    bpy.data.objects["owin_sky"].rotation_euler = (math.radians(90), math.radians(-90), 0)
    for nm, sz, lc in (("ow_t", (0.9, 0.06, 0.06), (wx, 0.97, wz + 0.45)), ("ow_b", (0.95, 0.12, 0.06), (wx, 0.95, wz - 0.45)),
                       ("ow_l", (0.06, 0.06, 0.9), (wx - 0.42, 0.97, wz)), ("ow_r", (0.06, 0.06, 0.9), (wx + 0.42, 0.97, wz)),
                       ("ow_v", (0.03, 0.04, 0.9), (wx, 0.975, wz))):
        box(nm, sz, fr, loc=lc, outline=0.005, bevel=0.008)
    glow_disc("osun", 0.35, "#FFE7A0", 1.6, loc=(wx + 0.15, 0.985, wz + 0.15), rot=(90, 0, 0))
    sunl = stage.area("owin_light", (wx, 0.7, wz + 0.3), (0, 0.2, 0.7), window, 90 * bright, size=0.8)
    # wall clock (analog, 3:00)
    ck = empty("wclock", (-0.55, 0.97, 1.62))
    cyl("wc_face", 0.2, 0.04, mat("ClockFace", "#FFFDF5", 0.4), parent=ck, rot=(90, 0, 0), outline=0.006)
    torus("wc_rim", 0.2, 0.025, mat("ClockRim", "#2A2E3A", 0.3), parent=ck, rot=(90, 0, 0), loc=(0, -0.01, 0),
          outline=0.004)
    for i in range(12):
        a = math.radians(i * 30)
        box("wc_t%d" % i, (0.012, 0.01, 0.035 if i % 3 == 0 else 0.02), mat("ClockTick", "#2A2E3A", 0.4), parent=ck,
            loc=(0.16 * math.sin(a), -0.025, 0.16 * math.cos(a)), rot=(0, math.degrees(a), 0), outline=0)
    hm = mat("ClockHand", "#1A1A24", 0.3)
    hp = empty("wc_hour", (0, -0.03, 0), parent=ck, rot=(0, 90, 0))
    box("wc_h", (0.016, 0.008, 0.1), hm, parent=hp, loc=(0, 0, 0.045), outline=0)
    mp = empty("wc_min", (0, -0.035, 0), parent=ck)
    box("wc_m", (0.012, 0.008, 0.15), hm, parent=mp, loc=(0, 0, 0.065), outline=0)
    sphere("wc_c", 0.015, mat("ClockRed", "#E23B3B", 0.3), parent=ck, loc=(0, -0.04, 0), outline=0)
    # shelf + battery
    box("shelf", (0.7, 0.2, 0.04), mat("Wood", WOOD, 0.6), loc=(0.55, 0.88, 1.05), bevel=0.01, outline=0.005)
    batt = props.Battery("obatt", loc=(0.55, 0.85, 1.15), scale=0.38)
    box("book1", (0.06, 0.15, 0.2), mat("Book1", "#E8436F", 0.6), loc=(0.85, 0.88, 1.17), bevel=0.01, outline=0.004)
    box("book2", (0.05, 0.15, 0.17), mat("Book2", "#46C8E8", 0.6), loc=(0.79, 0.88, 1.155), bevel=0.01, outline=0.004)
    # desk
    wood = mat("Wood", WOOD, 0.6)
    desk = empty("desk", (0, 0, 0))
    box("desk_top", (1.3, 0.62, 0.05), wood, parent=desk, loc=(0, 0.0, 0.52), bevel=0.012, outline=0.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("desk_leg%d%d" % (sx, sy), (0.05, 0.05, 0.5), wood, parent=desk, loc=(sx * 0.6, sy * 0.27, 0.25),
                outline=0.005)
    # laptop (lid faces camera, screen faces MC)
    lap = empty("laptop", (0.0, -0.02, 0.545))
    box("lap_base", (0.38, 0.26, 0.022), mat("LapBody", "#5A6070", 0.35, metal=0.4), parent=lap, loc=(0, 0.02, 0.011),
        bevel=0.008, outline=0.004)
    hinge = empty("lap_hinge", (0, -0.11, 0.02), parent=lap, rot=(-100, 0, 0))
    box("lap_lid", (0.38, 0.016, 0.25), mat("LapBody", "#5A6070", 0.35, metal=0.4), parent=hinge, loc=(0, 0, 0.125),
        bevel=0.008, outline=0.004)
    box("lap_screen", (0.34, 0.004, 0.21), emit_mat("Screen", "#BFD8FF", 1.8), parent=hinge, loc=(0, 0.01, 0.125),
        outline=0)
    sl = stage.point("screenlight", (0.0, 0.05, 0.7), "#9CC0FF", 1.5, radius=0.2, shadow=False, dist=1.2)
    # mug + plant
    cyl("mug", 0.045, 0.1, mat("Mug", "#E8436F", 0.4), loc=(-0.45, -0.05, 0.595), outline=0.004)
    torus("mug_h", 0.03, 0.008, mat("Mug", "#E8436F", 0.4), loc=(-0.495, -0.05, 0.6), rot=(90, 0, 0), outline=0.003)
    cyl("pot", 0.06, 0.1, mat("Pot", "#C8683A", 0.6), loc=(0.48, 0.12, 0.6), outline=0.004)
    sphere("plant", 0.1, mat("Leaf", "#3DBE6B", 0.6), loc=(0.48, 0.12, 0.72), outline=0.004)
    # chair
    cm = mat("Chair", "#2F6F73", 0.5)
    box("ch_seat", (0.42, 0.4, 0.06), cm, loc=(0, 0.45, 0.33), bevel=0.02, outline=0.005)
    box("ch_back", (0.42, 0.06, 0.42), cm, loc=(0, 0.66, 0.6), bevel=0.02, outline=0.005)
    cyl("ch_post", 0.025, 0.3, mat("Metal", "#8A90A0", 0.3, metal=0.8), loc=(0, 0.45, 0.16), outline=0.003)
    return dict(batt=batt, clock=ck, hour=hp, minute=mp, sun=sunl, laptop=lap)


# ============================================================================ kitchen (2.4, 3.2)

FRIDGE = (0.85, 0.55, 0)


def kitchen(day=True):
    wall("kwall", -4, 4, 0, 3.2, 1.0, "#F2E6C2" if day else "#9C8E70")
    # wall tile lines
    tl = mat("TileLine", "#E0D2A8", 0.6)
    for i in range(1, 8):
        box("ktl%d" % i, (8, 0.005, 0.01), tl, loc=(0, 0.995, 0.85 + i * 0.12), outline=0)
    checker("kfloor", -3.0, 3.0, -3.0, 1.0, 0.3, "#E9E2D0", "#CBBFA5")
    # counter left
    box("counter", (1.0, 0.55, 0.82), mat("Cabinet", "#5B79C9", 0.5), loc=(-0.75, 0.68, 0.41), bevel=0.02,
        outline=0.006)
    box("counter_top", (1.06, 0.6, 0.05), mat("CounterTop", "#F4F4F8", 0.3), loc=(-0.75, 0.68, 0.845), bevel=0.012,
        outline=0.005)
    for i in range(2):
        box("cab_line%d" % i, (0.02, 0.01, 0.6), mat("CabLine", "#4A64A8", 0.5), loc=(-0.75 + (i - 0.5) * 0.48, 0.4, 0.42),
            outline=0)
    therm = props.Thermometer("kthermo", loc=(-0.6, 0.62, 0.98), h=0.42, scale=0.55)
    # mint fridge
    fx, fy, _ = FRIDGE
    fm = mat("Fridge", "#8FD9C1", 0.35, coat=0.4)
    box("fr_body", (0.68, 0.6, 1.5), fm, loc=(fx, fy + 0.05, 0.78), bevel=0.06, outline=0.007)
    box("fr_in", (0.58, 0.04, 1.36), mat("FridgeIn", "#F6E6EE", 0.6), loc=(fx, fy - 0.235, 0.78), outline=0)
    for i, z in enumerate((0.45, 0.8, 1.15)):
        box("fr_shelf%d" % i, (0.56, 0.4, 0.015), mat("Glass", "#DDEEFF", 0.1, alpha=0.6), loc=(fx, fy + 0.0, z),
            outline=0)
    hinge = empty("fr_hinge", (fx + 0.34, fy - 0.26, 0.78))
    box("fr_door", (0.68, 0.07, 1.48), fm, parent=hinge, loc=(-0.34, -0.03, 0), bevel=0.05, outline=0.007)
    box("fr_handle", (0.04, 0.05, 0.35), mat("Handle", "#E8B23A", 0.3, metal=0.6), parent=hinge,
        loc=(-0.6, -0.09, 0.2), bevel=0.015, outline=0.004)
    inner = stage.area("fr_light", (fx, fy - 0.1, 1.3), (fx, fy - 1.5, 0.3), "#FF6FA0", 0.0, size=0.5)
    # cake slice with face (middle shelf) and roshogolla character
    cake = cake_slice("cake", loc=(fx - 0.1, fy - 0.08, 0.815))
    rosh = roshogolla("roshc", 0.07, loc=(fx + 0.15, fy - 0.08, 0.53), face_on=True)
    # door frame (left) to grip
    dfm = mat("Wood", WOOD, 0.6)
    for sx, x in (("a", -1.55), ("b", -1.55)):
        pass
    box("df_l", (0.1, 0.12, 2.1), dfm, loc=(-1.55, 0.2, 1.05), bevel=0.015, outline=0.006)
    box("df_t", (0.9, 0.12, 0.1), dfm, loc=(-1.95, 0.2, 2.1), bevel=0.015, outline=0.006)
    # window glow on the wall
    plane("kwin", 0.7, 0.6, gradient_emit_mat("KSky", "#FFF3D6", "#9FCBF0", 1.1, radial=False), loc=(-0.75, 0.995, 1.55),
          rot=(90, 0, 0))
    bpy.data.objects["kwin"].rotation_euler = (math.radians(90), math.radians(-90), 0)
    return dict(hinge=hinge, light=inner, therm=therm, cake=cake, rosh=rosh)


def cake_slice(name, s=0.16, loc=(0, 0, 0), face_on=True):
    root = empty(name, loc)
    sponge = mat("Sponge", "#F2D29B", 0.7)
    cream = mat("CreamPink", "#F7A8C4", 0.4, coat=0.3)
    bm = bmesh.new()
    pts = [(0, 0.0), (-s * 0.55, -s), (s * 0.55, -s)]
    for z0, z1, m in ((0, 0.04, 0), (0.04, 0.055, 1), (0.055, 0.1, 0), (0.1, 0.125, 1)):
        pass
    bm.free()
    # wedge from a 3-sided cylinder, layered
    for i, (z, h, m) in enumerate(((0.025, 0.05, sponge), (0.058, 0.016, cream), (0.09, 0.05, sponge),
                                   (0.122, 0.018, cream))):
        o = cyl(name + "_l%d" % i, s * 0.6, h, m, seg=3, parent=root, loc=(0, 0, z), rot=(0, 0, 90), outline=0.004,
                scale=(1.0, 1.0, 1))
    sphere(name + "_cherry", 0.022, mat("Cherry", "#E23B3B", 0.15, coat=1.0), parent=root, loc=(-0.02, 0, 0.15),
           outline=0.003)
    glow_disc(name + "_glow", 0.25, "#FF8FB8", 1.4, parent=root, loc=(0, 0.08, 0.08), rot=(90, 0, 0))
    if face_on:
        props.face(name + "_f", root, s=0.12, y=-s * 0.32, z=0.07, cheeks="#FF8FB8")
    arms = []
    for sx in (-1, 1):
        a = empty(name + "_arm%d" % sx, (sx * 0.08, -0.02, 0.07), parent=root)
        cyl(name + "_armm%d" % sx, 0.008, 0.06, sponge, parent=a, loc=(0, 0, 0.03), outline=0.002)
        sphere(name + "_hand%d" % sx, 0.013, sponge, parent=a, loc=(0, 0, 0.065), outline=0.002)
        arms.append(a)
    root["arms"] = [a.name for a in arms]
    return root


def roshogolla(name, r=0.06, loc=(0, 0, 0), face_on=False, parent=None):
    root = empty(name, loc, parent=parent)
    sphere(name + "_ball", r, mat("Rosh", "#FFF8EE", 0.12, coat=1.0, sss=0.2), parent=root, outline=0.003,
           scale=(1, 1, 0.92))
    if face_on:
        props.face(name + "_f", root, s=r * 1.6, y=-r * 0.95, z=0.0, cheeks="#FF8FB8")
        for sx in (-1, 1):
            a = empty(name + "_arm%d" % sx, (sx * r * 0.95, 0, 0), parent=root)
            cyl(name + "_armm%d" % sx, r * 0.12, r * 0.7, mat("Rosh", "#FFF8EE", 0.12), parent=a, loc=(0, 0, r * 0.35),
                outline=0.002)
    return root


# ============================================================================ bathroom scale (2.4)

SCALE_CAM = dict(pos=(0.25, -1.35, 0.95), tgt=(0.0, 0.0, 0.42), lens=35)


def bathroom():
    checker("bfloor", -3.0, 3.0, -3.0, 1.2, 0.25, "#DDE8F2", "#B8CCE0")
    wall("bwall", -4, 4, 0, 3, 1.2, "#9CC3D9")
    tl = mat("BTile", "#8AB4CC", 0.5)
    for i in range(1, 12):
        box("btl%d" % i, (8, 0.005, 0.008), tl, loc=(0, 1.195, i * 0.25), outline=0)
    for i in range(-12, 13):
        box("btv%d" % i, (0.008, 0.005, 3), tl, loc=(i * 0.25, 1.195, 1.5), outline=0)
    box("towelbar", (0.8, 0.03, 0.03), mat("Chrome", "#D8DEE8", 0.15, metal=1.0), loc=(-0.9, 1.15, 1.2), outline=0.003)
    box("towel", (0.5, 0.04, 0.6), mat("Towel", "#E8436F", 0.9), loc=(-0.9, 1.13, 0.95), bevel=0.02, outline=0.005)
    sc = empty("scale", (0, 0, 0))
    chrome = mat("Chrome", "#D8DEE8", 0.15, metal=1.0)
    cyl("sc_base", 0.34, 0.07, chrome, parent=sc, loc=(0, 0, 0.035), bevel=0.02, outline=0.005, seg=48)
    cyl("sc_top", 0.31, 0.012, mat("ScaleTop", "#F4F6FA", 0.3), parent=sc, loc=(0, 0, 0.074), outline=0, seg=48)
    # dial on the front, tilted up
    dial = empty("sc_dial", (0, -0.2, 0.085), parent=sc, rot=(-15, 0, 0))
    cyl("sc_dface", 0.11, 0.01, mat("DialFace", "#FFFFFF", 0.3), parent=dial, outline=0.004, seg=48)
    torus("sc_drim", 0.11, 0.012, chrome, parent=dial, outline=0.003, seg=48)
    for i, (a0, a1, c) in enumerate(((200, 260, "#3DBE6B"), (260, 300, "#FFD23F"), (300, 340, "#E23B3B"))):
        torus("sc_zone%d" % i, 0.085, 0.012, mat("Zone_" + c, c, 0.4, emit=c, strength=0.3), parent=dial,
              arc=(a0, a1), loc=(0, 0, 0.006), outline=0, scale=(1, 1, 0.3))
    needle = empty("sc_needle", (0, 0, 0.012), parent=dial)
    box("sc_nd", (0.008, 0.09, 0.006), mat("Needle", "#E23B3B", 0.3), parent=needle, loc=(0, 0.045, 0), outline=0)
    sphere("sc_nc", 0.012, mat("Needle", "#E23B3B", 0.3), parent=needle, outline=0)
    return dict(scale=sc, needle=needle, dial=dial)


def shirt_button(name, r=0.018, **kw):
    root = empty(name, **kw)
    cyl(name + "_b", r, r * 0.35, mat("Button", "#5A6178", 0.4), parent=root, rot=(90, 0, 0), outline=0.002)
    for i in range(4):
        a = math.radians(45 + i * 90)
        cyl(name + "_h%d" % i, r * 0.15, r * 0.4, mat("ButtonHole", "#1A1A24", 0.5), parent=root,
            loc=(r * 0.35 * math.cos(a), -0.001, r * 0.35 * math.sin(a)), rot=(90, 0, 0), outline=0)
    return root


# ============================================================================ brain head room (2.5)


def headroom():
    pm = mat("HeadRoom", "#2A1E4A", 0.85)
    plane("hr_floor", 8, 8, mat("HRFloor", "#3A2660", 0.9), loc=(0, 0, 0))
    wall("hr_back", -4, 4, 0, 4, 1.6, "#2A1E4A")
    for sx in (-1, 1):
        w = plane("hr_side%d" % sx, 6, 4, pm, loc=(sx * 2.0, -1.0, 2.0), rot=(90, 0, 90))
        c = curtain("hr_curt%d" % sx, 0.8, 2.6, folds=5, m=mat("Velvet", "#7A1E3A", 0.8, sheen=0.5))
        c.location = (sx * 1.55, 1.45, 2.7)
    box("hr_screenframe", (2.4, 0.05, 1.3), mat("ScreenFrame", "#1A1230", 0.6), loc=(0, 1.58, 1.85), outline=0.006)
    plane("hr_screen", 2.2, 1.1, gradient_emit_mat("HRScreen", "#FFB8D8", "#7A4AA8", 1.0), loc=(0, 1.55, 1.85),
          rot=(90, 0, 0))
    # carpet
    cyl("hr_rug", 1.2, 0.01, mat("HRRug", "#5A2A7A", 0.9), loc=(0, 0.1, 0.005), outline=0)
    # armchair
    vel = mat("ChairRed", "#A3243B", 0.75, sheen=0.6)
    ch = empty("armchair", (0, 0.45, 0))
    box("ac_seat", (0.85, 0.65, 0.2), vel, parent=ch, loc=(0, 0, 0.3), bevel=0.06, outline=0.007)
    box("ac_back", (0.85, 0.2, 0.75), vel, parent=ch, loc=(0, 0.26, 0.65), bevel=0.08, outline=0.007)
    for sx in (-1, 1):
        box("ac_arm%d" % sx, (0.16, 0.62, 0.4), vel, parent=ch, loc=(sx * 0.42, 0.0, 0.42), bevel=0.06, outline=0.007)
    box("ac_base", (0.8, 0.6, 0.2), mat("WoodDark", WOOD_D, 0.6), parent=ch, loc=(0, 0, 0.1), outline=0.006)
    return dict(chair=ch)


class Brain:
    """Cute pink brain with dot eyes, small smile, little arms and legs."""

    def __init__(self, name="brain", loc=(0, 0, 0), s=0.32):
        self.root = empty(name, loc)
        self.body = empty(name + "_body", parent=self.root)
        pk = mat("BrainPink", "#F29BB8", 0.25, coat=0.8, sss=0.1)
        fold = mat("BrainFold", "#D9789A", 0.3, coat=0.6)
        sphere(name + "_lobe", s, pk, parent=self.body, loc=(0, 0, 0), scale=(1.15, 0.85, 0.9), outline=0.006,
               seg=40, rings=20)
        # folds: curvy tubes over the surface
        rnd = random.Random(2)
        for i in range(16):
            pts = []
            a0 = rnd.uniform(-2.6, 2.6)
            el0 = rnd.uniform(0.15, 0.9)
            for k in range(7):
                a = a0 + 0.22 * k
                el = el0 + 0.18 * math.sin(k * 1.3 + i)
                pts.append((s * 1.16 * math.cos(el) * math.sin(a), -s * 0.86 * math.cos(el) * math.cos(a),
                            s * 0.83 * math.sin(el)))
            tube_path(name + "_fold%d" % i, pts, r=s * 0.03, material=fold, outline=0).parent = self.body
        box(name + "_split", (0.012, s * 1.4, s * 0.1), fold, parent=self.body, loc=(0, 0, s * 0.78), outline=0)
        self.eyes, self.smile = props.face(name + "_f", self.body, s=s * 0.9, y=-s * 0.84, z=-s * 0.1,
                                           cheeks="#FF6FA0")
        self.cheeks = [o for o in bpy.data.objects if o.name.startswith(name + "_f_ck")]
        self.arms = {}
        for sx in (-1, 1):
            a = empty(name + "_arm%d" % sx, (sx * s * 0.95, -s * 0.2, -s * 0.25), parent=self.body)
            cyl(name + "_armm%d" % sx, s * 0.06, s * 0.45, pk, parent=a, loc=(0, 0, -s * 0.22), outline=0.004)
            sphere(name + "_hand%d" % sx, s * 0.1, pk, parent=a, loc=(0, 0, -s * 0.46), outline=0.004)
            self.arms[sx] = a
            lg = empty(name + "_leg%d" % sx, (sx * s * 0.35, -s * 0.1, -s * 0.6), parent=self.body)
            cyl(name + "_legm%d" % sx, s * 0.07, s * 0.4, pk, parent=lg, loc=(0, 0, -s * 0.2), outline=0.004)
            sphere(name + "_foot%d" % sx, s * 0.11, pk, parent=lg, loc=(0, -s * 0.05, -s * 0.42), outline=0.004,
                   scale=(1, 1.4, 0.7))


# ============================================================================ blood sugar rail (2.3 / 3.1 / 4.5)

SPIKES = [(1.25, 1.75, 0.38), (2.05, -0.62, 0.3), (3.4, 1.35, 0.33), (4.1, -0.55, 0.28), (5.3, 1.6, 0.35),
          (6.0, -0.6, 0.3), (7.2, 1.3, 0.32), (7.9, -0.55, 0.28), (9.0, 1.5, 0.35), (9.7, -0.55, 0.28)]


def rail_z(x, mode="spiky", calm_from=1e9):
    """Height of the rail centreline at x."""
    base = 0.85
    spiky = base
    for c, a, w in SPIKES:
        d = (x - c) / w
        if a > 0:  # sharp spike: fast rise, fast fall
            spiky += a * math.exp(-d * d * (1.6 if d > 0 else 1.0))
        else:
            spiky += a * math.exp(-d * d)
    calm = base + 0.12 * math.sin(x * 2.2)
    if mode == "spiky":
        return spiky
    if mode == "calm":
        return calm
    t = clamp((x - calm_from) / 1.5)
    t = t * t * (3 - 2 * t)
    return spiky * (1 - t) + calm * t


def rail(mode="spiky", x0=-2.0, x1=10.5, calm_from=1e9, color_a="#E8436F", color_b="#46C8E8", supports=True,
         name="rail"):
    pts = []
    n = int((x1 - x0) / 0.06)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        pts.append((x, 0, rail_z(x, mode, calm_from)))
    if mode == "transition":
        m = props.ramp_mat("RailRamp", color_a, color_b, axis="X", lo=calm_from - 0.3, hi=calm_from + 1.8, emit=0.6)
    else:
        col = color_a if mode == "spiky" else color_b
        m = mat("Rail_" + col, col, 0.15, coat=1.0, emit=col, strength=0.6)
    r = tube_path(name, pts, r=0.045, material=m, outline=0.008, res=2, bevel_res=3)
    # side guide rails
    dark = mat("RailDark", "#2A2E3A", 0.4, metal=0.5)
    if supports:
        for i in range(int((x1 - x0) / 0.5) + 1):
            x = x0 + i * 0.5
            z = rail_z(x, mode, calm_from)
            cyl("%s_sup%d" % (name, i), 0.018, z, dark, loc=(x, 0.0, z / 2), outline=0.004, seg=10)
    return r


def cart(name="cart"):
    root = empty(name)
    body = empty(name + "_body", parent=root)
    y = mat("CartYellow", "#FFD23F", 0.25, coat=0.8)
    box(name + "_b", (0.56, 0.4, 0.2), y, parent=body, loc=(0, 0, 0.15), bevel=0.06, outline=0.006)
    box(name + "_in", (0.44, 0.3, 0.05), mat("CartIn", "#7A2030", 0.6), parent=body, loc=(0, 0, 0.235), outline=0)
    box(name + "_bar", (0.06, 0.42, 0.05), mat("CartBar", "#E23B3B", 0.3, coat=0.6), parent=body, loc=(0.16, 0, 0.33),
        bevel=0.02, outline=0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(name + "_w%d%d" % (sx, sy), 0.06, 0.04, mat("Wheel", "#2A2E3A", 0.4), parent=body,
                loc=(sx * 0.18, sy * 0.22, 0.05), rot=(90, 0, 0), outline=0.004)
    sphere(name + "_light", 0.035, emit_mat("CartLight", "#FFF2C0", 6), parent=body, loc=(0.29, 0, 0.17), outline=0)
    return root, body


# ============================================================================ outdoor: park + street


def park(day=True):
    grass = mat("Grass", "#4FB45E", 0.85)
    plane("ground", 60, 60, grass, loc=(0, 10, 0))
    bm = bmesh.new()
    # curving path
    pts = []
    for i in range(60):
        t = i / 59
        pts.append(Vector((1.2 * math.sin(t * 3.0), -3 + t * 30, 0.005)))
    path_m = mat("Path", "#E3C68E", 0.8)
    for a, b in zip(pts, pts[1:]):
        d = (b - a).normalized()
        nrm = Vector((-d.y, d.x, 0)) * 0.6
        bm.faces.new([bm.verts.new(a - nrm), bm.verts.new(a + nrm), bm.verts.new(b + nrm), bm.verts.new(b - nrm)])
    _mesh_obj("path", bm, path_m, smooth=False, outline=0)
    rnd = random.Random(7)
    trunk = mat("Trunk", "#7A4E2D", 0.7)
    canopies = [mat("Canopy", "#3DBE6B", 0.6), mat("Canopy2", "#36A85E", 0.6), mat("Canopy3", "#55C978", 0.6)]
    trees = []
    for i in range(22):
        side = -1 if i % 2 == 0 else 1
        y = -2 + i * 1.3 + rnd.uniform(-0.3, 0.3)
        x = side * rnd.uniform(1.6, 3.6) + 1.2 * math.sin(((y + 3) / 30) * 3.0)
        h = rnd.uniform(0.9, 1.5)
        t = empty("tree%d" % i, (x, y, 0))
        cyl("trunk%d" % i, 0.06, h, trunk, parent=t, loc=(0, 0, h / 2), outline=0.005)
        sphere("canopy%d" % i, rnd.uniform(0.45, 0.65), canopies[i % 3], parent=t, loc=(0, 0, h + 0.3), outline=0.007)
        trees.append(t)
    for i in range(10):
        sphere("bush%d" % i, rnd.uniform(0.18, 0.3), canopies[(i + 1) % 3],
               loc=(rnd.choice((-1, 1)) * rnd.uniform(0.9, 1.4), -1 + i * 2.6, 0.12), outline=0.006,
               scale=(1.3, 1, 0.8))
    # sky backdrop
    sky = plane("parksky", 80, 30, gradient_emit_mat("ParkSky", "#A8D0FF", "#3F78D8", 1.3, radial=False),
                loc=(0, 40, 10), rot=(90, 0, 0))
    sky.rotation_euler = (math.radians(90), math.radians(-90), 0)
    sky.scale = (1, 1, 1)
    cm = mat("CloudW", "#FFFFFF", 0.9)
    for i in range(8):
        c = empty("cloud%d" % i, (rnd.uniform(-14, 14), rnd.uniform(25, 34), rnd.uniform(4, 9)))
        for k in range(4):
            sphere("cl%d_%d" % (i, k), rnd.uniform(0.8, 1.4), cm, parent=c, loc=(k * 1.0 - 1.5, 0, rnd.uniform(0, 0.5)),
                   outline=0.0)
    return dict(trees=trees)


def street():
    plane("road", 8, 80, mat("Road", "#2A2C38", 0.8), loc=(1.5, 10, 0))
    box("sidewalk", (2.0, 80, 0.08), mat("Sidewalk", "#5A5E70", 0.8), loc=(-0.6, 10, 0.04), outline=0)
    for i in range(30):
        box("dash%d" % i, (0.08, 0.8, 0.005), emit_mat("RoadLine", "#E8D9A0", 0.8), loc=(2.6, -6 + i * 2.5, 0.003),
            outline=0)
    lamps = []
    bm = mat("Building", "#1E2450", 0.8)
    win = emit_mat("BWin", "#FFD27A", 2.5)
    rnd = random.Random(3)
    for i in range(12):
        y = -6 + i * 3.0
        lp = empty("lamp%d" % i, (-1.4, y, 0))
        cyl("lpole%d" % i, 0.04, 2.2, mat("Pole", "#2A2E3A", 0.4, metal=0.5), parent=lp, loc=(0, 0, 1.1), outline=0.005)
        sphere("lbulb%d" % i, 0.13, emit_mat("StreetBulb", "#FFE3A0", 8), parent=lp, loc=(0, 0, 2.25), outline=0.004)
        cone("lcap%d" % i, 0.16, 0.03, 0.08, mat("Pole", "#2A2E3A", 0.4), parent=lp, loc=(0, 0, 2.38), outline=0.004)
        stage.point("lpt%d" % i, (-1.4, y, 2.1), "#FFC46B", 120, radius=0.15, dist=5)
        lamps.append(lp)
        h = rnd.uniform(3, 6)
        b = box("bld%d" % i, (2.2, 2.6, h), bm, loc=(-3.2, y, h / 2), outline=0.006)
        for k in range(int(h / 0.9)):
            for j in range(2):
                if rnd.random() < 0.6:
                    box("bw%d_%d_%d" % (i, k, j), (0.02, 0.35, 0.4), win, loc=(-2.09, y - 0.5 + j * 1.0, 0.8 + k * 0.9),
                        outline=0)
    return dict(lamps=lamps)
