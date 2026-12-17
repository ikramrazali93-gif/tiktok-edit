#!/bin/bash
# Re-transcribe a preview and flag price/promo words. usage: tools/retx.sh <preview.mp4>
T=$(mktemp -d); python3 -I "$(dirname "$0")/../projects/kusyen-duduk-2/transcribe.py" "$1" "$T/t.json" medium
grep -o -i -E "harga|murah|jimat|promo|voucher|diskaun|discount|last day|RM ?[0-9]+" "$T/t.json" | sort | uniq -c || true
