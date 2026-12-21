# Probiotik, video 6 ("Pesanan mesra", postcard / airmail letter): edit plan, preview v1 (HyperFrames)

Sources: IMG_4860 (work129, 23.8s) + IMG_4856 (work125, 22.1s) + IMG_4858 (work127, 41.9s), combined frame-exact into
`<work>/master1080.mp4` (17.03s, `build_comb.py`) → Preview: **16.2s** (> 15s), 720×1280, 30fps,
voice −11.5 LUFS (−12.1 integrated with music). Cover `cover.jpg` (1080×1536, combined 13.75s = IMG_4860 13.12s) ·
Caption `CAPTION.md` · Safe zone: right 165, bottom 435, top 165 (1080×1920).
Angle: **PESANAN MESRA**: he opens on the selfie camera ("pesanan mesra … add to cart"), the camera swings to her: "Jangan
simpan kat troli, terus check out" → jar close-up → "Probiotik ni sangat-sangat bagus" → "Dia ada halal" → end card.
Engine = probiotik-4 (data + theme; label functions restyled). Engine fix: `heads_for` no longer borrows head samples
across a clip's own range (neighbouring clips are other shots in a combined master); `ruler_off()` hides the progress line near faces.

## Look
| Item | Value |
|---|---|
| Colours | navy ink `#1B2A4A`, cream `#FBF4E4` / `#F3E7CC`, airmail blue `#1F5BB5` / `#173F86`, red `#D7263D` |
| Fonts | **Pacifico** (titles, handwritten lines) + **Zilla Slab** 500/700 (captions, kickers); OFL, licences in `fonts/`, `comp/`, `cover/` |
| Labels (5 + end card) | perforated stamp "PESANAN / mesra" + postmark thump (top-right, hook) · postcard note "✗ Simpan kat troli" (struck on "troli") / "✓ Terus check out" · postcard title "POSKAD / Probiotik" + mini stamp (jar beat) · red ribbon "♥ Sangat-sangat bagus" · blue airmail sticker "ADA HALAL" + red check badge (bottom band) · end: envelope "TERUS CHECK OUT \| Pesanan mesra" + red `TEKAN BEG KUNING 🛒` |
| Other | cream postcard captions, navy rule + blue offset, red block on the spoken word, keywords red; numbered mini stamps on cuts (top-left); dashed red/blue airmail-route progress line with an envelope (left strip, hidden near faces); music 104 bpm C major (`sfx.py`), tick / pop / thud / ding / whoosh |

Centre (160–920 × 480–1340) clear; head boxes (his face + cap, her hijab/veil/glasses) + jar boxes from gridded sheets, 44px margin; no full-screen wipes.

## Order
| TL | Source | Line | Graphics |
|---|---|---|---|
| 0.00 | 4860 0.00–4.80 (him) | ⭐ HOOK "Saya ada pesanan mesra sikit untuk siapa-siapa yang rajin add to cart tu kan?" + camera swing | stamp + postmark |
| 4.80 | 4860 4.80–7.50 | "Jangan simpan kat troli, terus check out." (punch-in 1.08 on "terus") | postcard note |
| 7.50 | 4856 19.53–21.73 muted | jar close-up in her hand | POSKAD / Probiotik |
| 9.70 | 4856 8.63–10.57 | "Probiotik ni sangat-sangat bagus." | ribbon |
| 11.63 | 4858 26.80–28.30 | "Dia ada halal." | ADA HALAL sticker |
| 13.13 | 4858 28.30–28.63 + 4860 12.93–14.97 muted, 0.75× | end card | envelope + CTA |

## Cut
4860: 7.50–8.16 "laju-laju" · "sebab apa produk ni dia last batch" · "Nanti kalau masuk stok baru takut harga makin naik" ·
"Sekarang ni tengah ada harga promo, terus claim voucher, grab laju-laju okey" (price / promo / scarcity / urgency; picture of 12.9–15.0 reused muted).
4856: "Aduhai … tak berak ni" · "nak cari produk yang bagus untuk usus" (health claims) · "terus grab sekarang tengah promo" ·
"Last day promo, cepat tekan beg kuning, jangan simpan dalam trolley, check out paling laju-laju" (promo/urgency; duplicate troli line) · "Mana-mana? Ni je, ha, tu. Okay, insyaAllah" (filler; picture reused muted).
4858: only "Dia ada halal" kept ("Dan" and "sangat-sangat berkesan" cut; every other line used by siblings or a claim/price).
Retx (medium on preview): no price/promo words, no clipped words; large-v3 on preview: "Saya ada pesanan mesra … tu kan?", "Jangan simpan kat troli. Terus check out", "Probiotik ni sangat-sangat bagus. Dia ada halal".

## Fix pass
Frame-exact concat (trim by frame/sample: the first build drifted 1–2 frames per segment) · end of her line 7.50 (7.43/7.47 lose "out", 7.62 adds "lah") ·
jar boxes trimmed to the jar body (were pushing captions to the top) · cross-clip head samples dropped · active caption word turns cream only after the red block arrives ·
CTA starts after the last caption (was pushed to the top) · postmark moved below "mesra" · "Probiotik ni | sangat-sangat bagus." caption split.

## Uncertain
"**Saya**" (the take starts inside the word; large-v3 + medium on the preview hear "Saya ada") · "**rajin**" (both models: "reja"/"rejek"/"bekerja"; read as "rajin add to cart") ·
"**add to cart**" (fast: "ad tukat"/"act to cut"). The hook speaker is a man (his own selfie-camera opening of IMG_4860), not her.

## Render
```
python3 build_comb.py <scratchpad> <work>          # combined master1080.mp4 + proxy.mp4 + transcript.json
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out            # preview (~150s per render)
python3 edit.py <work>/master1080.mp4 transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap  # frame-00 -> ../cover.jpg
```

Final: **16.2s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -12.1 LUFS, sudah render (HyperFrames)
