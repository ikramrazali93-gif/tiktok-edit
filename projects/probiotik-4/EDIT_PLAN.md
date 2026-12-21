# Probiotik, video 4 ("Kualiti & review", magazine spotlight): edit plan, preview v1 (HyperFrames)

Source: IMG_4859 (work128), iPhone HEVC, **30.7s** → Preview: **17.6s** (> 15s), 720×1280, 30fps, −11.5 LUFS integrated (with music).
Cover `cover.jpg` (1080×1536, frame 16.3s) · Caption `CAPTION.md` · Safe zone: right 165, bottom 435, top 165 (1080×1920).
Angle: **KUALITI & REVIEW**: her line "Kualiti produk ni memang tak dinafikan lah" as a magazine pull-quote → packaging → jar spotlight → halal + feedback → "pengguna sangat-sangat ramai" → "baca review kat beg kuning" → end card. Engine = probiotik-2 (data + theme only; label functions restyled).

## Look
| Item | Value |
|---|---|
| Colours | ink `#151311`, cream paper `#F7F0E4`, coral `#FF6B55` / deep coral `#DE4A33` |
| Fonts | **DM Serif Display** regular + italic (pull-quotes, titles, folios) + **Manrope** 500/700/800 (captions, kickers); OFL, licences in `fonts/`, `comp/`, `cover/` |
| Labels (6 + end card) | hook pull-quote "SOROTAN · KUALITI" + her words typed in word by word under coral quote marks (top band) · black tab "PACKAGING / lagi lah!" · cover line "SOROTAN / Probiotik" on the jar beat · index chips "01 Ada halal" → "02 Banyak sangat feedback" (bottom band) · "RAMAI PENGGUNA" + 5 monoline people · "Baca review → BEG KUNING 🛒" · end: "KUALITI \| “Memang tak dinafikan”" + coral `TEKAN BEG KUNING 🛒` |
| Other | cream paper captions with hard black print offset, coral block on the spoken word, keywords coral; folio numbers on cuts (top-left); hairline column-rule progress bar with coral diamond (left strip); music 90 bpm A minor lounge (`sfx.py`), tick / pop / ding / whoosh |

Quote marks only around HER words (no review bubbles). Centre (160–920 × 480–1340) clear; head boxes from one gridded sheet (`_RAW`, pad 0.03) + jar boxes in the close-ups (`_JAR`), 44px margin; no full-screen wipes.

## Order
| TL | Source | Line | Graphics |
|---|---|---|---|
| 0.00 | audio 1.30–1.61 + 2.22–4.84 / pic 0.05–2.98 (jar close-up) | ⭐ HOOK "Kualiti produk ni memang tak dinafikan lah." | pull-quote |
| 2.93 | 5.12–7.72 | "Kalau dia punya packaging tu lagi lah," | PACKAGING tab |
| 5.53 | 3.05–4.20 muted | jar spotlight | SOROTAN / Probiotik |
| 6.68 | 11.27–15.02 | "Yang bagusnya dia ada halal dan banyak sangat feedback." | 01 / 02 chips |
| 10.43 | 26.71–28.57 | "Memang pengguna dia sangat-sangat ramai." | RAMAI PENGGUNA |
| 12.29 | 15.64–18.02 | "Boleh baca dekat beg kuning dia, review-review dia semua." | Baca review → BEG KUNING |
| 14.67 | 28.62–30.70 muted, 0.7× | end card | masthead + CTA |

## Cut
0.00–1.24 "Untuk kesan dan" (efficacy) · 1.72–2.21 "harga" (price) · 8.34–10.12 "dah produk pun berkesan kan" (claim) · 15.40–15.62 "Apa/Hampa" (unclear) ·
18.02–20.38 "insyaAllah banyak yang berkesan lah" (claim) · 20.54–22.04 "Okay, teri cakap dekat beg kuning" (CTA verb unclear: "cakap/tekan/cekup"; end card carries the CTA) ·
22.22–26.40 "sementara masih ada lagi stok. Stok dia laju tahu hampa, sebab" (scarcity) · 28.66–30.14 "Kekat sekarang!" (unclear + urgency; picture reused muted).
Retx (medium): no price/promo words, no clipped words; large-v3 on the preview hook: "Kuali(ti) produk ni memang tak dinafikan lah."

## Fix pass
Hook second splice 2.15 → 2.22 ("ga" remnant heard as "kau") · review start 15.54 → 15.64 (ghost "Aku") and end 18.07 → 18.02 ("semua ni") ·
labels enlarged; "Baca review" chip slimmed and review zoom dropped so it fits the top band (was crowding the caption) · end masthead one line.

## Uncertain
"**Kualiti**" (hook; fast "-ti", both models hear "Kuali" after the splice) · "**halal**" (medium "hal lah"/"highlight", large-v3 "halal") · "**beg kuning**" (fast: "Bek Kuni"/"bagku ni").

## Render
```
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out            # preview (~100s per render)
python3 edit.py <work>/master1080.mp4 transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap  # frame-00 -> ../cover.jpg
```

Final: **17.7s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -11.5 LUFS, sudah render (HyperFrames)
