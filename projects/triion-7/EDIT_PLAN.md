# Triion, video 7 ("Wajib ada satu dalam kereta", glovebox essentials kit): edit plan, preview v1 (HyperFrames)

Source: IMG_6983 (work141, 33.5s; voice ends 32.2) → Preview: **19.13s** (> 15s), 720×1280, 30fps, voice −11.5 LUFS.
Cover `cover.jpg` (1080×1536, IMG_6983 15.95s, bottle held up beside her face). Caption `CAPTION.md`. Safe zone: right 165,
bottom 435, top 165 (1080×1920). Engine = triion-4 (edit.py / check.py / sfx.py; data + theme; caption width now fitted to the
widest line, captions avoid the centre as a last resort, slim caption fallback when the full tag has no clear spot).

## Look
| Item | Value |
|---|---|
| Colours | manila `#EFE4C6` / `#E2D3AB`, khaki `#B9A36B` / `#8C7A45`, olive `#6B5E33`, signal red `#D62828` (deep `#A11A1F`), dark-brown ink `#2A2117`, cream `#FBF6E8` |
| Fonts | **Alfa Slab One** 400 (labels, stamps, CTA) + **Work Sans** 700/800/900 (captions, rows); OFL, licences in `fonts/`, `comp/`, `cover/` |
| Captions | manila luggage tags (cut corners, metal eyelet, red string loop, stitched border), red marker box on the spoken word, red stitched timer |
| Hook | two bigger tags: "Ya Allah, yang ni saya / memang wajib dah," (swings in on its string) → flips to "kena ada satu / dalam kereta."; red "WAJIB" rubber stamp thumps into a dashed slot on "wajib" |
| Labels (5 + end card) | hanging product tag (stamp "LETAK DALAM KERETA", generic bottle, "Spray pewangi kereta", checklist row "MAKAN APA-APA?" ticked on "makan") · vertical top-right tag "AMBIL TERUS / SPRAY / JE!" + check stamp · "SPRAY DEKAT / SOFA" tag with seat icon + check stamp · red check stamps inside the caption tags on "wangi" ×2 / "boleh" · 3-box KIT checklist in the bottom-left edge strip (ticks at the beats) · end: kicker tag "SPRAY PEWANGI KERETA" + red stitched `TEKAN BEG KUNING 🛒` button |
| Other | mini tags swing down the left edge strip on the 2 jump cuts; khaki webbing strap with red stitching + buckle = progress line at y 1350; music 108 bpm D major road-trip bed (marimba pluck, `sfx.py`); pop / stamp / tick / whoosh / ding |

Centre (160–920 × 480–1340) clear; head boxes from 0.4s gridded 216×384 proxy strips + zoomed 180×320 frames for the tight
windows (21.9–23.4, 25.2–26.2, dense 29.2–30.06; work dir `hg/`), pad 0.03, 44px margin; no full-screen wipes.
check.py + tools/sheet.sh (v4): all clear.

## Order (source times)
| TL | Source | Line | Graphics |
|---|---|---|---|
| 0.00 | 13.74–16.96 | ⭐ HOOK "Ya Allah, yang ni saya memang wajib dah, kena ada satu dalam kereta." | hook tags + WAJIB stamp |
| 3.22 | 16.96–18.97 | "Letak je dekat dalam kereta ni." | product tag from 18.75 (head out of frame) |
| 5.23 | 18.97–21.20 | "Nak makan apa-apa kat dalam kereta," | MAKAN APA-APA? tick |
| 7.46 | 21.50–23.48 | "Kita ambik terus spray je." | mini tag (cut) · SPRAY JE! tag |
| 9.44 | 23.48–26.24 | "Spray dekat sofa macam tu." | SOFA tag (25.15–26.25) |
| 12.20 | 26.24–27.12 | silent spray b-roll (natural trigger "psst") | — |
| 13.08 | 27.12–30.06 | "Dah wangi, spray kat atas ni pun boleh." | ✓ stamps; "boleh." in the top band (camera tilts up) |
| 16.02 | 30.83–32.22 | "Dah wangi." | mini tag (cut) · ✓ stamp (slim tag, top band) |
| 17.41 | 32.22–33.50 @0.75x | silent tail, bottle held up | end card |

## Cut
0–13.74 whole promo opener ("Promo ni bila-bila masa je boleh tamat… sayanglah kalau tak grab sekarang sebab harga dia tengah
jimat… harga… grab sekarang tahu") · 21.20–21.50 breath + blurry camera swing · 30.06–30.83 "Okay," (filler).
Retx (medium, preview): every kept word present ("Ya Allah…" hook start and final "dah wangi" unclipped), no price words.

## Uncertain
"wajib **dah**" (medium ×2 "dah"; large-v3 "wajiblah") · "**Nak** makan" (medium "I not" / "I nak"; large-v3 "Nak" p 0.12)
· "apa-apa **kat** dalam" (both models "kau"; captioned "kat") · "**ambik**" (medium; large-v3 "ambil") · "Letak **je**" (medium "saja"/"aje").

## Render
```
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out            # preview (~2 min per render)
python3 edit.py <work>/master1080.mp4 transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap  # frame-00 -> ../cover.jpg
```
`transcript.json` = Whisper medium (full clip); `transcript_large-v3_13.5-32s.json` = large-v3 on 13.5–32s (times relative to 13.5s).

Final: **19.1s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -11.9 LUFS, sudah render (HyperFrames)
