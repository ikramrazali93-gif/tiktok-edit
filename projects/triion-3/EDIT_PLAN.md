# Triion, video 3 ("Lepas kenduri, anak makan", family kenduri warmth): edit plan, preview v1 (HyperFrames)

Source: IMG_6979 (work137, 26.4s, she sits in the car) → Preview: **18.97s** (> 15s), 720×1280, 30fps, voice −11.5 LUFS (file −12.0 I).
Cover `cover.jpg` (1080×1536, IMG_6979 24.0s) · Caption `CAPTION.md` · Safe zone: right 165, bottom 435, top 165.
Product: car-care odour spray, generic name only ("spray pewangi kereta"); brand never written.
Engine = triion-1 (data + theme; label functions restyled, cards on batik offsets).

## Look
| Item | Value |
|---|---|
| Colours | terracotta `#C4622D` / `#8E3B1B`, cream `#FBF3E4`, sand `#EFD9B4`, kenduri gold `#D9A441`, warm brown ink `#3A2418`, olive leaf `#6F8A3A` |
| Fonts | **Yeseva One** 400 (titles, CTA) + **Plus Jakarta Sans** 700/800 (captions, kickers); OFL, licences in `fonts/`, `comp/`, `cover/` |
| Batik | kawung tile (cream petals on terracotta) as the offset behind every card + caption; soft kawung ribbon progress strip on the left edge (terracotta fill + gold rosette pin); kawung strips on all four cover edges |
| Labels (6 + end card) | mangkuk tingkat card "LEPAS KENDURI / anak makan dalam kereta" (lid + steam on "makan", gold sparkles on "kenduri") · leftovers pill tissue "Tisu tinggal" → bag "Sampah penuh" · family card "BIASALAH / anak ramai", 5 little heads pop in · two-state tag "Kereta pula bau…" → "SPRAY \| pewangi kereta" + mist · jasmine sticker "BAU FRESH / Wangi!" blooms on "wangi" · batik seal "SANGAT BERGUNA" slams on "berguna" · end: "SPRAY PEWANGI KERETA" + terracotta `TEKAN BEG KUNING 🛒` |
| Other | cream captions, terracotta block on the spoken word, keywords rust; kawung rosette on the 10.3s cut; music 96 bpm Bb major with a kompang-like slap (`sfx.py`), tick / pop / pow / boing / ding / whoosh |

Centre (160–920 × 480–1340) clear; head boxes (white hijab crown to below the face veil, glasses) every 0.5s from the gridded
proxy sheets (work137 headgrid.jpg / tailgrid.jpg), 44px margin; top cards sit top-left (she sits right), slim pills fit
between the centre box and the captions; no full-screen wipes. Checked with `check.py` + `tools/sheet.sh`.

## Order
| TL | Source | Line | Graphics |
|---|---|---|---|
| 0.00 | 0.42–3.54 | ⭐ HOOK "Kadang-kadang anak kita makan dalam kereta masa-masa kenduri ni." | tiffin card |
| 3.12 | 3.54–8.20 (punch-ins 1.07 / 1.0 door pocket / 1.05) | "Balik kenduri, tisu pun tinggal dekat tepi ni. Tu dia, sampah pun penuh." | leftovers pill |
| 7.78 | 8.20–10.76 | "Ya Allah, ramai-ramai. Biasalah kan, anak ramai." | family card |
| 10.34 | 11.00–12.04 (1.06) + 12.30–15.04 (pauses trimmed) | "Ha, ni kereta pula bau. Spray ni… Ya Allah, tu dia bau fresh, bau wangi macam ni." | rosette · tag · jasmine sticker |
| 14.12 | 22.98–25.42 | "Ya Allah, memang sangat-sangat berguna." | seal stamp |
| 16.56 | picture 18.00–19.90 at 0.8×, muted, music only | her thumbs-up with the bottle | end card |

## Cut
15.04–22.98: "Ha kalau ada voucher terus laju-laju pun. Ada voucher jangan lepaskan peluang ambil laju-laju. Okey? Ha stok ni
sangat-sangat terhad." (voucher / urgency / scarcity) · pauses 10.76–11.00 and 12.04–12.30. No safety/health claim in the clip.
Labels / cover never promise the smell is gone for good. Retx (medium on the preview): no price/promo words, no clipped words.

## Uncertain
"**dalam** kereta" (medium "makan lah, reto" ×2, large-v3 "Raita": heard as a reduced "(da)lam (ke)reta") · "**masa-masa**" (medium; large-v3
"masing-masing") · "**tu dia** bau fresh" (medium "teri"/"tu ni", large-v3 "terlalu"; her habit, cf. triion-1) · "**fresh**" (all runs "fray"/"frit") ·
the word after "Spray ni" (medium "koang"/"kuang", large-v3 "kuang") is left out of the captions.

## Render
```
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 <work>/transcript.json <work>/sfx <work>/out            # preview (~3 min)
python3 edit.py <work>/master1080.mp4 <work>/transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap  # frame-00 -> ../cover.jpg
```

Final: **19.0s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -12.0 LUFS, sudah render (HyperFrames)
