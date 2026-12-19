#!/usr/bin/env bash
# Bright, attractive grade for the trailer cut (editor 2026-11-24: "bright and attractive for viewing, not dull, pale"):
#   true blacks (no lift) · brighter mid-tones · +22 % saturation + vibrance · warm highlights, a touch of teal in the shadows ·
#   light sharpening (CAS) · a gentle halation glow on the brightest highlights. RGB pinned throughout (eq → YUV would purple the blend).
#   ./grade.sh <frames dir> <audio.wav|-> <out.mp4>
set -e; cd "$(dirname "$0")"
python3 ../../../engine/color_gate.py "$PWD" || exit 1   # IRON GATE (E-043)
GRADE="curves=master='0/0 0.2/0.19 0.5/0.56 0.8/0.88 1/1',colorbalance=rs=-0.02:gs=0.0:bs=0.025:rh=0.03:gh=0.012:bh=-0.02,format=gbrp,vibrance=intensity=0.28:enable='lt(t,35.0)',vibrance=intensity=0.16:enable='gte(t,35.0)',eq=saturation='if(gte(t,35.0),1.08,1.22)':contrast=1.04:eval=frame,format=gbrp,cas=strength=0.45,format=gbrp"
HAL="curves=all='0/0 0.78/0 1/0.8',gblur=sigma=20,colorchannelmixer=rr=1:gg=0.7:bb=0.5,format=gbrp"
VF="[0:v]format=gbrp,split[a][b];[b]${HAL}[h];[a]${GRADE}[g];[g][h]blend=all_mode=screen:all_opacity=0.22,format=yuv420p[v]"
if [ "$2" = "-" ]; then
  ffmpeg -v error -y -framerate 30 -i "$1/%04d.jpg" -filter_complex "$VF" -map "[v]" -c:v libx264 -preset slow -crf 18 -movflags +faststart "$3"
else
  ffmpeg -v error -y -framerate 30 -i "$1/%04d.jpg" -i "$2" -filter_complex "$VF" -map "[v]" -map 1:a -c:v libx264 -preset slow -crf 18 -movflags +faststart -c:a aac -b:a 192k -shortest "$3"
fi
