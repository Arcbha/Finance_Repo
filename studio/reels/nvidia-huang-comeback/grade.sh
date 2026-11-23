#!/usr/bin/env bash
# One grade for the whole film, applied at encode (so every shot shares it):
#   cool shadows with a faint mint cast · warm highlights · soft highlight roll-off, lifted-but-dark blacks · slight desaturation
#   + halation: the brightest highlights bloom into a warm glow (film, not filter) — no grain.
#   ./grade.sh <frames dir> <audio.wav|-> <out.mp4>
set -e; cd "$(dirname "$0")"
GRADE="colorbalance=rs=-0.035:gs=0.012:bs=0.03:rm=-0.01:gm=0.004:bm=0.0:rh=0.035:gh=0.01:bh=-0.03,curves=master='0/0.018 0.18/0.15 0.5/0.5 0.82/0.86 1/0.955',eq=saturation=0.93,format=gbrp"
HAL="curves=all='0/0 0.72/0 1/0.85',gblur=sigma=22,colorchannelmixer=rr=1:gg=0.62:bb=0.42,format=gbrp"
VF="[0:v]format=gbrp,split[a][b];[b]${HAL}[h];[a]${GRADE}[g];[g][h]blend=all_mode=screen:all_opacity=0.32,format=yuv420p[v]"
if [ "$2" = "-" ]; then
  ffmpeg -v error -y -framerate 30 -i "$1/%04d.jpg" -filter_complex "$VF" -map "[v]" -c:v libx264 -preset slow -crf 18 -movflags +faststart "$3"
else
  ffmpeg -v error -y -framerate 30 -i "$1/%04d.jpg" -i "$2" -filter_complex "$VF" -map "[v]" -map 1:a -c:v libx264 -preset slow -crf 18 -movflags +faststart -c:a aac -b:a 192k -shortest "$3"
fi
