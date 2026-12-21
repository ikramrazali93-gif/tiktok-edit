# Probiotik, video 1 ("Persiapan raya", raya festive): edit plan, preview v1 (HyperFrames)

Sources: IMG_4861 (30.6s) + IMG_4864 (55.5s), combined in scratchpad `work130_probiotik-1/` (`build_comb.py`: 4861 0–6.3 +
4864 1.6–11.8 + 4861 20.7–28.5 → `master1080.mp4` / `proxy.mp4` / `transcript.json`, 24.3s) → Preview **20.5s** (> 15s),
720×1280, 30fps, −11.8 LUFS integrated (voice −11.5 target, music bed under it).
Cover `cover.jpg` (1080×1536, combined 15.9s) · Caption `CAPTION.md` · Safe zone: right 165, bottom 435, top 165 (1080×1920).
Engine = perangkap-cicak-9 (data + theme only). Supplement rules: no price/promo/scarcity, no health or efficacy words.

## Look
| Item | Value |
|---|---|
| Colours | emerald `#0E6B4D` / deep `#06402E`, gold `#D9A83C` / light gold `#F6D68C`, cream `#FFF7E4`, maroon `#7C2232` |
| Fonts | **El Messiri** 500/600/700 (display) + **Figtree** 600/800 (captions), OFL, licences in `fonts/`, `comp/`, `cover/` |
| Labels (5 + end card) | hook card "Persiapan raya": her question writes in word by word → "Raya lagi [2–3 bulan]" (gold slot) · hanging ketupat tag "probiotik" · pelita card "Nak raya dah ni" (3 lamps light on her words) · list card "Bersiap raya": "Apa patut kita buat?" → "01 Jaga dalaman" + gold tick · narrow card "Ramai / dah guna" + "Repeat / berkali-kali" (turning repeat arrow) · end: title card "Probiotik" + gold `TEKAN BEG KUNING 🛒` |
| Other | emerald captions with gold frame + songket lattice band, gold pill on the spoken word, keywords gold; ketupat section marks 02/03 on take changes; songket-strip progress bar (left strip) with a ketupat pin; music 100 bpm D major with bonang-like bells + kompang (`sfx.py`), tick / gong chime / whoosh |

Centre (160–920 × 480–1340) left clear; head boxes from a 1 fps grid (`HEADS`, pad 0.03; 5.6 and 17.6–19.6 re-read on a
finer grid), 44px margin; no full-screen wipes. All labels top-left (her head fills the top-centre), hook card + CTA in the bottom band.

## Order (timeline ← original clip times)
| TL | Source | Line | Graphics |
|---|---|---|---|
| 0.00 | 4861 0.00–3.84 | ⭐ HOOK "Nak bersiap pergi beraya ke ni? Raya lagi 2-3 bulan ni." | hook card |
| 3.84 | 4861 3.96–6.10 | "Dan ke kalau kita nak ambil produk ni?" ("dan" = northern "sempat") | ketupat tag |
| 5.98 | 4864 1.76–6.98 | "Sementara ada waktu ni, kita nak raya dah ni. Apa patut kita buat untuk kita ber-" | mark 02, pelita, list card |
| 11.20 | 4864 7.86–9.00 | "-siap untuk raya?" (her 0.9s mid-word pause cut) | list card |
| 12.34 | 4864 10.06–11.76 | "Pertama sekali jaga dalaman." | 01 Jaga dalaman ✓ |
| 14.04 | 4861 20.86–22.42 | "Sangat-sangat ramai yang dah" | mark 03, Ramai row |
| 15.60 | 4861 23.44–25.38 | "guna dah repeat berkali-kali." ("err" cut) | Repeat row |
| 17.54 | 4861 25.42–28.42 muted | end card (jar to the lens) | title card + CTA |

## Cut
4861: "Yow, MashaAllah yang ni" (filler) · "Bagus sangat produk ni untuk usus", "bila usus kita sihat… kulit kita pun sihat",
"nak raya ni nak cantik kan", "insyaAllah memang berkesan" (health/outcome claims) · "err" · "Kira ambil laju-laju" (scarcity; picture kept muted).
4864: "di tangan anda" · everything after "jaga dalaman": usus / membuang / kulit / sihat / berkesan (claims), "ada halal" +
"jual kat farmasi" (left for probiotik-3 / -7), "harga promo… beli kat sini" (price). Retx: clean, no price/promo or claim words.

## Fix pass
"Dan" onset kept (A2 cut 4.06→3.96; retx "10 ke" → "Dan ke") · "Pertama" onset kept (cut 10.20→10.06; retx "Ketama" →
"Pertama") · head boxes 17.6–19.6 re-read (Ramai/Repeat card had dropped into the centre box) · tag starts at "nak ambil" and is larger.

## Uncertain
"**pergi**" in the hook (large-v3 twice: "bersiap pergi beraya"; medium: "bersiap-siap beraya") · "kita **nak** ambil" (medium on
the mixed preview hears "dah"; medium + large-v3 on the clean source say "nak") · "**dah** repeat" (large-v3 "dan").

## Render
```
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out            # preview (~85s per render)
python3 edit.py <work>/master1080.mp4 transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap  # frame-00 -> ../cover.jpg
```
(`<work>` = the combined work dir; rebuild it with `python3 -I build_comb.py <scratchpad> <work>` if the scratchpad was cleared.)

Final: **20.6s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -11.8 LUFS, sudah render (HyperFrames)
