import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import bpy
from reel.lib import core, stage, sets
from reel.lib.mc import MC, pose, EXPR
variant = os.environ.get("VAR", "day"); E = os.environ.get("EXPR", "E8"); P = os.environ.get("POSE", "P2")
sc = stage.reset(); stage.setup_render(scale=float(os.environ.get("SCALE", "0.5")), samples=8)
H = sets.bedroom(variant)
mc = MC("MC")
mc.apply(0, pos=sets.SIT, P=pose(P), E=E, blink=False)
mc.bun_step(0)
cam = stage.Cam(lens=float(os.environ.get("LENS","35")), fstop=4)
cp = eval(os.environ.get("CAMPOS", "(0.35,-2.4,1.05)")); tg = eval(os.environ.get("TGT", "(0.35,0.3,1.0)"))
cam.set(cp, tg)
rig = stage.Rig(os.environ.get("RIG") or {"day":"L4","night":"L1","storm":"L2","dawn":"L3","gold":"L5","golden":"L6"}[variant], subject=(0.35,0.38,1.0), cam_from=cp)
sc.render.filepath = os.environ.get("OUT", "/tmp/claude-0/look.png")
t=time.time(); bpy.ops.render.render(write_still=True); print("RENDER", time.time()-t)
