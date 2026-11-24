#!/usr/bin/env bash
# B-roll prep for the trailer cut. Sources (notes.md): Coverr (cdn.coverr.co), Internet Archive (Periscope Film 1929 reel),
# Wikimedia Commons (QCT/Nvidia Grace Hopper video, data-centre tour). 9:16 crop (no scaling) → Real-ESRGAN ×4 → 1080×1920.
#   ./prep.sh <dir with the downloaded sources> <x4v3.onnx>      (or ./prep.sh to re-explode assets/clips/*.mp4 into frames)
set -e; cd "$(dirname "$0")"; SRC=$1; MODEL=$2
crop(){ # name src start dur centreX cropW cropH
  mkdir -p build/crops/$1; ffmpeg -v error -y -ss $3 -t $4 -i "$SRC/$2" -vf "crop=$6:$7:'min(max(0,iw*$5-$6/2),iw-$6)':0,fps=30" build/crops/$1/%04d.png; }
if [ -n "$SRC" ]; then
  crop sign    nv-gh.webm 30.0 1.0 0.46 405 720
  crop board   nv-gh.webm  9.0 0.6 0.50 405 720
  crop cables  dc-tour.webm 724.0 0.6 0.50 405 720
  crop wallst  ia-1929.mp4 560.2 0.6 0.50 253 450
  crop crowd   ia-1929.mp4 563.6 0.6 0.50 253 450
  crop coins   coverr-a-heap-of-old-money-illuminated-in-studio-lighting-9527.mp4 4.0 0.6 0.50 608 1080
  crop times   coverr-times-square-billboards-8783.mp4 6.0 0.6 0.72 608 1080
  crop ticker  coverr-a-screen-showing-financial-analysis-of-a-cryptocurrency-3490.mp4 1.0 1.0 0.60 608 1080
  for n in sign board cables wallst crowd coins times ticker; do python3 -I tools/sr.py "$MODEL" build/crops/$n build/frames-section/$n; done
  for n in sign board cables wallst crowd coins times ticker; do ffmpeg -v error -y -framerate 30 -i build/frames-section/$n/%04d.jpg -vf "scale=1080:1920:flags=lanczos" -c:v libx264 -crf 16 -pix_fmt yuv420p assets/clips/$n.mp4; done
fi
for n in sign board cables wallst crowd coins times ticker fall rise city; do
  [ -f assets/clips/$n.mp4 ] || continue; rm -rf build/frames-section/$n; mkdir -p build/frames-section/$n
  ffmpeg -v error -y -i assets/clips/$n.mp4 -vf "scale=1080:1920" -q:v 2 build/frames-section/$n/%04d.jpg; done
ls build/frames-section | tr '\n' ' '
