"""Shared shot builders: stage opening (calendar tear + journey bar), rail ride."""

import math

import bpy
from mathutils import Vector

from ..lib import core, stage, sets, sets2, props
from ..lib.core import ease_in_out, ease_out, prog, clamp, mix, hexc
from .base import snap_lens, drop, appear, vlerp

STAGE_FILL = [0.1, 0.3, 0.5, 0.7, 0.9]


def stage_open(c, prev_text, new_text, node, color, gold=False, gauges=None, tear_at=None, lens=(50, 58)):
    """T2 calendar tear revealing the new stage + journey bar filling to `node` (0-based)."""
    stage.world("#141C42", 0.5)
    sets.studio(spot_col="#3A4FA0" if not gold else "#B08A2A", spot_pos=(0, 3, 1.3))
    cal = props.Calendar("cal", texts=[prev_text, new_text], loc=(0, 0, 0.95), w=0.95, h=1.0, gold=gold)
    cal.track(c.baker)
    c.track(cal.root)
    jb = props.JourneyBar("jb", loc=(0, -0.25, 1.85), length=1.0)
    jb.track(c.baker)
    c.track(jb.root)
    tear = tear_at if tear_at is not None else c.f0 + 1
    extras = {}
    if gauges:
        th = props.Thermometer("th", loc=(-0.78, -0.3, 0.2), h=0.55, scale=0.9)
        bt = props.Battery("bt", loc=(0.78, -0.3, 0.45), scale=0.55, rot=(0, -90, 0))
        th.track(c.baker)
        bt.track(c.baker)
        extras.update(th=th, bt=bt)
    burst = props.Burst("conf", 26, "confetti", ["#F7C948", "#E8436F", "#46C8E8", "#3DBE6B"], 0.04,
                        center=(0, -0.2, 0.95), speed=0.06, gravity=0.0012, life=26, seed=2)
    burst.track(c.baker)
    cam = c.camera(lens[0], 4.0)
    c.rig("L7", (0, 0, 1.2), (0, -3, 1.3), rim="#F7C948" if gold else "#46C8E8")
    prev_fill = STAGE_FILL[node - 1] if node > 0 else 0.0
    prev_col = props.STAGE_COLORS[node - 1] if node > 0 else color

    def upd(f):
        cal.tear(f, 0, tear, dur=14)
        cal.tear(f, 1, 10 ** 6)
        cal.root.rotation_euler = (0, 0, math.radians(3 * math.sin(f / 14)))
        # journey bar slides in from above then fills
        t_in = ease_out(prog(f, c.f0, c.f0 + 8))
        jb.root.location = (0, -0.25, mix(2.7, 1.9, t_in))
        tf = ease_in_out(prog(f, tear + 6, tear + 16))
        fill = mix(prev_fill, STAGE_FILL[node], tf)
        col = Vector(hexc(prev_col)).lerp(Vector(hexc(color)), tf)
        colhex = "#%02X%02X%02X" % tuple(int(255 * (x ** (1 / 2.2))) for x in col[:3])
        lit = node + (1 if tf > 0.9 else 0)
        pulse = None
        jb.set(f, fill, colhex, lit, bounce_at=(node, tear + 16), trophy=appear(f, tear + 22, 10) if node == 4 else 0)
        if node == 1:  # warning beacon flicker on দিন ৩
            p, b = jb.nodes[1]
            if f > tear + 16:
                b.inputs["Emission Strength"].default_value = 3.5 + 3 * abs(math.sin(f * 0.5))
        if gauges:
            th, bt = extras["th"], extras["bt"]
            zt = drop(f, c.f0 + 4, 1.2, 0.2, 12)
            th.root.location = (-0.78, -0.3, zt)
            th.set(f, gauges[0])
            bz = drop(f, c.f0 + 7, 1.5, 0.45, 12)
            bt.root.location = (0.78, -0.3, bz)
            bt.set(f, gauges[1])
        burst.set(f, tear + 2 if gold else 10 ** 6)
        lns = snap_lens(f, tear + 14, lens[0], lens[1])
        cam.set((0.03, -3.5 + 0.2 * prog(f, c.f0, c.f1), 1.3), (0, 0, 1.26), lens=lns)
    c.on(upd)
    return cal, jb


def bedroom_shot(c, variant, rig_code, mc_kw=None, cam_from=(0.35, -1.8, 1.05), subject=(0.35, 0.42, 0.98)):
    H = sets.bedroom(variant)
    a = c.actor("MC", **(mc_kw or dict(pos=sets.SIT, P="P1", ex="E1")))
    rig = c.rig(rig_code, subject, cam_from)
    return H, a, rig


def rail_ride(c, mode, calm_from=1e9):
    from .act2 import rail_set
    rail_set(c, mode=mode, calm_from=calm_from, sign=False)
