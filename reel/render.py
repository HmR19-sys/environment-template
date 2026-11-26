"""Render driver.

    xvfb-run -a blender -b --python reel/render.py -- --frames 1-300 --scale 0.25 --samples 4 --out frames

Builds each shot that overlaps the requested frame range in a fresh scene, bakes its
animation (one key per frame, linear) and renders its frames to <out>/frame_####.png.
"""

import argparse
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import bpy  # noqa: E402

from reel.lib import stage, core  # noqa: E402
from reel.shots import all_shots  # noqa: E402


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", default=None, help="a-b inclusive (global frames)")
    ap.add_argument("--shots", default=None, help="comma separated shot ids or prefixes")
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--samples", type=int, default=8)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(HERE), "frames"))
    ap.add_argument("--skip", action="store_true", help="skip frames that already exist")
    ap.add_argument("--still", action="store_true", help="render only the middle frame of each shot")
    ap.add_argument("--noblur", action="store_true")
    ap.add_argument("--save", default=None, help="save .blend of the last shot to this path")
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    lo, hi = 1, 10 ** 9
    if a.frames:
        lo, hi = (int(x) for x in a.frames.split("-"))
    want = a.shots.split(",") if a.shots else None
    shots = all_shots()
    todo = []
    for s in shots:
        if s.f1 < lo or s.f0 > hi:
            continue
        if want and not any(s.id == w or s.id.startswith(w) for w in want):
            continue
        todo.append(s)
    print("SHOTS", [s.id for s in todo], flush=True)
    for s in todo:
        r0, r1 = max(s.f0, lo), min(s.f1, hi)
        if a.still:
            r0 = r1 = (s.f0 + s.f1) // 2
        if a.skip and all(os.path.exists(os.path.join(a.out, "frame_%04d.png" % f)) for f in range(r0, r1 + 1)):
            print("skip", s.id, flush=True)
            continue
        t0 = time.time()
        sc = stage.reset()
        stage.setup_render(scale=a.scale, samples=a.samples, mblur=not a.noblur)
        from reel.shots.base import Ctx
        ctx = Ctx(s.f0, s.f1)
        try:
            s.fn(ctx)
            ctx.baker.bake(r0, r1)
        except Exception:
            import traceback
            traceback.print_exc()
            print("SHOTFAIL", s.id, flush=True)
            continue
        sc = bpy.context.scene
        sc.frame_start, sc.frame_end = r0, r1
        sc.render.filepath = os.path.join(a.out, "frame_")
        sc.render.use_file_extension = True
        sc.render.use_overwrite = not a.skip
        t1 = time.time()
        if a.save:
            bpy.ops.wm.save_as_mainfile(filepath=a.save)
        bpy.ops.render.render(animation=True)
        t2 = time.time()
        print("SHOT %s frames %d-%d build %.1fs render %.1fs (%.2fs/f)" % (
            s.id, r0, r1, t1 - t0, t2 - t1, (t2 - t1) / max(1, r1 - r0 + 1)), flush=True)


main()
