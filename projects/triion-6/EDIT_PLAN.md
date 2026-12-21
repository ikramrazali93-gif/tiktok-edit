# Triion, video 6 ("Satu kereta semerbak", hanging air-freshener tag): edit plan, preview v1 (HyperFrames)

Voice source: IMG_6982 (work140, 22.0s, she sits in the car) → Preview: **16.06s** (> 15s), 720×1280, 30fps, voice −11.5 LUFS
(speech part −12.1, music-only parts ≈ −17). Usable speech is only 8.0s, so muted spraying / product b-roll of the same product
(IMG_6983 = work141, IMG_6980 = work138, picture only) under a generated music bed carries the rest.
Cover `cover.jpg` (1080×1536, IMG_6982 2.8s) · Caption `CAPTION.md` · Safe zone: right 165, bottom 435, top 165.
Product: car-care odour spray, generic name only ("spray pewangi kereta"); brand never written.
Engine = triion-5 (data + theme; `edit.py` clips take an optional 5th field = picture source, head boxes are per source;
label functions restyled; new music bed + `shine` SFX in `sfx.py`).

## Look
| Item | Value |
|---|---|
| Colours | hot pink `#FF2E8B` / `#D6156E`, rose `#FF6FB1`, blush `#FFD6E8`, glossy black `#121014` / `#2B2530`, silver eyelets `#D9D4DE` |
| Fonts | **Unbounded** 800/900 (tag titles, CTA) + **Red Hat Display** 700/800/900 (captions, kickers); OFL, licences in `fonts/`, `comp/`, `cover/` |
| Tags | hanging air-freshener tags: string from the top safe line, keyhole tab with a silver eyelet, glossy body (black with pink rim or pink with ink rim), dashed stitch, gloss sheen sweeps across; they drop and swing to rest |
| Labels (5 + end card) | hook tag "SATU KERETA / Semerbak!" (mist puffs, sparkles, re-swing on the 2nd spray shot) · pill "SPRAY \| pewangi kereta" (mist puffs on "spray", "saja") · pink car-shaped freshener charm (no text) swings in on "satu kereta", scent waves + sparkles on "semerbak" · bubble pill "Fresh macam car wash!" (bubbles pop on "car wash") · pink tag "SANGAT-SANGAT / Berguna!" over the door-pocket close-up · end: black chip "SPRAY PEWANGI KERETA" + pink glossy `TEKAN BEG KUNING 🛒` (sheen sweeps) |
| Other | glossy black caption tags with a pink rim + eyelet, pink block on the spoken word, keywords rose; sparkle burst on the 9.35s cut; scent-strip progress gauge (pink fill rises) at the lower-left edge; music 118 bpm A major glossy pop (kick, offbeat bass, pumped pad, bell arp); psst / pop / tick / ding / shine / whoosh |

Centre (160–920 × 480–1340) clear; head boxes (white hijab crown to below the face veil, glasses) every 0.5s per source from the
gridded proxy sheets (work140 hg1-3.jpg, hx1/hx2.jpg), 44px margin; tags keep an extra 40px either side for their swing; no
full-screen wipes. Checked with `check.py` + `tools/sheet.sh` (all clear).

## Order
| TL | Source | Line | Graphics |
|---|---|---|---|
| 0.00 | IMG_6983 25.00–26.25 + IMG_6980 4.85–5.95, muted | cold open: she sprays the back seat, then a cushion | ⭐ HOOK tag |
| 2.35 | IMG_6982 5.14–7.32 | "Ini spray saja dalam kereta." | product pill |
| 4.53 | 7.62–12.44 (punch-in 1.08) | "Terus bau satu kereta semerbak, fresh macam baru keluar daripada car wash." | car charm · bubble pill |
| 9.35 | 12.80–13.82 | "Sangat-sangat berguna." | sparkle |
| 10.37 | IMG_6980 19.45–21.85, muted | close-up: the bottle slips into the door pocket | pink tag |
| 12.77 | IMG_6982 0.95–3.75 at 0.85×, muted | she points at the bottle (veil hides the lips) | end card |

## Cut (IMG_6982)
0.0–5.1 "Jangan simpan, jangan terlalu (hijau?). Terus cekap sebelum harganya berubah tahu." (price / urgency; its picture
0.95–3.75 reused muted, no text on screen) · 13.84–14.1 "apa" · 14.1–18.1 "Ada bayi ke apa ke dia selamat sebab dia water-based"
(safety claim) · 18.8–21.1 "Terus cekap, terus cekap. Jangan tunggu lama-lama." (urgency) · pauses 7.32–7.62, 12.44–12.80.
Retx (medium on the preview): "Ini sepray saja dalam reta. Teribau satu reta semerebak fresh macam baru kulak daripada car wash.
Sangat-sangat berguna." – no clipped words, no price / promo / safety words.

## Uncertain
"**semerbak**" (medium "semerbuk/semerebak", large-v3 "semua bau") · "**keluar**" (medium "kulak", large-v3 "pulang"; her
northern "keluaq", cf. IMG_6981) · "**saja**" (medium; large-v3 "je") · "kereta" is her northern "reta".

## Render
```
python3 sfx.py <work>/sfx
python3 edit.py <work140>/proxy.mp4 <work140>/transcript.json <work>/sfx <work>/out            # preview (~1 min)
python3 edit.py <work140>/master1080.mp4 <work140>/transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap  # frame-00 -> ../cover.jpg
```
(b-roll is read from the sibling work141/ and work138/ dirs, same file name as the clip given.)

Final: **16.1s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -12.0 LUFS, sudah render (HyperFrames)
