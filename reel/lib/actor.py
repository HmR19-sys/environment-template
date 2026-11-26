"""Actor: keyed position / pose / expression tracks for an MC, applied per frame."""

import math

from .core import Keys, ease_in_out, ease_out, squash_pop, lerp_any, clamp
from .mc import EXPR, POSES, expand_pose, pose, walk_pose


def E(name, **kw):
    d = dict(EXPR[name])
    d.update(kw)
    return d


class Actor:
    def __init__(self, mc, baker, pos=(0, 0, 0), rot=0.0, P="idle", ex="E1", **extra):
        self.mc = mc
        self.pos = [(0, tuple(pos))]
        self.rot = [(0, rot)]
        self.poses = [(0, pose(P) if isinstance(P, str) else P)]
        self.exprs = [(0, E(ex) if isinstance(ex, str) else ex)]
        self.pops = []
        self.walks = []  # (f0, f1, cycles_per_frame, jog, amp)
        self.extra = {k: [(0, v)] for k, v in extra.items()}  # apply kwargs keyed over time
        self.funcs = []  # f -> dict of apply kwargs overrides
        self.pose_ease = ease_in_out
        self.pos_ease = ease_in_out
        mc.track(baker)
        baker.on(self.update)

    # keyed setters -----------------------------------------------------------
    def at(self, f, pos=None, rot=None, P=None, ex=None, pop=False, **extra):
        if pos is not None:
            self.pos.append((f, tuple(pos)))
        if rot is not None:
            self.rot.append((f, rot))
        if P is not None:
            self.poses.append((f, pose(P) if isinstance(P, str) else P))
        if ex is not None:
            self.exprs.append((f, E(ex) if isinstance(ex, str) else ex))
        if pop:
            self.pops.append(f)
        for k, v in extra.items():
            self.extra.setdefault(k, []).append((f, v))
        return self

    def hold(self, f0, f1, **kw):
        """Insert identical keys at f0 and f1 (keeps values steady in between)."""
        self.at(f0, **kw)
        kw.pop("pop", None)
        self.at(f1, **kw)
        return self

    def walk(self, f0, f1, cycles=1 / 24, jog=False, amp=1.0):
        self.walks.append((f0, f1, cycles, jog, amp))
        return self

    # evaluation ---------------------------------------------------------------
    @staticmethod
    def _keys(lst, f, ease=ease_in_out):
        return Keys(*lst, ease=ease).at(f)

    def update(self, f):
        pos = self._keys(self.pos, f, self.pos_ease)
        rot = self._keys(self.rot, f)
        P = self._keys(self.poses, f, self.pose_ease)
        ex = self._keys(self.exprs, f, lambda t: ease_in_out(clamp(t * 1.6)))
        bob = 0.0
        for f0, f1, cyc, jog, amp in self.walks:
            if f0 <= f <= f1:
                ramp = min(1.0, (f - f0) / 4.0, (f1 - f) / 4.0 + 0.0001)
                wp, b = walk_pose((f - f0) * cyc, amp * max(ramp, 0.0), jog)
                # keep arms from the keyed pose if it is not idle-ish? use walk fully
                P = wp
                bob = b
        sq = (1.0, 1.0)
        for p in self.pops:
            s = squash_pop(f, p)
            if s != (1.0, 1.0):
                sq = s
        kw = {}
        for k, lst in self.extra.items():
            kw[k] = self._keys(lst, f)
        for fn in self.funcs:
            kw.update(fn(f) or {})
        if "pos" in kw:
            pos = kw.pop("pos")
        if "P" in kw:
            P = kw.pop("P")
        pos = (pos[0], pos[1], pos[2] + bob)
        self.mc.apply(f, pos=pos, rot=rot, P=P, E=ex, sq=sq, **kw)
        self.mc.bun_step(f)
