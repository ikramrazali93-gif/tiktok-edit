# Triion, video 2 ("Jangan biar kereta bau busuk", car-wash foam): edit plan, preview v1 (HyperFrames)

Source: IMG_6978 (work136, 28.9s, open car boot outdoors) → Preview: **17.69s** (> 15s), 720×1280, 30fps, voice −11.5 LUFS
(−12.0 integrated with music). Cover `cover.jpg` (1080×1536, IMG_6978 26.55s, thumbs up + bottle, eyes open). Caption
`CAPTION.md`. Safe zone: right 165, bottom 435, top 165 (1080×1920). Engine = probiotik-7 (data + theme only; `bubble` /
`duo` / `tag` label styles, hook-sign caption, squeegee blade / edge wipes, edge bubbles and rinse progress are new).

## Look
| Item | Value |
|---|---|
| Colours | white `#FFFFFF`, foam `#F2FCFE`, aqua `#C4F2F8` / `#8FE4F0` / `#34CFE3`, deep aqua `#0B95B8`, navy ink `#0B3954`, lemon `#FFF1A0` (key words on the sign), iridescent pink/yellow/lilac only in bubble rims |
| Fonts | **Titan One** 400 (sign, bubbles, CTA) + **M PLUS Rounded 1c** 700/800 (captions, chips); OFL, licences in `fonts/`, `comp/`, `cover/` |
| Hook | two-line aqua car-wash sign in the bottom band ("Jangan biar kereta hampa / bau busuk", navy pill on the spoken word, stink squiggles over "busuk"); a squeegee wipes it on and off |
| Labels (4 + end card) | bubble "JADI / SARANG / LIPAS?" (crossed cockroach) · tag "NI JE!" chip + generic spray bottle + "Spray pewangi kereta" (squeegee reveal) · bubble pair "FRESH" (sparkle) then "CAR WASH" (car + suds) · bubble "SANGAT / BERGUNA" (thumb, check pops on "berguna") · end: kicker "SPRAY PEWANGI KERETA" + aqua `TEKAN BEG KUNING 🛒` button with foam bubbles + sheen |
| Other | white foam-plate captions (bubbles on the top edge, aqua pill, rinse bar); squeegee wipes down the left edge strip on the 3 jump cuts; soap bubbles rising in the bottom-left edge strip; thin rinse-line progress at y 1348 with a mini squeegee; music 112 bpm D major vi–IV–I–V with water-drop plucks (`sfx.py`); pop / bubbles / squeak / tick / ding / whoosh |

Badges live in the top-left gutter beside her head (head moves a lot: free width 144–252px), so they are round and compact.
Centre (160–920 × 480–1340) clear; head boxes read once from 0.4s gridded 270×480 proxy strips (`_RAW`, pad 0.03), 44px
margin (fit checked per label against `edl.json` heads); no full-screen wipes. Check sheet + tools/sheet.sh: all clear.

## Order (source times)
| TL | Source | Line | Graphics |
|---|---|---|---|
| 0.00 | 1.78–9.92 | ⭐ HOOK "Jangan biar kereta hampa bau busuk, jadi sarang lipas, nanti orang nak naik pun tak lalu hampa. Ni spray ni je." | hook sign, lipas bubble, product tag |
| 8.14 | 10.83–14.12 | "Ni bau dia fresh, macam hampa baru keluar daripada car wash tu." | FRESH + CAR WASH bubbles |
| 11.43 | 19.42–20.50 | "Best dia," | edge wipe |
| 12.51 | 24.12–27.33 | "bau dia fresh, itulah sangat-sangat berguna." | SANGAT BERGUNA bubble |
| 15.72 | 27.33–28.60 | "Tekan dekat beg kuning bawah sekarang." (CTA, shown as the end card) | end card |
| 16.99 | 28.60–28.88 @0.4x | silent tail | end card |

## Cut
9.92–10.83 "Haa, tu," (filler) · 14.12–19.42 "Order hampa, stok gerak… Ya Allah, ni pun tengah ada harga promo" (order/stock/price) ·
20.50–24.12 "dia daripada water based, jadi tak bahaya. Lepas tu" (safety claim; "water based" not legible on the label at this size).
Retx (medium, preview): every word present, hook and CTA unclipped, no price/promo/claim words.

## Uncertain
"**hampa**" (northern "you"; large-v3 hears "apa") · "**sarang lipas**" (Whisper "saran lipat/lipah") · "**baru keluar**"
(large-v3; medium "bau pula/pulang") · "**beg kuning**" in the CTA (Whisper "begonya/begonin"; not captioned, end card says it)
· soft "**Ni**" at 10.84.

## Render
```
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out            # preview (~75s per render)
python3 edit.py <work>/master1080.mp4 transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap  # frame-00 -> ../cover.jpg
```

Final: **17.7s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -12.0 LUFS, sudah render (HyperFrames)
