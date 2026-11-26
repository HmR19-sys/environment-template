"""Render 5 frames of a rotating cube with Blender's Workbench engine.

Run with:
    blender --background --python blender_test/test_render.py

Frames are written to blender_test/frames/frame_0001.png ... frame_0005.png
"""

import math
import os

import bpy
from mathutils import Vector

FRAME_COUNT = 5
WIDTH, HEIGHT = 640, 360

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES_DIR = os.path.join(HERE, "frames")
os.makedirs(FRAMES_DIR, exist_ok=True)

# Start from an empty scene so the output does not depend on the startup file.
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# Cube
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 0))
cube = bpy.context.active_object
cube.name = "RotatingCube"

# Camera looking at the cube
bpy.ops.object.camera_add(location=(4, -4, 3))
camera = bpy.context.active_object
direction = Vector((0, 0, 0)) - camera.location
camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
scene.camera = camera

# Render settings
scene.render.engine = "BLENDER_WORKBENCH"
scene.render.resolution_x = WIDTH
scene.render.resolution_y = HEIGHT
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"

# Render frames: rotate the cube 18 degrees per frame (90 degrees total).
for i in range(1, FRAME_COUNT + 1):
    cube.rotation_euler = (0, 0, math.radians(18 * (i - 1)))
    scene.render.filepath = os.path.join(FRAMES_DIR, f"frame_{i:04d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"Rendered {scene.render.filepath}")

print("Done: rendered", FRAME_COUNT, "frames")
