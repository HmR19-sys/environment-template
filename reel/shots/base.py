"""Shot registry, per-shot context and common animation helpers."""

import math

import bpy
from mathutils import Vector

from ..lib import core, stage
from ..lib.core import Baker, Keys, ease_in_out, ease_out, ease_in, ease_out_back, bounce_out, prog, clamp, mix, shake
from ..lib.mc import MC
from ..lib.actor import Actor
from .. import timeline as T

REGISTRY = []


class Shot:
    def __init__(self, sid, f0, f1, fn):
        self.id, self.f0, self.f1, self.fn = sid, f0, f1, fn


def shot(sid, f0, f1):
    def deco(fn):
        REGISTRY.append(Shot(sid, f0, f1, fn))
        return fn
    return deco


def S(sid):
    return T.SCENES[sid]


def W(sid, w, nth=0):
    return T.word(sid, w, nth)


class Ctx:
    def __init__(self, f0, f1):
        self.f0, self.f1 = f0, f1
        self.baker = Baker()
        self.cam = None

    def on(self, fn):
        self.baker.on(fn)
        return fn

    def camera(self, lens=35, fstop=4.0, dof=True):
        self.cam = stage.Cam(lens=lens, fstop=fstop, dof=dof)
        self.cam.track(self.baker)
        return self.cam

    def actor(self, name="MC", seed=1, **kw):
        mc = MC(name, seed=seed)
        return Actor(mc, self.baker, **kw)

    def rig(self, code, subject, cam_from, **kw):
        r = stage.Rig(code, subject, cam_from, **kw)
        r.track(self.baker)
        return r

    def track(self, *objs, **kw):
        self.baker.track_obj(*objs, **kw)


# ----------------------------------------------------------------------------- motion helpers


def vlerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def path(f, keys, ease=ease_in_out):
    """keys: [(frame, (x,y,z)), ...] -> eased position."""
    return Keys(*keys, ease=ease).at(f)


def snap_lens(f, at, l0, l1, back_at=None, dur=3):
    """CM2 snap zoom: lens jumps l0->l1 in `dur` frames with 2-frame overshoot; optional return."""
    if f < at:
        return l0
    d = f - at
    if back_at is not None and f >= back_at:
        d2 = f - back_at
        if d2 < 6:
            return mix(l1, l0, ease_in_out(d2 / 6))
        return l0
    if d < dur:
        return mix(l0, l1 * 1.06, ease_out(d / dur))
    if d < dur + 2:
        return mix(l1 * 1.06, l1, (d - dur) / 2)
    return l1


def drop(f, start, top, rest, dur=12):
    """Prop falls from top to rest with two decreasing bounces. Returns z (or position tuple)."""
    t = prog(f, start, start + dur)
    e = bounce_out(t)
    if isinstance(rest, (tuple, list)):
        return vlerp(top, rest, e)
    return mix(top, rest, e)


def appear(f, start, dur=8):
    return core.pop_in(f, start, dur)


def sq_land(f, land, amt=0.25, dur=8):
    """Squash on landing: returns (xy, z) scale factors."""
    d = f - land
    if d < 0 or d > dur:
        return 1.0, 1.0
    k = math.sin(math.pi * d / dur) * amt * (1 - d / dur)
    return 1 + k * 0.6, 1 - k


def drift(f, amp=0.1, period=200, seed=0):
    return amp * core.noise1(f / period * 3, seed)


def cam_shake(f, events, amp=0.6, dur=8):
    rx = ry = 0.0
    for i, e in enumerate(events):
        a, b = shake(f, e, dur, amp, seed=i + 3)
        rx += a
        ry += b
    return rx, ry
