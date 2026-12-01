#!/bin/bash
# waits for the cover loop to be newer than the poster, then renders the carousel
cd /home/runner/work/Finance_Repo/Finance_Repo
until [ studio/posters/midday-2026-12-01-cover/loop.mp4 -nt studio/posters/midday-2026-12-01-cover/poster.png ]; do sleep 10; done
python3 engine/carousel.py midday-2026-12-01 2>&1 | grep -E "^✗|^✓ 8 slides"
echo finished
