#!/bin/bash
# Safe-zone / centre check sheet of a 720x1280 preview (red = TikTok UI zones, cyan = clean centre).
# usage: tools/sheet.sh <preview.mp4> <out.jpg> [seconds_between_frames=2]
P=${3:-2}
ffmpeg -nostdin -v error -y -i "$1" -vf "fps=1/$P,drawbox=x=610:y=0:w=110:h=1280:color=red@0.35:t=fill,drawbox=x=0:y=990:w=720:h=290:color=red@0.35:t=fill,drawbox=x=0:y=0:w=720:h=110:color=red@0.35:t=fill,drawbox=x=107:y=320:w=506:h=573:color=cyan@0.2:t=fill,scale=150:-2,tile=8x2" -frames:v 1 "$2"
