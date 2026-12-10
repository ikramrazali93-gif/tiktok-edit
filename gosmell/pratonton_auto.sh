#!/bin/bash
# Render pratonton setiap video sebaik suaranya siap; jalankan barisan kedua (v04, v05) selepas barisan pertama.
cd "$(dirname "$0")"
VIDS="v02 v03 v06 v07 v08 v09 v10 v11 v12 v13 v14 v04 v05"
q2=0
while true; do
  baki=0
  for v in $VIDS; do
    m="$v/build/masa.json"; p="$v/build/pratonton.mp4"
    if [ -f "$m" ] && { [ ! -f "$p" ] || [ "$m" -nt "$p" ]; }; then
      echo "== PRATONTON $v $(date +%H:%M)" >> pratonton.log
      python3 buat.py "$v" --pratonton 2>&1 | grep -v Fontconfig | tail -1 >> pratonton.log
    fi
    [ -f "$p" ] || baki=$((baki+1))
  done
  if [ $q2 -eq 0 ] && grep -q "SEMUA SIAP" barisan.log; then
    q2=1; nohup setsid ./barisan_suara.sh v04 v05 > /dev/null 2>&1 &
  fi
  [ $baki -eq 0 ] && { echo "== SEMUA PRATONTON SIAP $(date +%H:%M)" >> pratonton.log; break; }
  sleep 30
done
