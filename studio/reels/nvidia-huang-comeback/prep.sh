#!/usr/bin/env bash
# Trim + crop + grade the B-roll clips (source mp4s from cdn.coverr.co, see notes.md) → assets/clips/*.mp4,
# then explode them into frames for the deterministic renderer → build/frames-section/<name>/%04d.jpg
set -e; cd "$(dirname "$0")"; SRC=${1:-assets/src}
grade="eq=contrast=1.06:saturation=0.9:gamma=0.97,curves=all='0/0.02 0.5/0.47 1/0.96',unsharp=5:5:0.5"
clip(){ # name src start dur cropCenterX(0..1)
  ffmpeg -v error -y -ss $3 -t $4 -i "$SRC/$2" -vf "crop=608:1080:'min(max(0,iw*$5-304),iw-608)':0,scale=1080:1920:flags=lanczos,$grade,fps=30" -an -c:v libx264 -crf 17 -pix_fmt yuv420p assets/clips/$1.mp4
}
if [ -d "$SRC" ]; then
  clip fall  coverr-a-trader-appearing-upset-while-analyzing-a-candlestick-chart-3403.mp4 1.1 1.4 0.47
  clip rise  coverr-a-man-analyzing-the-stock-market-5128.mp4 14.0 1.9 0.74
  clip city  coverr-manhattan-skyline-7479.mp4 4.0 1.9 0.47
fi
for n in fall rise city; do rm -rf build/frames-section/$n; mkdir -p build/frames-section/$n
  ffmpeg -v error -y -i assets/clips/$n.mp4 -q:v 3 build/frames-section/$n/%04d.jpg; done
ls build/frames-section/*/ | head -0
