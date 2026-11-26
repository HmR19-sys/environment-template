"""Sets: bedroom (all lighting variants), studio cyc, table top, office, kitchen, bathroom, etc."""

import math
import random

import bpy
import bmesh
from mathutils import Vector

from .core import (mat, emit_mat, glow_mat, glow_disc, gradient_emit_mat, fade_emit_mat, sphere, hemi, cyl, cone, box,
                   torus, plane, disc, empty, tube_path, text3d, latin_text3d, star_mesh, add_outline, _mesh_obj,
                   hexc, link)
from . import stage

WOOD = "#7A4E2D"
WOOD_D = "#5A3A22"


def M():
    return dict(
        wood=mat("Wood", WOOD, 0.6),
        wood_d=mat("WoodDark", WOOD_D, 0.6),
        plank=mat("Plank", "#5E412B", 0.65),
        rug=mat("Rug", "#5E1A26", 0.9, sheen=0.4),
        gold=mat("RugGold", "#C9A24A", 0.6),
        blanket=mat("Blanket", "#2E3F8F", 0.85, sheen=0.3),
        pillow=mat("Pillow", "#C9CDD6", 0.85, sheen=0.2),
        cream=mat("Cream", "#E9DDB8", 0.6),
        dark=mat("DarkPlastic", "#1E1E28", 0.35),
        brass=mat("Brass", "#C9A24A", 0.3, metal=0.8),
        white=mat("WhitePlastic", "#F4F4F8", 0.4),
        navy=mat("NavyPaint", "#2A3670", 0.7),
    )


def plank_floor(x0, x1, y0, y1, w=0.24, gap=0.012, z=0.0, along="y", m=None):
    m = m or mat("Plank", "#5E412B", 0.65)
    alt = mat("Plank2", "#664730", 0.65)
    obs = []
    if along == "y":
        n = int((x1 - x0) / w) + 1
        for i in range(n):
            x = x0 + i * w + w / 2
            o = box("plank%d" % i, (w - gap, y1 - y0, 0.05), m if i % 2 == 0 else alt, loc=(x, (y0 + y1) / 2, z - 0.025),
                    outline=0, bevel=0.004, seg=1)
            obs.append(o)
    else:
        n = int((y1 - y0) / w) + 1
        for i in range(n):
            y = y0 + i * w + w / 2
            o = box("plank%d" % i, (x1 - x0, w - gap, 0.05), m if i % 2 == 0 else alt, loc=((x0 + x1) / 2, y, z - 0.025),
                    outline=0, bevel=0.004, seg=1)
            obs.append(o)
    # dark gap base
    box("floor_base", (x1 - x0, y1 - y0, 0.02), mat("PlankGap", "#2A1C12", 0.9), loc=((x0 + x1) / 2, (y0 + y1) / 2, z - 0.045),
        outline=0)
    return obs


def wall(name, x0, x1, z0, z1, y, color, rough=0.9, rot_z=0):
    m = mat(name + "_m", color, rough)
    w = plane(name, x1 - x0, z1 - z0, m, loc=((x0 + x1) / 2, y, (z0 + z1) / 2), rot=(90, 0, rot_z))
    return w


def curtain(name, width=0.5, height=1.4, folds=5, amp=0.035, m=None):
    bm = bmesh.new()
    nx, nz = 28, 6
    verts = []
    for j in range(nz + 1):
        row = []
        for i in range(nx + 1):
            u = i / nx
            x = (u - 0.5) * width
            y = amp * math.sin(u * folds * 2 * math.pi) * (0.7 + 0.3 * j / nz)
            z = -height * j / nz
            row.append(bm.verts.new((x, y, z)))
        verts.append(row)
    for j in range(nz):
        for i in range(nx):
            bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]))
    ob = _mesh_obj(name, bm, m, outline=0.006)
    sol = ob.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = 0.015
    ob.modifiers.move(len(ob.modifiers) - 1, 0)
    return ob


def clock_digits(name, s, size, parent, loc, color="#E8B23A", strength=6.0):
    m = emit_mat("ClockDigit_" + color, color, strength)
    return text3d(name, s, size=size, depth=0.006, bevel=0.0, material=m, outline=0, parent=parent, loc=loc)


# ============================================================================ bedroom

BED_X = 0.35
SIT = (BED_X, 0.42, 0.19)  # MC root position when sitting in bed (hips handled by pose)

VARIANTS = {
    "night": dict(wall="#1E2A5A", curtain="#2D4BA8", sky_top="#0E1636", sky_bot="#24306A", lamp=True,
                  clock="১০:৫৯", celestial="moon", hill="#1D3A3A"),
    "storm": dict(wall="#3A4566", curtain="#3A4F8A", sky_top="#4A5570", sky_bot="#6A7590", lamp=False,
                  clock="৭:০০", celestial="none", hill="#2E4A44", rain=True),
    "dawn": dict(wall="#3A4A80", curtain="#4B63B0", sky_top="#5A6FB8", sky_bot="#F2A65A", lamp=False,
                 clock="৬:৩০", celestial="sunlow", hill="#3D6B4A"),
    "day": dict(wall="#6E8FC9", curtain="#5B79C9", sky_top="#7FB2EA", sky_bot="#CFE6F7", lamp=False,
                clock="৭:০০", celestial="sun", hill="#5FAE5A"),
    "gold": dict(wall="#7A97CF", curtain="#6283D0", sky_top="#8CC0F0", sky_bot="#FFF0C8", lamp=False,
                 clock="৭:০০", celestial="sun", hill="#6CBE5E"),
    "golden": dict(wall="#5E6FB0", curtain="#5468B8", sky_top="#7A6AB8", sky_bot="#F7B46A", lamp=True,
                   clock="৬:০০", celestial="sunset", hill="#4E7A4A"),
}


def bedroom(variant="day", rug=True):
    v = VARIANTS[variant]
    mm = M()
    H = {}
    # walls & floor
    wall("backwall", -3.5, 3.5, 0, 4.0, 1.0, v["wall"])
    wall("sidewall", -3.0, 3.0, 0, 4.0, -1.4, v["wall"], rot_z=90)
    bpy.data.objects["sidewall"].location = (-2.7, -1.0, 2.0)
    bpy.data.objects["sidewall"].rotation_euler = (math.radians(90), 0, math.radians(90))
    box("baseboard", (7.0, 0.04, 0.12), mat("Baseboard", "#1A2244", 0.7), loc=(0, 0.98, 0.06), outline=0)
    plank_floor(-3.5, 3.5, -5.0, 1.0)
    # window (behind and to the right of the bed)
    wx, wz, ww, wh = 1.25, 1.55, 0.95, 1.15
    H["window_c"] = Vector((wx, 1.0, wz))
    frame = mat("WinFrame", "#E8D9B0", 0.55)
    for nm, sz, lc in (("wf_t", (ww + 0.1, 0.08, 0.06), (wx, 0.99, wz + wh / 2)),
                       ("wf_b", (ww + 0.16, 0.14, 0.06), (wx, 0.96, wz - wh / 2)),
                       ("wf_l", (0.06, 0.08, wh), (wx - ww / 2, 0.99, wz)),
                       ("wf_r", (0.06, 0.08, wh), (wx + ww / 2, 0.99, wz)),
                       ("wf_v", (0.035, 0.05, wh), (wx, 0.995, wz)),
                       ("wf_h", (ww, 0.05, 0.035), (wx, 0.995, wz + 0.05))):
        box(nm, sz, frame, loc=lc, outline=0.006, bevel=0.008)
    # hole: dark recess behind the window = sky
    sky = gradient_emit_mat("Sky_" + variant, v["sky_bot"], v["sky_top"], 1.0, radial=False)
    sk = plane("sky", 3.0, 2.6, sky, loc=(wx, 1.9, wz), rot=(90, 0, 0))
    sk.rotation_euler = (math.radians(90), math.radians(-90), 0)  # gradient runs along Z
    H["sky"] = sk
    # cut the window opening by placing the wall in pieces: overlay wall pieces around the window
    bpy.data.objects.remove(bpy.data.objects["backwall"])
    wm = mat("backwall_m", v["wall"], 0.9)
    x0, x1 = wx - ww / 2, wx + ww / 2
    z0, z1 = wz - wh / 2, wz + wh / 2
    plane("bw_left", x0 + 3.5, 4.0, wm, loc=((x0 - 3.5) / 2, 1.0, 2.0), rot=(90, 0, 0))
    plane("bw_right", 3.5 - x1, 4.0, wm, loc=((x1 + 3.5) / 2, 1.0, 2.0), rot=(90, 0, 0))
    plane("bw_bot", ww, z0, wm, loc=(wx, 1.0, z0 / 2), rot=(90, 0, 0))
    plane("bw_top", ww, 4.0 - z1, wm, loc=(wx, 1.0, (z1 + 4.0) / 2), rot=(90, 0, 0))
    # window reveal (depth)
    rev = mat("Reveal", "#D8C79C", 0.7)
    box("rev_l", (0.02, 0.3, wh), rev, loc=(x0 - 0.005, 1.15, wz), outline=0)
    box("rev_r", (0.02, 0.3, wh), rev, loc=(x1 + 0.005, 1.15, wz), outline=0)
    box("rev_t", (ww, 0.3, 0.02), rev, loc=(wx, 1.15, z1 + 0.005), outline=0)
    box("rev_b", (ww, 0.3, 0.02), rev, loc=(wx, 1.15, z0 - 0.005), outline=0)
    # landscape outside
    hill = mat("Hill_" + variant, v["hill"], 0.9)
    hill.shadow_method = "NONE"
    sphere("hill1", 1.0, hill, loc=(wx + 0.5, 2.6, z0 - 0.9), scale=(1.6, 0.3, 1.15), outline=0)
    h2m = mat("Hill2_" + variant, v["hill"], 0.9)
    h2m.shadow_method = "NONE"
    sphere("hill2", 1.0, h2m, loc=(wx - 0.9, 2.9, z0 - 1.0),
           scale=(1.5, 0.3, 1.2), outline=0)
    cel = v["celestial"]
    if cel in ("sun", "sunlow", "sunset"):
        sz = {"sun": (0.0, 0.55, 0.26), "sunlow": (-0.15, 0.0, 0.3), "sunset": (0.15, -0.05, 0.3)}[cel]
        col = {"sun": "#F7D24A", "sunlow": "#FFB45A", "sunset": "#FF9F5A"}[cel]
        sunpos = (wx + sz[0], 1.75, wz + sz[1])
        H["sun"] = sphere("sun_disc", sz[2] * 0.7, emit_mat("SunDisc_" + cel, col, 6.0), loc=sunpos, outline=0)
        for i, rr in enumerate((0.42, 0.62, 0.85)):
            g = glow_disc("sunring%d" % i, rr, col, 2.2 - i * 0.6, loc=sunpos, rot=(90, 0, 0))
            g.location.y = 1.7 + i * 0.01
        H["sun_pos"] = Vector(sunpos)
    elif cel == "moon":
        mp = (wx + 0.18, 1.75, wz + 0.3)
        mo = sphere("moon", 0.13, emit_mat("Moon", "#F6E7A8", 5.0), loc=mp, outline=0)
        cut = sphere("moon_cut", 0.12, emit_mat("SkyCut", v["sky_top"], 1.0), loc=(mp[0] + 0.07, 1.73, mp[2] + 0.04),
                     outline=0)
        for i in range(14):
            r = random.Random(i)
            sphere("star%d" % i, 0.008, emit_mat("Star", "#FFFFFF", 4.0),
                   loc=(wx + r.uniform(-0.45, 0.45), 1.8, wz + r.uniform(-0.1, 0.55)), outline=0, seg=8, rings=4)
        g = glow_disc("moonglow", 0.5, "#9FB0FF", 1.2, loc=(mp[0], 1.79, mp[2]), rot=(90, 0, 0))
    if v.get("rain"):
        # streaks on the glass
        gl = mat("RainStreak", "#CFE0FF", 0.05, alpha=0.5, coat=1.0)
        H["rain"] = []
        for i in range(26):
            r = random.Random(100 + i)
            x = wx + r.uniform(-0.45, 0.45)
            z = wz + r.uniform(-0.5, 0.55)
            o = cyl("rain%d" % i, 0.004, r.uniform(0.08, 0.2), gl, loc=(x, 0.97, z), outline=0, seg=6)
            H["rain"].append((o, r.uniform(0.01, 0.03), z))
        glass = mat("Glass", "#AFC2E0", 0.05, alpha=0.18, coat=1.0)
        plane("glass", ww, wh, glass, loc=(wx, 0.985, wz), rot=(90, 0, 0))
    # curtains + rod
    cm = mat("Curtain_" + variant, v["curtain"], 0.85, sheen=0.3)
    rod = cyl("rod", 0.018, ww + 0.9, mm["wood_d"], loc=(wx, 0.9, z1 + 0.14), rot=(0, 90, 0), outline=0.004)
    for s in (-1, 1):
        sphere("rodend%d" % s, 0.035, mm["wood_d"], loc=(wx + s * (ww / 2 + 0.45), 0.9, z1 + 0.14), outline=0.004)
    H["curtains"] = []
    for s in (-1, 1):
        piv = empty("curtP%d" % s, (wx + s * (ww / 2 + 0.12), 0.88, z1 + 0.12))
        c = curtain("curtain%d" % s, 0.34, wh + 0.45, folds=4, m=cm)
        c.parent = piv
        H["curtains"].append(piv)
    # picture frame upper-left
    pf = empty("picture", (-0.75, 0.97, 1.78))
    box("pic_frame", (0.42, 0.04, 0.5), mm["cream"], parent=pf, outline=0.006, bevel=0.01)
    box("pic_in", (0.34, 0.02, 0.42), mat("PicSky", "#33407A", 0.8), parent=pf, loc=(0, -0.015, 0), outline=0)
    mtn = mat("PicMtn", "#24305E", 0.8)
    for dx, h in ((-0.06, 0.2), (0.07, 0.15)):
        cone("mtn%d" % int(dx * 100), 0.12, 0.0, h, mtn, seg=3, parent=pf, loc=(dx, -0.03, -0.21 + h / 2),
             rot=(0, 0, 30), outline=0, scale=(1, 0.08, 1))
    sphere("pic_moon", 0.035, emit_mat("PicMoon", "#F6E7A8", 1.5), parent=pf, loc=(0.08, -0.03, 0.1), outline=0)
    # nightstand
    ns = empty("nightstand", (-0.62, 0.62, 0))
    box("ns_body", (0.56, 0.5, 0.62), mm["wood"], parent=ns, loc=(0, 0, 0.31), bevel=0.02, outline=0.006)
    box("ns_top", (0.62, 0.54, 0.05), mm["wood"], parent=ns, loc=(0, 0, 0.645), bevel=0.012, outline=0.006)
    box("ns_drawer", (0.46, 0.02, 0.2), mm["wood_d"], parent=ns, loc=(0, -0.255, 0.42), bevel=0.01, outline=0.004)
    box("ns_handle", (0.12, 0.03, 0.03), mat("Handle", "#E8B23A", 0.3, metal=0.6), parent=ns, loc=(0, -0.27, 0.42),
        bevel=0.01, outline=0.003)
    box("ns_line", (0.5, 0.01, 0.015), mm["wood_d"], parent=ns, loc=(0, -0.255, 0.2), outline=0)
    # clock
    ck = empty("clock", (-0.78, 0.55, 0.67))
    box("clock_body", (0.3, 0.12, 0.15), mm["dark"], parent=ck, loc=(0, 0, 0.075), bevel=0.03, outline=0.005)
    H["clock_digits"] = clock_digits("clock_txt", v["clock"], 0.075, ck, (0, -0.062, 0.07))
    glow_disc("clockglow", 0.28, "#E8B23A", 1.2, parent=ck, loc=(0, -0.07, 0.08), rot=(90, 0, 0))
    H["clock"] = ck
    # lamp
    lp = empty("lamp", (-0.5, 0.7, 0.67))
    cyl("lamp_base", 0.09, 0.03, mm["brass"], parent=lp, loc=(0, 0, 0.015), outline=0.004, bevel=0.008)
    cyl("lamp_stem", 0.012, 0.32, mm["brass"], parent=lp, loc=(0, 0, 0.17), outline=0.003)
    shade_on = v["lamp"]
    shade_m = mat("Shade_on" if shade_on else "Shade_off", "#F0D27A", 0.7,
                  emit="#F0C060" if shade_on else None, strength=2.5 if shade_on else 0)
    cone("lamp_shade", 0.17, 0.09, 0.2, shade_m, parent=lp, loc=(0, 0, 0.38), outline=0.005)
    if shade_on:
        H["lamp_light"] = stage.point("lamp_bulb", (-0.5, 0.7, 1.0), "#FFC46B", 40, radius=0.08, dist=6)
        sphere("bulb", 0.04, emit_mat("Bulb", "#FFE3A0", 8.0), parent=lp, loc=(0, 0, 0.3), outline=0)
    # bed (headboard against back wall, foot toward camera)
    bed = empty("bed", (BED_X, 0, 0))
    box("headboard", (1.25, 0.08, 1.05), mm["wood"], parent=bed, loc=(0, 0.93, 0.525), bevel=0.04, outline=0.007)
    box("headboard_in", (1.0, 0.03, 0.55), mm["wood_d"], parent=bed, loc=(0, 0.88, 0.6), bevel=0.02, outline=0)
    for s in (-1, 1):
        cyl("post%d" % s, 0.05, 1.12, mm["wood"], parent=bed, loc=(s * 0.62, 0.92, 0.56), outline=0.006, bevel=0.01)
        sphere("postball%d" % s, 0.06, mm["wood"], parent=bed, loc=(s * 0.62, 0.92, 1.14), outline=0.005)
        cyl("footpost%d" % s, 0.045, 0.5, mm["wood"], parent=bed, loc=(s * 0.62, -1.02, 0.25), outline=0.006)
    box("bedframe", (1.24, 1.95, 0.22), mm["wood"], parent=bed, loc=(0, -0.05, 0.2), bevel=0.03, outline=0.007)
    box("footboard", (1.25, 0.07, 0.45), mm["wood"], parent=bed, loc=(0, -1.02, 0.25), bevel=0.03, outline=0.007)
    box("mattress", (1.16, 1.88, 0.16), mat("Mattress", "#E8E8F0", 0.8), parent=bed, loc=(0, -0.05, 0.37),
        bevel=0.06, outline=0.005)
    box("pillow", (0.85, 0.32, 0.18), mm["pillow"], parent=bed, loc=(0, 0.72, 0.52), bevel=0.08, outline=0.006,
        rot=(-18, 0, 0))
    # blanket: rounded slab with soft bulge over legs
    bl = box("blanket", (1.22, 1.32, 0.14), mm["blanket"], parent=bed, loc=(0, -0.36, 0.5), bevel=0.06,
             outline=0.007)
    H["blanket"] = bl
    for sx in (-1, 1):
        sphere("blanket_leg%d" % sx, 1.0, mm["blanket"], parent=bed, loc=(0.09 * sx, -0.3, 0.55),
               scale=(0.1, 0.55, 0.05), outline=0.0)
    box("blanket_fold", (1.24, 0.12, 0.13), mat("BlanketFold", "#3A4DA0", 0.85), parent=bed, loc=(0, 0.27, 0.53),
        bevel=0.05, outline=0.006)
    H["bed"] = bed
    # rug
    if rug:
        rg = empty("rug", (BED_X - 0.1, -1.75, 0.0))
        box("rug_body", (1.9, 1.05, 0.025), mm["rug"], parent=rg, loc=(0, 0, 0.0125), bevel=0.012, outline=0.006)
        for i, (sx, sy, lx, ly) in enumerate(((1.7, 0.03, 0, 0.42), (1.7, 0.03, 0, -0.42), (0.03, 0.87, 0.85, 0),
                                              (0.03, 0.87, -0.85, 0))):
            box("rug_border%d" % i, (sx, sy, 0.03), mm["gold"], parent=rg, loc=(lx, ly, 0.018), outline=0)
        for i, dx in enumerate((-0.55, 0, 0.55)):
            d = torus("rug_dia%d" % i, 0.16, 0.012, mm["gold"], seg=4, mseg=6, parent=rg, loc=(dx, 0, 0.028),
                      rot=(0, 0, 45), outline=0)
            d.scale = (1, 1, 0.5)
        H["rug"] = rg
    return H


# ============================================================================ studio cyc


def studio(color="#141C42", spot_col="#2A3A80", floor_grid=False, grid_col="#2A3670", spot_pos=(0, 3.0, 1.6),
           spot_size=2.4):
    """Navy curved cyclorama with a soft radial glow behind the subject."""
    m = mat("Cyc_" + color, color, 0.85)
    bm = bmesh.new()
    nx, nz = 2, 24
    W, D, Hh, R = 30.0, 12.0, 14.0, 3.0
    pts = []
    for i in range(nz + 1):
        t = i / nz
        if t < 0.4:
            y = -D + (D) * (t / 0.4)
            z = 0.0
        elif t < 0.7:
            a = (t - 0.4) / 0.3 * math.pi / 2
            y = R * math.sin(a)
            z = R - R * math.cos(a)
        else:
            y = R
            z = R + (Hh - R) * (t - 0.7) / 0.3
        pts.append((y + 4.0, z))
    rows = []
    for (y, z) in pts:
        rows.append([bm.verts.new((x, y, z)) for x in (-W / 2, 0, W / 2)])
    for a, b in zip(rows, rows[1:]):
        for i in range(2):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    cyc = _mesh_obj("cyc", bm, m, outline=0)
    g = glow_disc("cyc_spot", spot_size, spot_col, 1.4, loc=(spot_pos[0], 7.0 - 0.05, spot_pos[2]), rot=(90, 0, 0))
    out = {"cyc": cyc, "spot": g}
    if floor_grid:
        gm = emit_mat("Grid_" + grid_col, grid_col, 1.6)
        for i in range(-12, 13):
            box("gx%d" % i, (0.012, 16, 0.004), gm, loc=(i * 0.5, 0, 0.002), outline=0)
        for j in range(-12, 15):
            box("gy%d" % j, (12, 0.012, 0.004), gm, loc=(0, j * 0.5, 0.002), outline=0)
    return out


def pedestal(name, loc, r=0.45, h=0.18, color="#2A3670", top="#3A4A90", glow=None):
    p = empty(name, loc)
    cyl(name + "_body", r, h, mat("Ped_" + color, color, 0.5), parent=p, loc=(0, 0, h / 2), bevel=0.02,
        outline=0.006)
    cyl(name + "_top", r * 0.96, 0.02, mat("PedTop_" + top, top, 0.4), parent=p, loc=(0, 0, h + 0.005), outline=0)
    if glow:
        torus(name + "_ring", r + 0.005, 0.01, emit_mat("PedGlow_" + glow, glow, 4.0), parent=p, loc=(0, 0, h),
              outline=0)
    return p
