# Triion, video 8 ("Tak kenal maka tak cinta", love-letter pastel): edit plan, preview v1 (HyperFrames)

Source: IMG_6984 (work142, 48.2s, she sits in the car with the bottle) → Preview: **32.48s**, 720×1280, 30fps, voice −11.5 LUFS
(whole file −12.1 with the music-only end card). Cover `cover.jpg` (1080×1536, IMG_6984 0.9s) · Caption `CAPTION.md` ·
Safe zone: right 165, bottom 435, top 165. Product: car-care odour spray, generic name only ("spray pewangi kereta"); brand never written.
Engine = triion-6 (data + theme only; `--comp-only` flag added to refresh `comp/data.js` for layout checks; `box_off()` generalises
`ruler_off()` so the envelope corners fade out near her head; `env()` tries one-line then two-line layouts and keeps the first that is clear).

## Look
| Item | Value |
|---|---|
| Colours | rose `#F2799F` / deep rose `#D8457A`, blush `#FFD3DE` / `#FFC0D0`, cream paper `#FFF8F3`, rose ink `#8A2A4E`, wine `#6B1E3C` |
| Fonts | **Courgette** 400 (script titles) + **Mulish** 700/800/900 (captions, kickers); OFL, licences in `fonts/`, `comp/`, `cover/` |
| Labels (7 + end card) | envelope "ORANG KATA / Tak kenal, maka tak cinta" (flap flips open, letter peeks out, heart wax seal pops on "cinta") · postage stamp "KALAU DAH KENAL / Berkali-kali repeat order" (postmark stamped on "repeat order") · pill "SPRAY ♡ pewangi kereta" (mist + hearts on "spray", "bumbung", "sofa") · pill "DUA SPRAY ♡ bau macam car wash!" (two hearts count in) · envelope "SANGAT-SANGAT / Berguna!" · lined note with washi tape "ADA BAU?" (ayam goreng, ikan, kepam, kasut, kusyen peluh written in on her words) · envelope "NI UNTUK KITA / Kurangkan bau tu" (two lines, top right) · end: closed envelope "SPRAY PEWANGI KERETA / Tak kenal maka tak cinta ♡" + rose `TEKAN BEG KUNING 🛒` |
| Other | captions = cream letter slips, rose border + dashed stitch + heart seal, rose block on the spoken word, keywords deep rose; heart bursts on "Dah wangi dah" and "Yang ni"; rose envelope corners at the 4 safe-frame corners; thin rose ribbon progress line with a travelling heart on the top safe edge; music 88 bpm F major music-box bed (heartbeat thump, warm pad); pop / tick / ding / shine / whoosh / psst / pow |

Centre (160–920 × 480–1340) clear; head boxes (white hijab crown to below the face veil, glasses) every 1s (+11.5s) from the gridded
proxy sheets (work142 hg1/hg2.jpg, lean.jpg), 44px margin; no full-screen wipes. Checked with `check.py`, `tools/sheet.sh` and a
headless read of `window.__placement` (every caption / label / end-card part `clear`).

## Order
| TL | Source | Line | Graphics |
|---|---|---|---|
| 0.00 | 2.19–6.50 + 7.30–8.80 (punch-in 1.06) | "Orang kata kalau tak kenal maka tak cinta. Kalau dah kenal, berkali-kali repeat order." | ⭐ HOOK envelope → stamp |
| 5.81 | 9.80–12.02 + 12.68–14.12 | "Spray je dekat mana? Dekat atas bumbung ke? Dekat sofa ke?" | product pill |
| 9.47 | 16.82–18.10 | "Dah wangi dah." | heart burst |
| 10.75 | 21.92–25.54 | "Kan? Dua spray saja tadi dah bau macam baru keluar daripada car wash." | DUA SPRAY pill |
| 14.37 | 25.88–26.52 + 27.30–35.39 | "Yang ni sangat-sangat berguna kalau anak makan, tumpah ayam goreng ke apa. Kalau ada bau, bau ikan, kalau bau kepam, bau kasut." | Berguna envelope · note |
| 23.10 | 36.77–42.08 | "Kusyen ni masam-masam peluh kan? Ha, ni untuk kita kurangkan bau tu, apa, boleh spray ni." | note (kusyen) · Kurangkan envelope |
| 28.41 | 0.40–2.17 | "Nak cuba satu dulu pun boleh." (her opener, moved to the end as a soft CTA) | end envelope |
| 30.18 | 45.60–47.90, muted | she holds the bottle up (veil hides the lips) | TEKAN BEG KUNING |

## Cut (IMG_6984)
0.0–0.4 lead-in · 6.5–7.3 "hmm" · 8.8–9.8 "Apa tu?" (unclear) · 12.0–12.7 "Haa" · 14.1–16.8 "Allah. Spray dekat sofa ke? Haa" (repeat) ·
18.1–21.9 "Dah bau macam bau keluar daripada car wash. Haa" (weaker of the two car-wash lines) · 26.5–27.3 pause ·
35.4–36.8 "bau… apa tu" + pause (unclear) · 42.1–48.2 "In sya Allah… ter… ter… Wangi (dah reta / nak kita) ambil tu je laju-laju sebelum
harga promo ni tamat" (price / urgency; "wangi" runs straight into the next words, so it does not stand cleanly; picture 45.6–47.9 reused muted).
"Nak cuba satu dulu pun boleh" helps as the closing soft CTA (no price / urgency) but would weaken the opener, so it moved to the end.

## Uncertain
"**anak makan**" (medium "anak hampir makan", large-v3 "anak apa makan", preview re-transcription "anak nak makan": a short word may sit
between) · "**tumpah**" (large-v3 "tumpuh", medium "tu hampir") · "**Kalau** ada bau" / "**kalau** bau kepam" (all runs "Kau", once "ke": read as fast "kalau") ·
"**kepam**" (all "kepamis") · "**baru** keluar" (both "bau keluar/kelak", her northern "baru keluaq") · "**peluh**" (large-v3; medium "perlu") ·
"**Kan?**" / "**Dua**" timing at 21.9–22.8 (merged in the envelope).

## Render
```
python3 sfx.py <work>/sfx
python3 edit.py <work142>/proxy.mp4 <work142>/transcript.json <work>/sfx <work>/out            # preview (~2 min)
python3 edit.py <work142>/master1080.mp4 <work142>/transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap  # frame-00 -> ../cover.jpg
```

Final: **32.5s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -12.2 LUFS, sudah render (HyperFrames)
