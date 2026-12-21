# Probiotik, video 5 ("Ramai dah repeat", polaroid scrapbook): edit plan, preview v1 (HyperFrames)

Sources: IMG_4857 + IMG_4858 + IMG_4862 (work126/127/131), combined by `build_comb.py` into one 18.74s master (hard cuts,
same outfit and day) → Preview: **16.30s** (> 15s), 720×1280, 30fps, −11.9 LUFS integrated (voice −11.5 target + music).
Cover `cover.jpg` (1080×1536, IMG_4857 14.35s) · Caption `CAPTION.md` · Safe zone: right 165, bottom 435, top 165 (1080×1920).
Engine = probiotik-3 (data + theme only; `note`/`polaroid` label styles, compact one-row end title, shutter SFX are new).

## Look
| Item | Value |
|---|---|
| Colours | cream paper `#FFF8EF`, peach `#F8BC9C` / pale `#FCE4D3`, marker peach `#E8845A`, brown `#6B4226`, ink `#3B2416`, kraft tape |
| Fonts | **Kalam** 400/700 (marker: labels, end title) + **Nunito** 800/900 (captions, CTA); OFL, licences in `fonts/`, `comp/`, `cover/` |
| Labels (2 + end card) | hook polaroid note "Ramai dah…" → "repeat order!" (marker circle on "repeat", repeat arrows draw round a doodled jar) → "tak pernah try lagi?" (peach underline on "try") · product polaroid "Ini dia / Probiotik" (doodled capsule) on the jar close-up, flips to tick boxes "Banyak kali" / "Check out" ticking on her words (it is the caption for that line) · end: one-row title polaroid "↻ Ramai dah repeat · Probiotik" (top band) + brown stitched pill `TEKAN BEG KUNING 🛒` |
| Other | cream paper-strip captions with two kraft-tape corners, alternating ±1.1° tilt, peach marker swipe on the spoken word, keywords brown; mini polaroid stickers (heart, star) with a shutter flash on cuts; kraft-tape progress strip + heart pin (left margin); warm music 96 bpm in E♭, I–V–vi–IV (`sfx.py`); shutter / tick / pop / stamp / ding / whoosh |

Centre (160–920 × 480–1340) left clear; head boxes read once from a 0.4s gridded combined-proxy sheet (`_RAW`, pad 0.03; the
jar is its own box in the close-up and crew-hand shots), 44px margin; no full-screen wipes. Check sheet: all graphics clear.

## Order (combined-master times; source in [])
| TL | Comb | Line | Graphics |
|---|---|---|---|
| 0.00 | 0.06–2.77 [4857 4.50–7.21] | ⭐ HOOK "Ramai dah repeat order, hampa takkan, hampa tak pernah try lagi?" ("Ya" cut) | polaroid note, punch-in 1.06 |
| 2.71 | 2.79–5.21 [4858 12.60–15.02] | "Ini dia probiotik, ni dia." | captions, heart sticker |
| 5.13 | 5.25–6.65 [4858 33.04–34.44] muted | jar close-up | product polaroid "Ini dia / Probiotik" |
| 6.53 | video 6.65–8.91 [4858 34.44–36.70] + audio 8.91–11.17 [4857 0.00–2.26] | "Banyak kali dah, kan, tekan check out kan." (laid over the close-up; its own picture is shaky) | tick boxes tick on "kali", "out" |
| 8.79 | 11.21–14.30 [4862 2.24–5.33] | "Korang yang memang dah pernah guna," | captions, star sticker |
| 11.88 | 14.30–16.14 [4862 19.82–21.66] | "Buat stok, boleh makan." | captions |
| 13.72 | 16.16–18.72 [4857 13.47–16.03] muted | end card (last caption holds 0.55s, then CTA) | title polaroid + CTA |

## Cut
4857: "Ya" · "Ambil lagi laju-laju yang ni insyaAllah memang berkesan" (urgency + claim) · "Sangat-sangat berbaloi. Grab sekarang…
harga diskaun" (price; picture reused muted for the end card) · "Nampak voucher tu buat apa?" (promo). 4858: "…terbukti, keberkesanan,
apa kesan dia…", "membantu usus…", "usus… kulit… elok" (claims) · "haa" tail · "Jadi ni ramai dah repeat order" (repeats the hook
word for word) · "insyaAllah sangat-sangat berkesan" (claim) · "Inilah, yakin…" (video 3) · "harga lagi murah", "harga diskaun"
(price; close-up picture kept muted). 4862: "Promo ni tamat…" · "yang memang guna berkesan, korang memang kena buat stok laju-laju"
(claim + urgency) · "harga promo habis, harga… naik", "grab laju-laju" · "InsyaAllah memang berkesan, ada halal, yakin" (claim; rest = video 3).
Retx (medium, preview): "Ramai daripada pesan, hampat takkan, hampat tak pernah cuba lagi. Ini dia pro biotik. Ini dia. Banyak kali
dah kan tekan checkout kan? Orang yang memang dah pernah guna buat stock boleh makan.": no price/promo/claim words, no clipped words.

## Uncertain
"**repeat**" (medium "dari pi / daripada pesan", large-v3 "repeat" ×2) · "**try**" (medium "cuba", large-v3 "try" 0.99) ·
"**hampa**" (medium "hampat") · "**Korang**" (large-v3 in context "Korang", cut alone "Orang") · "**kan,**" after "dah" (large-v3 only).

## Render
```
python3 build_comb.py <scratchpad> <work>                                 # combined master + proxy + transcript
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out            # preview (~65s per render)
python3 edit.py <work>/master1080.mp4 transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap  # frame-00 -> ../cover.jpg
```

Final: **16.3s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -11.9 LUFS, sudah render (HyperFrames)
