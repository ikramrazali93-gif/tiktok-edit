#!/bin/bash
# Tunggu barisan v04/v05 siap, kemudian jalankan ujian sebutan.
cd "$(dirname "$0")"
until [ -f v05/build/masa.json ] && ! pgrep -f "barisan_suara.sh v04 v05" >/dev/null; do sleep 20; done
echo "== MULA UJI SEBUTAN $(date +%H:%M)" >> barisan.log
python3 -u uji_sebutan.py 2>&1 | grep --line-buffered -v -i -E "warn|Loading|it/s|autocast|torch_dtype" >> uji_sebutan.log
echo "== SIAP UJI SEBUTAN $(date +%H:%M)" >> barisan.log
