# Perangkap cicak & lipas, video 7 ("Mak-mak mesti ada", kitchen recipe card): edit plan, preview v2 (HyperFrames)

Source: IMG_4873, iPhone HEVC HLG, **40.9s** → Preview v2: **21.6s** (> 15s), 720×1280, 30fps, voice −11.5 LUFS target.
Cover `cover.jpg` (1080×1536, frame 12.0s) · Caption `CAPTION.md` · Safe zone: right 165, bottom 435, top 165 (1080×1920).
Angle: **MAK-MAK MESTI ADA**, a kitchen essential (set it under the kitchen cabinet). Engine = perangkap-cicak-5 (data + theme only).

## Look
| Item | Value |
|---|---|
| Colours | tomato `#D7392B`, cream `#FFF6E3`, olive `#6B7F2A`, warm ink `#3A2A1F`, red-and-white gingham |
| Fonts | **Caveat** 700 (handwritten labels) + **Fraunces** 500/700 (captions, headers), OFL, licences in `fonts/`, `comp/`, `cover/` |
| Labels (7 + end card) | hook recipe card "✿ Resepi dapur kita · Mak-mak ni / mesti kena ada / lah ni!" (bottom band, written in on her words) · jar-lid tags `Lipas` · `Cicak` (top-left) · title card `Perangkap cicak & lipas` with a tomato · steps `1 Umpan ada sekali` · `2 Buka gam, tabur umpan` · `3 Pasang bawah dapur` · end: `Tekan beg kuning 🛒` + small title card |
| Other | cream caption strip with gingham top edge + tomato chip; gingham corner fold on cuts (top-left); gingham ribbon progress bar (left strip); music 94 bpm in D (`sfx.py`), pop/ding/whoosh |

Centre (160–920 × 480–1340) left clear; head boxes read once from a 1 fps grid (`HEADS`, pad 0.03), 44px margin; no full-screen wipes.

## Order
| TL | Source | Line | Graphics |
|---|---|---|---|
| 0.00 | 14.96–16.80 | ⭐ HOOK "Mak-mak ni mesti kena ada lah ni." | hook recipe card |
| 1.84 | 6.76–8.74 / 9.50–10.70 | "Apa dia ni? Tahu tak apa dia? Mesti tak faham kan?" | |
| 5.02 | 10.92–14.92 | "Ni dia perangkap lipas, perangkap cicak ni sangat berguna lah." | Lipas · Cicak |
| 9.02 | 28.30–29.90 muted | (she holds trap + box), music only | title card |
| 10.62 | 17.28–23.40 | "Hat ni sekali dengan umpan dia bagi. Dalam ni ada gam. Lepas dah buka gam, tabur umpan dia." | steps 1, 2 |
| 16.20 | 23.40–25.60 + 26.80–27.58 | "Pasanglah perangkap duduk kat bawah dapur. Memang sesuai." | step 3 |
| 19.18 | 34.00–36.20 @0.9x muted | end card (last caption holds 0.5s, then CTA) | title card (top band) + CTA |

## Cut
0–6.6 "Serbis-serbis, produk-produk, tukar banyak-banyak dah. Ni hat ni kita nak suggest" (unclear) · 25.58–26.74
"ke, mana-mana ke" (Whisper "kau buat mari kau") · 27.8–33.0 "Apa dia? Gunalah ni untuk kita hapuskan keturunan…"
(overclaim; picture reused muted) · 33.0–39.1 "ambil laju-laju sekarang. Harga tak masuk akal. Ish promo. Jimat dia harga
dia" (price/promo; picture reused muted) · 39.4–40.87 "Amik-amik satu kotak ada banyak": cut points 40.22 / 40.02 / 40.05
all re-transcribed with an extra syllable before "satu", and "banyak" is cut short by the end of the file, so the line was not clean.
Retx: no price/promo words.

## Fix pass (after review)
"Tahu dah" → "Tahu tak" (large-v3 + retx) · "dapur" block made contiguous with "tabur" (the "P" of Pasanglah was being
clipped: retx "Asal lah" → "Pasanglah") · end card shortened before the 37s push-in so the recipe title card fits in the
top band (it had been skipped and then squeezed beside the CTA) · last caption holds into the end card.

## Uncertain
"Tahu **tak** apa dia?" (medium "dah"); "perangkap **duduk kat** bawah dapur" (large-v3 "kat tu tok": dialect "dok"?).

## Render
```
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out            # preview (1m–2m30s per render)
python3 edit.py <work>/master1080.mp4 transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap  # frame-00 -> ../cover.jpg
```

Final: **21.6s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -11.8 LUFS, sudah render (HyperFrames)
