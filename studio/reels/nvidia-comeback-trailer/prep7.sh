#!/usr/bin/env bash
# Larger-than-life B-roll for v7 (NASA public domain + Coverr): seeks the remote NASA files (no full download), 9:16 crop,
# Lanczos to 1080×1920 + light sharpening (space footage is soft by nature; Real-ESRGAN is kept for the story footage).
#   ./prep7.sh <dir with orion.url jwst.url artemis.url earth.url grinder.mp4>   (or ./prep7.sh to re-explode assets/clips/*.mp4)
set -e; cd "$(dirname "$0")"; SRC=$1
cut(){ # name source start dur centreX
  local in="$2"; [ -f "$SRC/$2.url" ] && in="$(cat "$SRC/$2.url")" || in="$SRC/$2"
  ffmpeg -v error -y -ss $3 -t $4 -i "$in" -vf "crop='ih*9/16':ih:'min(max(0,iw*$5-ih*9/32),iw-ih*9/16)':0,scale=1080:1920:flags=lanczos,unsharp=5:5:0.6,fps=30" -an -c:v libx264 -crf 16 -pix_fmt yuv420p assets/clips/$1.mp4; }
if [ -n "$SRC" ]; then
  cut nebula   orion   72.0 1.6 0.50
  cut nebula2  orion  107.0 1.6 0.45
  cut cliffs   jwst    80.0 1.6 0.50
  cut deep     jwst    37.5 1.6 0.50
  cut launch   artemis 52.0 2.0 0.49
  cut aurora   earth  222.0 1.6 0.50
  cut nights   earth 2972.0 1.6 0.50
  cut earthday earth 1432.0 1.6 0.60
  # sparks: a tight bottom-right crop keeps the tool's brand name out of frame
  ffmpeg -v error -y -ss 0.3 -t 1.6 -i "$SRC/grinder.mp4" -vf "crop=405:720:1460:360,scale=1080:1920:flags=lanczos,unsharp=5:5:0.6,fps=30" -an -c:v libx264 -crf 16 -pix_fmt yuv420p assets/clips/sparks.mp4
fi
for n in nebula nebula2 cliffs deep launch aurora nights earthday sparks; do
  rm -rf build/frames-section/$n; mkdir -p build/frames-section/$n; ffmpeg -v error -y -i assets/clips/$n.mp4 -q:v 2 build/frames-section/$n/%04d.jpg; done
for n in nebula nebula2 cliffs deep launch aurora nights earthday sparks; do printf "%s:%s " $n $(ls build/frames-section/$n | wc -l); done; echo
