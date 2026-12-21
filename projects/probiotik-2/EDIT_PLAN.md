# Probiotik, video 2 ("Jangan duk fikir banyak", doodle thought-bubbles): edit plan, preview v1 (HyperFrames)

Source: IMG_4865 (work133), iPhone HEVC HLG, **36.0s** → Preview: **16.2s** (> 15s), 720×1280, 30fps, voice −11.5 LUFS target (measured −12.2 integrated with music).
Cover `cover.jpg` (1080×1536, frame 29.8s) · Caption `CAPTION.md` · Safe zone: right 165, bottom 435, top 165 (1080×1920).
Angle: **JANGAN DUK FIKIR BANYAK**: playful "stop overthinking" talk → her definition "probiotik ni bakteria yang baik" → CTA. Engine = perangkap-cicak-9 (data + theme only).

## Look
| Item | Value |
|---|---|
| Colours | lilac `#CDB8F5` / deep lilac `#7C5BD3`, mint `#A8EFD2`, cream `#FFFCF5`, plum ink `#3B2B5E` |
| Fonts | **Mali** 500/600/700 (captions, labels) + **Gochi Hand** (hand-lettered headers, hook line); OFL, licences in `fonts/`, `comp/`, `cover/` |
| Labels (4 + end card) | hook thought bubble "Duk fikir apa tu?" → "Jangan duk fikir banyak-banyak!" (scribble cloud crossed out, mint marker; bottom band) · doodle meter "Fikir: Banyak → Sikit" on "Tak bolehlah macam tu" (top band) · sticker "Ni dia! Probiotik" + sparkles on the jar push-in (bottom band) · definition card "Probiotik =" / "bakteria yang baik" + 3 smiley microbes (top band) · end: cloud title card "bakteria yang baik / Probiotik" + mint `TEKAN BEG KUNING 🛒` |
| Other | cream doodle captions (SVG-turbulence wobble outline, lilac offset), mint marker on the spoken word, keywords deep lilac; thought-dot marks on cuts (top-left); dotted pencil progress line (left strip); music 96 bpm in F (`sfx.py`), pop / tick / ding / whoosh |

Centre (160–920 × 480–1340) left clear; head boxes read once from 1 fps gridded sheets (`_RAW`, pad 0.03), 44px margin; no full-screen wipes.

## Order
| TL | Source | Line | Graphics |
|---|---|---|---|
| 0.00 | 0.52–4.22 | ⭐ HOOK "Hai, duk fikir apa tu? Jangan duk fikir banyak-banyak." | thought bubble |
| 3.70 | 4.56–5.665 | "Tulah, duk fikir banyak," | captions |
| 4.80 | 18.40–19.78, 20.25–21.28 | "Tak bolehlah macam tu. Apa tengok ni?" ("Okay" cut) | meter |
| 7.22 | 33.00–35.00 muted | jar pushed to the lens | "Ni dia! Probiotik" |
| 9.22 | 27.985–29.52 | "Probiotik ni adalah bakteria yang baik." | definition card |
| 10.75 | pic 29.56–30.96 / audio 21.36–22.76 | "Tekan beg kuning ni sekarang," | (definition card ends) |
| 12.15 | 31.89–32.88 | "Jangan fikir banyak-banyak dah." | captions |
| 13.14 | 10.72–13.74 muted | end card (last caption holds 0.55s, then CTA) | title card + CTA |

## Cut
5.69–12.82 "ish macamana la nak usus sihat, badan sihat, kulit sihat, nak cantik-cantik raya ni" (health) · 13.34–17.32 "Baju dah boleh
cantik dah. Nanti tiba-tiba kulit tak cantik sayangnya" (skin claim) · 19.85–20.13 "Okay" (filler) · 22.80–27.64 "kalau apa nak raya ni,
apa segat-segat insyaAllah ni membantu" (claim; picture reused muted for the end card) · 27.70–27.96 false start before "Probiotik" ·
29.94–31.86 second "Tekan beg kuning… harga tengok promo" (price/promo; first CTA's audio used instead) · 33.48–34.14 "Check out laju-laju"
(urgency; picture reused muted). Retx: no price/promo words, no clipped words; large-v3 on the preview: "Probiotin ni adalah bakteri yang baik.
Tekan … ni sekarang".

## Fix pass
Definition line start moved 27.665 → 27.985 (cut tests: earlier starts re-transcribed an extra syllable "Tunggu"/"Be-") · end-card picture
10.60 → 10.72–13.74 so the title card fits above her head · section headers enlarged (Gochi Hand 40px), meter marker stops short of "Sikit".

## Uncertain
"**Probiotik**" (soft first syllable after a false start; ASR "Perpro biot"/"Probiotin") · "**beg kuning**" (fast: "bagku ni") · "**Apa** tengok ni?" (large-v3 "Abang").

## Render
```
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out            # preview (~60s per render)
python3 edit.py <work>/master1080.mp4 transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap  # frame-00 -> ../cover.jpg
```

Final: **16.2s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -12.2 LUFS, sudah render (HyperFrames)
