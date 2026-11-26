# চিনি ছাড়লে কী হয় — 3D reel pipeline

Procedural Blender (EEVEE) build of the 3D visual direction, synced to the voiceover.
Everything is generated from Python: sets, props, the toon MC rig, lighting rigs L1–L7,
camera moves and per-frame animation. Nothing is hand-keyed in a `.blend`.

## Layout

| Path | What it is |
| --- | --- |
| `timeline.py` | VO sentences with word start times (Whisper + silence detection), scene frame ranges at 30 fps |
| `lib/core.py` | colours, materials, inverted-hull toon outline, primitives, easing, per-frame baker, HarfBuzz-shaped 3D Bengali text |
| `lib/mc.py` | the MC: freckled vinyl-toy figure, E1–E9 expressions, P1–P8 poses, walk/jog, bun spring, blink, breathing |
| `lib/actor.py` | keyed pose / expression / position tracks applied per frame |
| `lib/stage.py` | render settings, camera rig, lighting rigs L1–L7 |
| `lib/sets.py`, `lib/sets2.py` | bedroom (night/storm/dawn/day/gold/golden), studio cyc, table top, office, kitchen, bathroom, head room, rail, park, street |
| `lib/props.py`, `lib/food.py` | calendar, journey bar, thermometer, battery, bursts, food and tableware |
| `shots/act1.py` … `act7.py` | one function per shot, keyed to the bracketed VO words |
| `overlays.py`, `post.py` | 2D labels, word-highlight subtitles, journey-bar strip, flashes, grain, vignette, encode with VO |
| `tools/shape_text.py` | shapes Bengali with HarfBuzz and exports glyph outlines (Blender cannot shape Bengali itself) |

## Run

```bash
# render (headless, needs a virtual display for EEVEE on a GPU-less machine)
xvfb-run -a blender -b --python reel/render.py -- --frames 1-2952 --scale 0.75 --samples 6 --out frames
# quick look at one frame per shot
xvfb-run -a blender -b --python reel/render.py -- --still --scale 0.25 --samples 4 --out /tmp/prev
# overlays + post, then encode with the voiceover
python3 reel/post.py --src frames --dst renders/post
VO=/path/to/sugar.mp3 python3 reel/post.py --encode --dst renders/post --out renders/sugar_reel.mp4
```

System Python needs `uharfbuzz`, `fonttools`, `Pillow` (with raqm) and `numpy`. Fonts: Noto Sans Bengali Black
(OFL) with overlaps removed, in `fonts/`.

## Notes

- The supplied voiceover ends after the pudding sentence (Scene 7.3) and clips into the next word, so the reel ends
  at 98.4 s. Scenes 7.4–7.7 and Act 8 are written in the direction but have no audio yet.
- Rendered at 810×1440 and upscaled to 1080×1920 in post to keep CPU-only render time reasonable; use
  `--scale 1.0 --samples 8` for a native-resolution render if a GPU is available.
