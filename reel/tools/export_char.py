"""Export the MC character (rig built from primitives) to a .blend for hand-editing.
Run: blender -b --python reel/tools/export_char.py -- out.blend"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import bpy
from reel.lib import stage
from reel.lib.mc import MC, pose
out = sys.argv[sys.argv.index("--") + 1]
sc = stage.reset()
mc = MC("MC")
mc.apply(0, pos=(0, 0, 0), P=pose("P1"), E="E1", blink=False)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("SAVED", out, len(bpy.data.objects), "objects")
