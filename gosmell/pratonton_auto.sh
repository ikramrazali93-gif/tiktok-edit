#!/bin/bash
# Render pratonton setiap video sebaik suaranya siap; jalankan barisan kedua (v04, v05) selepas barisan pertama.
cd "$(dirname "$0")"
VIDS="${VIDS:-v02 v03 v04 v05 v06 v07 v08 v09 v10 v11 v12 v13 v14}"
q2=0
while true; do
  baki=0
  for v in $VIDS; do
    m="$v/build/masa.json"; p="$v/build/pratonton.mp4"
    if [ -f "$m" ] && { [ ! -f "$p" ] || [ "$m" -nt "$p" ]; }; then
      echo "== PRATONTON $v $(date +%H:%M)" >> pratonton.log
      python3 buat.py "$v" --pratonton 2>&1 | grep -v Fontconfig | tail -1 >> pratonton.log
    fi
    # belum siap jika suara belum ada, atau pratonton lebih lama daripada suara
    if [ ! -f "$m" ] || [ ! -f "$p" ] || [ "$m" -nt "$p" ]; then baki=$((baki+1)); fi
  done
  [ $baki -eq 0 ] && { echo "== SEMUA PRATONTON SIAP $(date +%H:%M)" >> pratonton.log; break; }
  sleep 30
done
