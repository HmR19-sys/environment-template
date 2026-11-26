#!/usr/bin/env bash
# Detached render supervisor (two lanes). Re-run safely: explicit frame ranges, no skipping needed.
# Lane 1: late Act 4 + shots fixed after their first render, then the end of Act 7 and Act 8.
# Lane 2: the energy-runway re-render, then scenes 7.3d-7.7.
cd "$(dirname "$0")/../.."
R() { xvfb-run -a -s "-screen 0 1280x1024x24" blender -b --python reel/render.py -- --scale 0.75 --samples 6 --out frames "$@"; }
(
  R --frames 1343-1484
  R --shots 5.3a
  R --frames 3341-3732
) > renders/lane1.log 2>&1 &
(
  R --shots 5.3c
  R --frames 2850-3340
) > renders/lane2.log 2>&1 &
wait
date > renders/queue.done
