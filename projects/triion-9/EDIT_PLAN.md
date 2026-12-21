# Triion, video 9 ("Standby satu dalam kereta, balik kampung", highway road signs): edit plan, preview v1 (HyperFrames)

Source: IMG_6985 (work143, 31.3s) → Preview: **23.83s** (> 15s), 720×1280, 30fps, voice −11.5 LUFS (mix −12.2).
Cover `cover.jpg` (1080×1536, IMG_6985 26.3s, bottle held up beside her). Caption `CAPTION.md`. Safe zone: right 165,
bottom 435, top 165 (1080×1920). Engine = triion-7 (edit.py / check.py / sfx.py; data + theme). Engine changes: hook
chunks by timeline block (lines are re-ordered), caption `tab` plates, stamp kinds.

## Look
| Item | Value |
|---|---|
| Colours | sign green `#00754A` (deep `#00512F`), white, amber `#FFC20E` / `#C98F00`, sign ink `#0A2A1C`, prohibition red `#D7262E`, asphalt `#2C3135`, silhouette green `#0F3B2B` on cream `#F6F2E4` |
| Fonts | **Overpass** 700/800/900 (Highway-Gothic style: captions, end card) + **Big Shoulders Display** 800/900 (sign labels, plates); OFL, licences in `fonts/`, `comp/`, `cover/` |
| Captions | green expressway guide signs (white inset border, corner bolts, sheen), amber marker box on the spoken word, white dashed lane line timer |
| Hook | two bigger gantry signs: "Standby je satu / dalam kereta." (drops in, route shield "1" thumps on "satu") → turns over to "Dah senang tu / nak balik kampung," (kampung pictogram + amber exit arrow drawn on "kampung") |
| Labels (5 + end card) | guide sign "KELUAR / ↗ BALIK KAMPUNG / ↑ KEMAS KERETA" (top-left) · round prohibition sign over a car-wash pictogram + plate "TAK PAYAH / CAR WASH", slash on "car" (top-left) · amber plate "SPRAY PEWANGI KERETA" (bottle) on the "Spray ni dah bau wangi" sign · white plate "BAU KEPAM" struck through on "kepam" · check plates on "hilang" / "berguna", shield "1" on the last "satu" · end: green sign "SPRAY PEWANGI KERETA" (kampung pictogram) + amber `TEKAN BEG KUNING 🛒` sign |
| Other | kampung skyline silhouette (rumah kampung on stilts + 2 coconut trees) at the left end of an asphalt-road progress line (y 1357) on which a little car drives home right→left; yellow chevron board on the jump cut; music 98 bpm G major I-vi-IV-V drive bed (`sfx.py`); pop / stamp / tick / whoosh / ding |

Centre (160–920 × 480–1340) clear; head boxes from 0.4s gridded 216×384 proxy strips + 180×320 zoom of 9.0–12.9
(work dir `hg/`), pad 0.03, 44px margin; no full-screen wipes. check.py + tools/sheet.sh: all clear.

## Order (source times; her face veil hides her mouth, so the picture runs on under the moved line = L-cuts)
| TL | Voice | Picture | Line | Graphics |
|---|---|---|---|---|
| 0.00 | 3.52–7.67 | 3.52–7.67 | ⭐ HOOK "Standby je satu dalam kereta. Dah senang tu nak balik kampung," | gantry signs, shield, exit pictogram |
| 4.15 | 7.87–9.28 | 7.67–9.08 | "nak kemas-kemas kereta kan." | road + kampung skyline from 4.25 |
| 5.56 | 1.77–3.47 | 9.08–10.78 | "Tak payah fikir-fikir dah ni." (moved) | guide sign |
| 7.26 | 10.42–12.32 | 10.78–12.68 | "Tak payah dah nak pergi car wash." | prohibition sign |
| 9.16 | 12.93–20.95 | 12.68–20.70 | "Spray ni dah bau wangi semerbak, dah hilang, dah bau kepam-kepam, bau apa peluh-peluh melekat dekat cushion," | plates, ✓ "hilang" |
| 17.18 | 21.42–22.08 | 22.26–22.92 | "InsyaAllah." | chevron (the one jump cut) |
| 17.84 | 22.92–26.90 | same | "Dah sangat-sangat berguna kan? Standby satu dalam kereta okey?" | ✓ "berguna", shield "1" |
| 21.82 | — | 26.90–28.90 | silent tail, bottle up to the lens | end card |

## Cut
0–1.77 back-seat shot + "Hmm" · 7.67–7.87 "kau" · 9.28–10.42 "Ha ni" · 12.32–12.93 "ke apa kau" · 20.95–21.42 "ke apa kau"
· 22.08–22.92 "Hmm" · 26.90–29.5 "Kita/Kena dah satu mami-mami" (unclear: medium "Kita…", large-v3 "Kena…") · 28.9–31.3 she turns away.
Retx (medium, preview): every kept word present (hook "Standby…" and CTA "…okey?" unclipped), no price words.

## Uncertain
"senang **tu**" (large-v3 ×2 "tu", medium none) · "Tak payah **dah** nak pergi" (large-v3 "tu") · "**car** wash" (weak "car";
large-v3 p 0.11) · "**Spray** ni" (soft "Sp", medium hears "free") · "**dekat** cushion" (medium in context "kat") · "**okey**?" (large-v3 drops it).

## Render
```
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out            # preview (~3 min per render)
python3 edit.py <work>/master1080.mp4 transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap  # frame-00 -> ../cover.jpg
```
`transcript.json` = Whisper medium (full clip); `transcript_large-v3.json` = large-v3 (full clip).

Final: **23.8s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -12.2 LUFS, sudah render (HyperFrames)
