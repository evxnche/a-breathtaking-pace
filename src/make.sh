#!/bin/bash
# make.sh out.mp4 [quality 18..28]   renders the whole film in five parts at once, joins them and adds the sound
cd "${FILM:-$HOME/f}"; OUT=${1:-out/film.mp4}; Q=${2:-23}; mkdir -p out/parts logs; rm -f out/parts/p*.mp4
C=(0 700 1420 2140 2860 3600); export SILENT=1 PRESET=veryfast KEEP=48
for i in 0 1 2 3 4; do python3 -W ignore src/film.py render ${C[$i]} ${C[$((i+1))]} out/parts/p$i.mp4 11 > logs/part$i.txt 2>&1 & done; wait
for i in 0 1 2 3 4; do echo "file 'p$i.mp4'"; done > out/parts/list.txt; cat logs/part?.txt
ffmpeg -v error -y -f concat -safe 0 -i out/parts/list.txt -i out/music.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf $Q -profile:v high -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af volume=-1.2dB -c:a aac -b:a 320k -metadata title="A Breathtaking Pace" -movflags +faststart $OUT; ls -la $OUT
