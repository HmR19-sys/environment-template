#!/usr/bin/env bash
# Rebuild the sugar reel: frames -> video with the voiceover.
#   bash build.sh                 # uses audio/sugar.mp3 and the existing timing.json
#   bash build.sh new-voice.mp3   # re-times everything to a new voiceover first (needs the ASR venv, see README)
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(dirname "$HERE")"
cd "$HERE"

if [ $# -ge 1 ]; then
  cp "$1" audio/sugar.mp3
  ffmpeg -v error -y -i audio/sugar.mp3 -ac 1 -ar 16000 -f s16le audio/vo16k.raw
  "${ASR_PY:-python3}" -I asr.py audio/vo16k.raw medium audio/sugar.asr.json
  rm -f audio/vo16k.raw
fi
python3 timing.py audio/sugar.asr.json audio/sugar.mp3 > timing.json

rm -rf "$ROOT/frames"; mkdir -p "$ROOT/frames" "$ROOT/renders"
node render.mjs --workers "${WORKERS:-4}"
ffmpeg -y -framerate 24 -i "$ROOT/frames/frame_%04d.png" -i audio/sugar.mp3 \
  -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a aac -b:a 192k -af apad -shortest -movflags +faststart \
  "$ROOT/renders/sugar.mp4"
echo "done: $ROOT/renders/sugar.mp4"
