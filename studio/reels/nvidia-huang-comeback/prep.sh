#!/usr/bin/env bash
# B-roll prep (source mp4s from cdn.coverr.co, see notes.md):
#   ./prep.sh <dir with coverr mp4s> <x4v3.onnx>
# 1) trim + 9:16 crop (no scaling) → build/crops/<name>/%04d.png
# 2) Real-ESRGAN General x4v3 super-resolution (tools/sr.py) → build/frames-section/<name>/%04d.jpg (1080×1920)
# 3) assets/clips/<name>.mp4 = the upscaled sequence (kept in git so the source doesn't need re-downloading)
# The film grade is NOT baked here: one grade for the whole film is applied at encode (grade.sh).
set -e; cd "$(dirname "$0")"; SRC=$1; MODEL=$2
crop(){ mkdir -p build/crops/$1; ffmpeg -v error -y -ss $3 -t $4 -i "$SRC/$2" -vf "crop=608:1080:'min(max(0,iw*$5-304),iw-608)':0,fps=30" build/crops/$1/%04d.png; }
if [ -n "$SRC" ]; then
  crop fall  coverr-a-trader-appearing-upset-while-analyzing-a-candlestick-chart-3403.mp4 1.1 1.4 0.47
  crop rise  coverr-a-man-analyzing-the-stock-market-5128.mp4 14.0 1.9 0.74
  crop city  coverr-manhattan-skyline-7479.mp4 4.0 1.9 0.47
  for n in fall rise city; do python3 -I tools/sr.py "$MODEL" build/crops/$n build/frames-section/$n; done
  for n in fall rise city; do ffmpeg -v error -y -framerate 30 -i build/frames-section/$n/%04d.jpg -c:v libx264 -crf 16 -pix_fmt yuv420p assets/clips/$n.mp4; done
else
  for n in fall rise city; do rm -rf build/frames-section/$n; mkdir -p build/frames-section/$n; ffmpeg -v error -y -i assets/clips/$n.mp4 -q:v 2 build/frames-section/$n/%04d.jpg; done
fi
