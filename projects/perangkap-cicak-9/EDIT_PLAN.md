# Perangkap cicak & lipas, video 9 ("Rumah siapa je tak ada cicak?", minimal Swiss infographic): edit plan, preview v1 (HyperFrames)

Source: IMG_4875, iPhone HEVC HLG, **30.9s** → Preview: **18.2s** (> 15s), 720×1280, 30fps, voice −11.5 LUFS target (measured −12.0 integrated with music).
Cover `cover.jpg` (1080×1536, frame 12.0s) · Caption `CAPTION.md` · Safe zone: right 165, bottom 435, top 165 (1080×1920).
Angle: **RUMAH SIAPA JE TAK ADA CICAK?** every-home problem, "susah nak hilangkan" → keep a box on hand. Engine = perangkap-cicak-7 (data + theme only).

## Look
| Item | Value |
|---|---|
| Colours | trap red `#E1251B`, off-white `#F7F5F0`, ink `#111`, grey `#77756F` |
| Font | **Inter Tight** 500/700/800 (neo-grotesk, OFL; licence in `fonts/`, `comp/`, `cover/`) |
| Labels (5 + end card) | hook card "01 Setiap rumah · Rumah siapa je tak ada [cicak?→lipas?]" (bottom band, red word slot) · scale `Senang ——■ Susah` (top band) · legend "Untuk 01 Cicak / 02 Lipas" (top-left) · numeral "Dalam 1 kotak" counting 1→**10** on "sepuluh" (top-left) · check box `Sedia sekotak di rumah` (top band) · end: title card "05 Perangkap gam · Perangkap cicak & lipas" + red `TEKAN BEG KUNING 🛒` |
| Other | off-white captions with ink hairline + red index block, red block on the spoken word, keywords red; numbered section marks 02–04 on cuts (top-left); hairline ruler progress bar (left strip); music 104 bpm in B♭ (`sfx.py`), tick / ding / whoosh |

Centre (160–920 × 480–1340) left clear; head boxes read once from a 1 fps grid (`HEADS`, pad 0.03), 44px margin; no full-screen wipes.

## Order
| TL | Source | Line | Graphics |
|---|---|---|---|
| 0.00 | 14.92–18.40 | ⭐ HOOK "Rumah siapa je tak ada cicak? Rumah siapa je tak ada lipas?" | hook card |
| 3.48 | 18.40–21.34 | "Kan? Nak hilangkan itu memang susah." | scale |
| 6.42 | 10.50–14.52 | "Tahu tak ni apa dia ni? Ni perangkap cicak dan perangkap lipas." | legend |
| 10.44 | 5.46–8.70 | "Ni satu kotak ni banyak, ada sepuluh." | numeral 10 |
| 13.68 | 21.62–23.52 | "Kita nak banteras dia." | check box |
| 15.58 | 28.00–30.60 muted | end card (last caption holds 0.5s, then CTA) | title card + CTA |

## Cut
0–4.8 "Kalau beli satu tak berbaloi, beli sepuluh baru betul-betul berbaloi" (value/price talk) · 9.6–10.48 "Haa. Okey" (filler) ·
21.36–21.6 "Okey" · 23.62–27.32 "[Aje?] kita banteras dia beramai-ramai, keturunan-keturunan dia" (first word unclear in medium/large-v3,
cut tests left an extra syllable; repeat of the line before; elimination hyperbole) · 27.32–30.87 "Ambil laju-laju, murah…
Harga promo…" (price/promo; picture reused muted for the end card). Retx: clean, no price/promo words.

## Fix pass
Numeral card made narrower (it did not fit left of her head and fell into the centre) · scale + check note moved to the top band
(the band above the captions is too short) · CTA start moved after the last caption so it sits in the bottom band · reveal cut
10.52→10.50 (retx "Dah, ini" → "Tahu tak, ini") · hook word slot baseline fixed · scale marker class clash fixed.

## Uncertain
"**Tahu tak** ni apa dia ni?" (soft, fast; medium/large-v3 in context say "tahu tak") · "**Ni** satu kotak" (medium "Nampak ni"; only a faint mumble before "ni").

## Render
```
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out            # preview (~75s per render)
python3 edit.py <work>/master1080.mp4 transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap  # frame-00 -> ../cover.jpg
```

Final: **18.2s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -12.0 LUFS, sudah render (HyperFrames)
