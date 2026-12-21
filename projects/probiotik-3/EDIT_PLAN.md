# Probiotik, video 3 ("Halal, yakin", calm trust seal): edit plan, preview v1 (HyperFrames)

Sources: IMG_4864 + IMG_4858 + IMG_4862 + IMG_4855 (work123/124/127/131/132), combined by `build_comb.py` into one
21.45s master (hard cuts, same outfit and day) → Preview: **16.26s** (> 15s), 720×1280, 30fps, voice −11.5 LUFS target
(−12.5 integrated with music). Cover `cover.jpg` (1080×1536, IMG_4855 0.10s) · Caption `CAPTION.md` · Safe zone: right 165,
bottom 435, top 165 (1080×1920). Engine = probiotik-2 (data + theme only; product card + seal badge are new label styles).

## Look
| Item | Value |
|---|---|
| Colours | white `#FFFFFF`, sage `#A9C6A1`, pale sage `#E6F0E1` / `#D3E5CB`, deep sage `#4B7A55`, ink `#22352A` |
| Fonts | **Lexend** 500/600/700 (captions, headers, checklist, CTA) + **Young Serif** (hook line, "Probiotik"); OFL, licences in `fonts/`, `comp/`, `cover/` |
| Labels (2 + end card) | hook seal badge "Yang bestnya…" → "yang kita yakin…" → "dia ada halal" (rosette seal stamps its check on "halal"; bottom band, no captions then) · product card "Inilah dia / Probiotik" with thin-line capsule icon on the jar shot, flips to checklist "◯ Ada halal ◯ Yakin" that ticks on her words (bottom band; it is the caption for those two words) · end: title card "Ada halal · yakin / Probiotik" (top band) + deep-sage pill `TEKAN BEG KUNING 🛒` |
| Other | white pill captions with deep-sage hairline + inner sage ring, pale-sage pill on the spoken word, keywords deep sage; rosette seal marks on cuts (placed off her head); thin sage progress line (left strip); calm music 84 bpm in D, I–vi–IV–V pad (`sfx.py`), soft stamp / tick / pop / ding / whoosh |

Centre (160–920 × 480–1340) left clear; head boxes read once from a 0.4–0.8s gridded combined-proxy sheet (`_RAW`, pad 0.03,
separate boxes for her blurred head and the jar in the crew-hand shot), 44px margin; no full-screen wipes.

## Order (combined-master times; source in [])
| TL | Comb | Line | Graphics |
|---|---|---|---|
| 0.00 | 0.32–3.44 [4864 37.32–40.44] | ⭐ HOOK "Yang bestnya, yang kita yakin ni, dia ada halal." ("Dan" cut) | seal badge, punch-in 1.06 |
| 3.12 | 4.18–6.48 [4858 28.98–31.28] | "Inilah, yakin lah, kita yakin kan." (jar pushed to the lens) | captions, seal mark |
| 5.42 | 7.26–9.66 [4862 21.56–23.96] muted | crew hand holds the jar to the lens | product card "Inilah dia / Probiotik" |
| 7.82 | 9.66–11.84 [4862 23.96–26.14] | "Ada halal, yakin, insyaAllah." | checklist ticks, then caption "insyaAllah." |
| 10.00 | 12.64–15.90 [4855 12.94–16.20] | "Ada halal pula. Memang bagus sangat produk ni." | captions, seal mark |
| 13.26 | 18.35–21.35 [4855 0.10–3.10] muted | end card (last caption holds 0.55s, then CTA) | title card + CTA |

## Cut
4864: "berkesan." (claim) · "Dan" · "Okey yang ni" · everything after (farmasi line = video 7; price/promo). 4858: "…sangat-sangat
berkesan dan dia ada halal" (claim; "dia ada halal" = video 6) · "Dan yang bestnya dekat sini harga lagi murah tau" (price).
4862: "InsyaAllah memang berkesan," (claim; its picture kept muted) · stok/promo/harga lines. 4855: "Tiba-tiba harga… promo…
laju-laju… last batch… naik harga… tau" (price/urgency; picture of 0.10–3.10 reused muted for the end card).
Retx (medium, preview): "Yang best ni yang kita yakin ni dia ada halal, ni lah yakin lah kita yakin kan / Ada halal, yakin
insyaAllah, ada halal pula memang bagus sangat produk ni": no price/promo words, no clipped words.

## Uncertain
"**Inilah**" (soft first vowel; medium "ni lah", large-v3 cut test "Inilah") · "**bestnya**" (medium "best ni") · "**pula**" (large-v3 "pulak").

## Render
```
python3 build_comb.py <scratchpad> <work>                                 # combined master + proxy + transcript
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out            # preview (~60s per render)
python3 edit.py <work>/master1080.mp4 transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap  # frame-00 -> ../cover.jpg
```

Final: **16.3s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -12.5 LUFS, sudah render (HyperFrames)
