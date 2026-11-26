"""Contact sheet: python3 sheet.py out.png frame_dir f1 f2 f3 ... (cols auto)."""
import sys, os, math
from PIL import Image, ImageDraw
out, d, *frames = sys.argv[1:]
ims = []
for f in frames:
    p = os.path.join(d, "frame_%04d.png" % int(f))
    if os.path.exists(p):
        im = Image.open(p).convert("RGB"); ImageDraw.Draw(im).text((4, 4), f, fill=(255, 255, 0)); ims.append(im)
if not ims: sys.exit("no frames")
w, h = ims[0].size
cols = min(len(ims), 6); rows = math.ceil(len(ims) / cols)
sheet = Image.new("RGB", (w * cols, h * rows))
for i, im in enumerate(ims): sheet.paste(im.resize((w, h)), ((i % cols) * w, (i // cols) * h))
sheet.save(out)
