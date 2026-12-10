#!/bin/bash
# Selepas pembetulan sebutan siap: jana suara v05 (0.00052%), kemudian render akhir 1080x1920 semua video 02-14.
cd "$(dirname "$0")"
while pgrep -f "barisan_suara.sh" >/dev/null; do sleep 20; done
./barisan_suara.sh v05
echo "== MULA RENDER AKHIR $(date +%H:%M)" >> akhir.log
for v in v02 v03 v04 v05 v06 v07 v08 v09 v10 v11 v12 v13 v14; do
  python3 buat.py "$v" --akhir 2>&1 | grep -v Fontconfig | tail -1 >> akhir.log
  echo "== AKHIR $v $(date +%H:%M)" >> akhir.log
done
echo "== SEMUA AKHIR SIAP $(date +%H:%M)" >> akhir.log
