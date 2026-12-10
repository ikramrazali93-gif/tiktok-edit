#!/bin/bash
# Jana suara untuk beberapa video secara berturutan (tahan lama; log -> barisan.log)
cd "$(dirname "$0")"
for v in "$@"; do
  if [ -f "$v/build/masa.json" ]; then echo "$v sudah ada suara" >> barisan.log; continue; fi
  echo "== MULA $v $(date +%H:%M)" >> barisan.log
  python3 -u buat.py "$v" --suara 2>&1 | grep --line-buffered -v -i -E "warn|Loading|it/s|autocast|torch_dtype|Fontconfig" >> barisan.log
  echo "== SIAP $v $(date +%H:%M)" >> barisan.log
done
echo "== SEMUA SIAP" >> barisan.log
