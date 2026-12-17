#!/bin/bash
# Prepare one source clip for editing (saves agent tool calls).
# usage: tools/prep.sh <src.mov|input.bin> <workdir> [whisper_model=medium]
# makes: master1080.mp4 (crf 14), proxy.mp4 (720x1280), transcript.json (ms, word timestamps),
#        words.txt (compact "start end word" list), sheet.jpg (1 frame / 2s contact sheet)
set -e
SRC=$(readlink -f "$1"); W=$(readlink -f "$2"); M=${3:-medium}; mkdir -p "$W"
TM="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30"
ffmpeg -nostdin -v error -y -i "$SRC" -vf "$TM,scale=1080:1920:flags=lanczos" -c:v libx264 -crf 14 -preset fast -c:a aac -b:a 256k -ar 48000 "$W/master1080.mp4"
ffmpeg -nostdin -v error -y -i "$W/master1080.mp4" -vf scale=720:1280 -c:v libx264 -crf 20 -preset veryfast -c:a copy "$W/proxy.mp4"
ffmpeg -nostdin -v error -y -i "$W/proxy.mp4" -vf "fps=1/2,scale=-2:240,tile=10x2" -frames:v 1 "$W/sheet.jpg"
python3 -I "$(dirname "$0")/../projects/kusyen-duduk-2/transcribe.py" "$W/master1080.mp4" "$W/transcript.json" "$M" > "$W/segments.txt"
python3 -I - "$W/transcript.json" "$W/words.txt" <<'PY'
import json,sys
t=json.load(open(sys.argv[1]))
with open(sys.argv[2],"w") as f:
    for s in t:
        f.write(" ".join(f"{w['s']:.2f}|{w['w'].strip()}" for w in s["words"])+"\n")
PY
cat "$W/segments.txt"
