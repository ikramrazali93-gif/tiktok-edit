# Triion, video 1 ("Lepas buang sampah", eco clean-up): edit plan, preview v1 (HyperFrames)

Sources: IMG_6976 (work134, 23.0s) + IMG_6977 (work135, 26.8s), combined frame-exact with handles into
`<work>/master1080.mp4` (30.6s, `build_comb.py`) → Preview: **21.6s** (> 15s), 720×1280, 30fps, voice −11.5 LUFS.
Cover `cover.jpg` (1080×1536, combined 1.2s = IMG_6976 1.2s) · Caption `CAPTION.md` · Safe zone: right 165, bottom 435, top 165.
Product: car-care odour spray, generic name only ("spray pewangi kereta"); brand never written.
Engine = probiotik-6 (data + theme; label functions restyled). Engine tweaks: marks are face-aware (top-left, else
top-right, else skipped); the end card shows the product kicker inside the CTA box when the top panel cannot fit.

## Look
| Item | Value |
|---|---|
| Colours | fresh green `#2E9E5B` / `#1B6F40`, lime `#A6DB4E`, greys `#5D6B74` / `#AEB9C0` / `#E6EBEE`, paper `#FAFCFA`, charcoal ink `#1F2B33`, red cross `#E2553F` |
| Fonts | **Bricolage Grotesque** 800 (titles, pills) + **Outfit** 600/700 (captions, kickers); OFL, licences in `fonts/`, `comp/`, `cover/` |
| Labels (5 + end card) | recycle-bin badge "LEPAS BUANG / sampah" (top-right; stink lines on "busuk", mist + sparkles on "spray") · leaf chip "Tu dia, wangi!" + sparkle · checklist pill ☑ Angkut sampah → ☑ Buang sampah → ☒ Bau masih melekat · spray tag "SPRAY PEWANGI KERETA \| Refresh bau" · green sticker "SANGAT BERGUNA" + lime tick (top) · end: "SPRAY PEWANGI KERETA" + green `TEKAN BEG KUNING 🛒` |
| Other | paper captions, charcoal rim + green offset, green block on the spoken word, keywords deep green; numbered recycle badges on cuts; grey track + green fill progress line with a bin pin (left strip, hidden near faces); music 112 bpm D major (`sfx.py`), tick / pop / pow / boing / ding / whoosh |

Centre (160–920 × 480–1340) clear; head boxes (white hijab crown to below the face veil, glasses) every 0.5–1s from gridded
sheets, 44px margin; low labels are slim pills that fit between the centre box and the captions; no full-screen wipes.

## Order
| TL | Source | Line | Graphics |
|---|---|---|---|
| 0.00 | 6976 0.40–6.90 (2 pauses trimmed, punch-in 1.08) | ⭐ HOOK "Lepas buang sampah, bonet jadi busuk. Korang spray je ni. Ya Allah, tu dia wangi!" | bin badge · leaf chip |
| 5.72 | 6977 0.68–6.66 (pause trimmed, punch-in 1.06) | "Kita ni kan guna kereta ni untuk angkut sampah. Lepas tu bila dah buang sampah, bau tu masih melekat lah, hampa." | checklist pill |
| 11.38 | 6977 10.88–13.20 | "Refresh bau dia, hampa. Haa, hilang dah." | spray tag |
| 13.70 | 6976 20.44–23.00 | "Bau-bau kasut semua dah hilang." | (captions only) |
| 16.26 | 6977 24.06–26.42 | "Dua botol pun tak puas-puas. Sangat berguna tau." | sticker |
| 18.62 | audio 6977 16.53–17.13 over video 6977 21.60–23.90 (0.7× after the line, muted) | "Tekan beg kuning" (J-cut; veil hides the lips) | end card |

## Cut
6976: "Korang, sekarang ni last batch ni tinggal last stock aje. Ambil laju-laju. Nanti takut harga ni makin naik lagi untuk stock
seterusnya. Ambil sekarang, dapat harga diskaun, harga promo. Ambil laju-laju." (price / promo / scarcity / urgency) ·
"Sangat-sangat bermanfaat tau" (same point as 6977's "Sangat berguna tau").
6977: "Tak mahu, spr.. ni" (unclear) + 8.4–10.8 (no speech) · "Cepat-cepat. Ini siapa nak grab." · "sekarang sebelum harga ni tamat"
(only "Tekan beg kuning" kept; cut at 17.13 before the "s" of "sekarang", heard as "kunis" at 17.20) · "Ini stok tak banyak. Ambil
laju-laju. Siapa nak ambil tu." (picture of 21.6–23.9 reused muted for the end card).
No safety/health claim appears in either clip. Labels / cover never promise the smell is gone for good ("hilang" only in her captions).
Retx (medium on the preview): no price/promo words, no clipped words.

## Uncertain
"**bonet**" (large-v3 "Bonnet", medium "bawang naik"; she stands at the open car boot) · "**tu dia**" wangi (medium "tu kaya", large-v3
"Tori"/"teri"; no "s", so not "terus") · "**ni kan**" (large-v3 on the source + medium on the preview; medium on the source drops it) ·
"**hampa**" (large-v3; medium "ampun") · "**Haa**" (medium + large-v3 on the preview; not in the source transcripts) · "**puas-puas**" (medium; large-v3 "pun hampir").

## Render
```
python3 build_comb.py <scratchpad> <work>          # combined master1080.mp4 + proxy.mp4 + transcript.json
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out            # preview (~4 min per render)
python3 edit.py <work>/master1080.mp4 transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap  # frame-00 -> ../cover.jpg
```

Final: **21.7s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -12.2 LUFS, sudah render (HyperFrames)
