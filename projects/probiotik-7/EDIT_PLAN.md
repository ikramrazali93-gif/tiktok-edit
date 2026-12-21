# Probiotik, video 7 ("Kenali ringkas", minimal clean lab): edit plan, preview v1 (HyperFrames)

Sources: IMG_4854 + IMG_4858 + IMG_4864 + IMG_4859 (work123/127/132/128), combined by `build_comb.py` into one 15.14s
master (hard cuts, same outfit and day) → Preview: **16.17s** (> 15s), 720×1280, 30fps. Her speech is ~5s, so the
jar footage (two 0.7x close-ups), labels and music carry the rest. Voice −11.5 LUFS (her lines −13.0 LUFS window),
music-only stretches −17.7 LUFS (MUSIC_VOL 0.62), integrated −14.8. Cover `cover.jpg` (1080×1536, IMG_4859 24.95s).
Caption `CAPTION.md`. Safe zone: right 165, bottom 435, top 165 (1080×1920). Engine = probiotik-5 (data + theme only;
`spec`/`tray`/`shop`/`recap` label styles, odometer digits, reticle marks, tube progress are new; every spoken line is
captioned, hook included).

## Look
| Item | Value |
|---|---|
| Colours | white `#FFFFFF`, pale aqua `#E4F7F5` / `#C9EEEA`, aqua hairline `#8FDCD5`, teal `#17A398` / `#0D7A72`, ink `#10303A` |
| Fonts | **Sora** 600/700/800 (captions, numbers, CTA) + **IBM Plex Mono** 500/600 (kickers, counters); OFL, licences in `fonts/`, `comp/`, `cover/` |
| Labels (4 + end card) | top-left spec card "KENALI RINGKAS / 30 (odometer rolls on her "30") / kapsul / 1 botol" · bottom capsule tray: 10×3 monoline capsules fill one by one, "1 BOTOL / Probiotik / 00→30 KAPSUL" · top-left "Ada di / farmasi" card (shop icon) on her word "farmasi", "✓ SEMUA ADA" ticks on "semua" · recap row "30 kapsul / 1 botol / Farmasi" chips tick in turn · end: mono kicker "PROBIOTIK · KENALI RINGKAS" + teal `TEKAN BEG KUNING 🛒` button (sheen) |
| Other | white specimen-strip captions (aqua hairline, 4 crop marks, pale-aqua pill on the spoken word, teal reading bar), no tilt; aqua reticle marks on the cuts into close-ups; graduated-tube progress (left margin); music 104 bpm A major vi–IV–I–V, marimba plucks, soft kick, hats (`sfx.py`); blip / count / scan / tick / pop / whoosh / ding |

Centre (160–920 × 480–1340) left clear; head boxes read once from 0.4s gridded combined-proxy sheets (`_RAW`, pad 0.03;
the jar is its own box in the close-ups, her blurred hood another), 44px margin; no full-screen wipes. Check sheet: all clear.

## Order (combined-master times; source in [])
| TL | Comb | Line | Graphics |
|---|---|---|---|
| 0.00 | 0.00–2.64 [4854 15.40–18.04] | ⭐ HOOK "30 kapsul untuk satu botol ni." (punch-in 1.05 on "untuk") | captions + spec card |
| 2.64 | 2.64–4.64 [4854 18.04–20.04] muted | jar held at the lens | capsule tray |
| 4.64 | 4.64–6.04 [4858 31.50–32.90] 0.7x, muted | jar close-up, focus pull | tray, reticle |
| 6.64 | 6.04–8.53 [4864 41.70–44.19] | "Memang ada jual dekat farmasi pun, semua ada." | captions + farmasi card |
| 9.13 | 8.53–10.93 [4864 44.19–46.59] muted | she points at the jar | recap chips |
| 11.53 | 10.94–11.94 [4858 36.55–37.55] 0.7x, muted | jar close-up | recap, reticle |
| 12.96 | 11.94–15.14 [4859 23.00–26.20] muted | finger heart with the jar | end card |

## Cut
4854: "Last day promo… last batch", "harga… makin naik", "harga promo, diskaun… ambil laju-laju", "Ambil laju-laju" (price /
urgency). 4864: "Okey yang ni" (filler), "Jadi yang bestnya… beg kuning ada harga promo… kena beli kat sini sebab promo" (price;
picture kept muted). 4858 close-ups: spoken "yakin…" / "harga lagi murah… diskaun" lines muted (video 3/5 use other parts).
4859 23–26: "sementara masih ada stok…" (urgency) muted. No health / efficacy words anywhere.
Retx (medium, preview): "30 kapsul untuk satu botol ini. / Memang ada jor kat farmasi, apa semua ada.": no price/promo/claim
words, no clipped words.

## Uncertain
"**pun**" (large-v3 ×4 "farmasi pun, semua ada"; medium "farmasi apa semua ada"; one short syllable) · "**dekat**" (large-v3;
medium "kat") · "**30**" spoken as "thirty"/"tiga puluh" (caption shows the number) · "**kapsul**" (medium "capsule").

## Render
```
python3 build_comb.py <scratchpad> <work>                                 # combined master + proxy + transcript
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out            # preview (~80s per render)
python3 edit.py <work>/master1080.mp4 transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap  # frame-00 -> ../cover.jpg
```

Final: **16.2s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -11.9 LUFS, sudah render (HyperFrames)
