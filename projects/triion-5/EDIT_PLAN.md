# Triion, video 5 ("Macam tak masuk akal, bau macam car wash", road trip): edit plan, preview v1 (HyperFrames)

Source: IMG_6981 (work139, 28.8s, she sits in the open car door) → Preview: **18.05s** (> 15s), 720×1280, 30fps, voice −11.5 LUFS (file −12.2 I).
Cover `cover.jpg` (1080×1536, IMG_6981 26.0s) · Caption `CAPTION.md` · Safe zone: right 165, bottom 435, top 165.
Product: car-care odour spray, generic name only ("spray pewangi kereta"); brand never written.
Engine = triion-3 (data + theme; label functions restyled, new music bed + `psst` / `beep` SFX in `sfx.py`).

## Look
| Item | Value |
|---|---|
| Colours | sunset orange `#F46B1F` / `#C9500E`, navy ink `#14213D` / `#0C1630`, amber `#FFB43A`, coral `#EF5A4E`, cream map paper `#FFF4E2` |
| Fonts | **Righteous** 400 (titles, CTA) + **Hanken Grotesk** 700/800/900 (captions, kickers); OFL, licences in `fonts/`, `comp/`, `cover/` |
| Cards | cream map-paper cards with retro sunset stripes (amber / orange / coral) on a solid orange offset, navy outline |
| Labels (6 + end card) | route card "MACAM TAK MASUK AKAL / Bau macam car wash!" (dashed route draws, map pin drops on "car wash") · spray pill "Spray sekali, dua je" (mist puff + 1/2 counter) → "SPRAY \| pewangi kereta" · sunset card "BAU WANGI / Wangi!" → "Semerbak!" (sun rises over the road) · pill "Dah segar" (breeze) → "Rasa tenang" (steering wheel) · mini-map card "BOLEH / jalan jauh" (little car drives the winding road to the pin) · pin pill "Guna hat ni saja!" · end: chip "SPRAY PEWANGI KERETA" + orange `TEKAN BEG KUNING 🛒` |
| Other | navy captions with a dashed amber lane line, amber block on the spoken word, keywords amber; map-pin drop on the 12.8s cut (skipped where a face or card is near); left-edge road progress strip with a little car; music 112 bpm D major road-trip groove, tick / pop / pow / ding / whoosh / psst / beep |

Centre (160–920 × 480–1340) clear; head boxes (white hijab crown to below the face veil, glasses) every 0.5s from the gridded
proxy sheets (work139 headgrid1-3.jpg), 44px margin, plus her thumbs-up hand in the end card; cards sit top-left (she sits
right), slim pills fit between the centre box and the captions; no full-screen wipes. Checked with `check.py` + `tools/sheet.sh`.

## Order
| TL | Source | Line | Graphics |
|---|---|---|---|
| 0.00 | 0.50–2.10 + 2.54–4.44 (breath trimmed) | ⭐ HOOK "Macam tak masuk akal hampa, bau macam baru keluar daripada car wash." | route card |
| 3.50 | 4.50–7.56 (punch-in 1.04 from 5.68, camera on the back seat) | "Padahal kita spray sekali dua je kat sofa macam tu." | spray pill |
| 6.56 | 8.02–10.66 (1.05) | "Dah bau wangi dalam kereta, semerbak dah hampa." | sunset card |
| 9.20 | 10.70–11.62 + 11.62–14.34 (1.08) | "Dah segar, elok duduk dalam kereta pun rasa tenang." | segar → tenang pill |
| 12.84 | 14.70–16.55 | "Boleh jalan jauh kan." | pin drop · mini-map card |
| 14.69 | 17.64–19.00 (1.04) | "Tu, guna hat ni saja." | pin pill |
| 16.05 | picture 26.80–28.40 at 0.8×, muted, music only | her thumbs-up with the bottle | end card |

## Cut
19.00–26.80: "Selamat, dia water based (sikit). Sangat-sangat sesuai lah untuk kita, baby ke apa. Kalau duduk dalam kereta kan."
(safety claims; "water based" is part of the "selamat" sentence and goes with it) · 26.80–28.3 sign-off "Tu hampa (great / gerak?) terima
kasih" (unclear, models disagree; picture kept muted) · 16.55–17.32 "aa ni dia" filler · pauses 0.0–0.5, 2.10–2.54, 7.56–8.02, 14.34–14.70.
Retx (medium on the preview): no price / promo / safety words, no clipped words ("saja" heard as "sahaja").

## Uncertain
"**keluar daripada**" (source runs "kulap/kulak pada"; preview medium "keluar daripada") · "**bau wangi**" (source runs "berwangi",
preview "bawangi") · "**duduk dalam**" kereta (medium; large-v3 "dekat", preview "di dalam" — maybe northern "dok") ·
"**kat** sofa" (medium ×2; large-v3 "dekat") · "akal" is her northern "akai", "segar" heard "segan/segaq".

## Render
```
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 <work>/transcript.json <work>/sfx <work>/out            # preview (~1.5 min)
python3 edit.py <work>/master1080.mp4 <work>/transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap  # frame-00 -> ../cover.jpg
```

Final: **18.1s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -12.2 LUFS, sudah render (HyperFrames)
