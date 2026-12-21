# Triion, video 4 ("Ramai dah pesan: spray kat sofa, cushion", car dashboard HUD): edit plan, preview v1 (HyperFrames)

Source: IMG_6980 (work138, 31.4s, inside the car, watermelon cushion on her lap) → Preview: **24.18s** (> 15s), 720×1280,
30fps, voice −11.5 LUFS (−12.3 integrated with music). Cover `cover.jpg` (1080×1536, IMG_6980 16.7s, bottle held up beside
her face, eyes open). Caption `CAPTION.md`. Safe zone: right 165, bottom 435, top 165 (1080×1920). Engine = triion-2 (data +
theme only; `modes` / `gauge` / `meter` / `tag` / `status` / `warn` label styles, HUD plates, speedo hook, scan beams, speed
tape and odometer progress are new).

## Look
| Item | Value |
|---|---|
| Colours | smoked black glass `#051018` / `#0C2432`, neon cyan `#2BF0FF` (mid `#17C9E2`, deep `#0A7E93`), ice white `#E8FDFF`, mute `#6F8C99`; amber `#FFB52E` only for warning lights, red `#FF4D5E` only for the speedo red line |
| Fonts | **Orbitron** 700/900 (hook, gauges, meter, CTA) + **Chakra Petch** 600/700 (captions, rows, chips); OFL, licences in `fonts/`, `comp/`, `cover/` |
| Hook | two-line HUD display in the bottom band ("Ramai dah / repeat order tau ni.") with a mini speedometer: needle revs into the red line across "repeat order"; a cyan beam scans it on and off |
| Labels (6 + end card) | mode panel "SPRAY KAT" (SOFA / CUSHION LEDs light as spoken) · round gauge "FRESH" / "BAU KERETA" (arc sweeps on "ter-refresh") · level meter "WANGI" (bars step up on "wangi-wangi") · product readout "SENANG SIMPAN" chip + generic bottle + "Spray pewangi kereta" · status dial "SANGAT / BERGUNA" (check on "berguna") · amber warning lights MAKAN / BAU BUSUK / BAU SAMPAH, scanned off on "spray je", then cyan "DAH BAU FRESH" · end: kicker "SPRAY PEWANGI KERETA" + engine-start `TEKAN BEG KUNING 🛒` button |
| Other | HUD caption plates (chamfered, corner brackets, solid cyan bar on the spoken word, scan-line timer); cyan scan beam down the left edge strip on 4 jump cuts; slow speed tape in the bottom-left edge strip; thin odometer progress line at y 1348 with a glowing chevron; music 100 bpm A minor night-drive bed (pulsing 8th bass, soft square arp, `sfx.py`); blip / count / scan / warn / tick / ding / whoosh |

Instruments live in the top-left gutter beside her head (she sits close on the right; free width 252–447px), so they are
compact. Centre (160–920 × 480–1340) clear; head boxes read once from 0.4s gridded 216×384 proxy strips (`_RAW`, pad 0.03),
44px margin; no full-screen wipes. check.py + tools/sheet.sh: all clear.

## Order (source times)
| TL | Source | Line | Graphics |
|---|---|---|---|
| 0.00 | 1.58–3.90 | ⭐ HOOK "Ramai dah repeat order tau ni." | hook display + speedo |
| 2.32 | 4.18–6.88 | "Spray dekat sofa, cushion kereta ni." | SPRAY KAT panel |
| 5.02 | 7.44–10.44 | "Bau kereta ter-refresh, tak ada lagi bau kepam." | scan · FRESH gauge |
| 8.02 | 11.92–13.94 | "Spray kat bantal macam ni," | scan |
| 10.04 | 14.72–21.54 | "dah wangi-wangi. Senang je, simpan kat tepi ni, kat dalam kereta. Sangat-sangat berguna. Nak makan, bau busuk," | WANGI meter · product card · status dial · warning lights |
| 16.86 | 22.92–24.48 | "bau sampah ke, apa-apa," | scan · BAU SAMPAH light |
| 18.42 | 26.12–26.74 | "spray je," | scan · lights off |
| 19.04 | 27.31–30.70 | "dah bau fresh. Tak adalah malu kalau orang naik kereta kita kan." | DAH BAU FRESH |
| 22.43 | 30.70–31.40 @0.4x | silent tail | end card |

## Cut
3.90–4.18 pause · 6.88–7.44 "Haa," · 10.44–11.92 "tu. Tu dia," · 13.94–14.72 "haa, kan" (fillers) ·
21.54–22.92 "luk-luk dalam kereta ke," (unclear word, both Whisper models "luk-luk") ·
24.48–26.12 "jadi sarang lipas ke, ba…" (unclear tail + pause) · 26.74–27.31 "haa" (filler).
No price / promo / scarcity / safety lines in this clip. Retx (medium, preview): every kept word present, hook unclipped
("ramai dari pi order tu, ni spray…"), no price words.

## Uncertain
"**repeat order**" in the hook (large-v3 ×3 "dah repeat order tau doh, ni"; medium "daripada pesan" / "dari pi order";
captioned "tau ni" without "doh") · "**ter-refresh**" (large-v3; medium "terlalu fresh" / "tu, ni fresh") · "**kepam**"
(both models "kepamis") · "**Nak** makan" (large-v3 + medium on preview; medium on source "anak").

## Render
```
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out            # preview (~2 min per render)
python3 edit.py <work>/master1080.mp4 transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap  # frame-00 -> ../cover.jpg
```

Final: **24.2s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -12.3 LUFS, sudah render (HyperFrames)
