# Blender Animation Template: Rules for Claude

## Rendering

- Run Blender in headless mode:
  `blender --background --python <script.py>`
- For fast test previews, render with `BLENDER_WORKBENCH` or `BLENDER_EEVEE` at `640x360` or `854x480`.
- Only render at `1920x1080` once the preview looks right.

## Output

- Write frames to `frames/frame_0001.png`, `frames/frame_0002.png`, and so on.
- Combine frames into a video with:
  `ffmpeg -y -framerate 24 -i frames/frame_%04d.png -c:v libx264 -pix_fmt yuv420p output.mp4`

## Git

- Never commit rendered PNGs, MP4s, or large binary files (such as `.blend` files) to Git.
- Output folders (`frames/`, `renders/`) and render artifacts are already listed in `.gitignore`. Keep it up to date if new output types are added.
