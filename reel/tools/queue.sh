#!/usr/bin/env bash
# Detached render supervisor: resumes the two render lanes (skipping finished frames),
# then renders the new scenes and the shots that were fixed after the first pass.
cd "$(dirname "$0")/../.."
R() { xvfb-run -a -s "-screen 0 1280x1024x24" blender -b --python reel/render.py -- --scale 0.75 --samples 6 --out frames "$@"; }
wait_pid() { [ -n "$1" ] && while kill -0 "$1" 2>/dev/null; do sleep 30; done; }
(
  wait_pid "$1"
  R --frames 1-1470 --skip
  R --shots 2.4c,4.5a
  R --frames 3341-3732
  R --shots 5.3a
) > renders/lane1.log 2>&1 &
(
  wait_pid "$2"
  R --frames 1471-2952 --skip
  R --frames 2949-3340
  R --shots 5.3c
) > renders/lane2.log 2>&1 &
wait
date > renders/queue.done
