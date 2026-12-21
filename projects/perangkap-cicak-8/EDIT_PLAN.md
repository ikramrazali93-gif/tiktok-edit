# Perangkap cicak & lipas, video 8 ("8-bit arcade"): edit plan, preview v1 (HyperFrames)

Source: IMG_4874, iPhone HEVC HLG, **27.2s** → Preview v1: **23.2s** (> 15s), 720×1280, 30fps, suara −11.1 LUFS.
Cover `cover.jpg` (1080×1536, frame 26.4s) · Caption `CAPTION.md` · Safe zone: kiri 60, kanan 165, bawah 435, atas 165 (1080×1920).
Sudut: **RUNSING?** (cicak + tahi cicak + tahi lipas + bau) → jawapan dalam 1 kotak (perangkap + gam + umpan).
Engine = perangkap-cicak-5 (data + tema ditukar; caption hook pun dipapar; HUD & sprite baru dalam comp).

## Gaya
| Unsur | Nilai |
|---|---|
| Warna | hitam `#07070C`, hijau neon `#39FF14`, magenta `#FF2BD6`, kuning `#FFE600`; garis scanline |
| Font | **Press Start 2P** (tab, tajuk, HUD) + **VT323** (caption, teks dialog), OFL, lesen dalam `fonts/`, `comp/`, `cover/` |
| Label (6 + sprite + end card) | tajuk hook `MISI 1 · RUNSING?` (ditaip, glitch pada "runsing") · `ITEM BARU 🏠 Perangkap cicak & lipas` · `x10 keping / 1 kotak` (kira 1→10) · `BONUS [GAM ✓] [UMPAN ✓]` (slot terisi ikut sebutan) · `LEVEL UP! senang!` · end card: dialog tajuk (jalur atas) + butang kuning `▶ TEKAN BEG KUNING 🛒` |
| Sprite | cicak piksel (pelet tahi pada "tahi"), lipas piksel (garis bau + `BAU!` pada "bau"), hanya jalur atas / tepi kiri |
| HUD | tepi kiri (x 60–158, y 1205–1332): LV 1→4, SKOR naik setiap kali dia sebut benda (0→4400, "+100/+1000"), bar masa; berkelip magenta pada potongan |
| Lain | caption kotak dialog + blok kursor magenta pada perkataan aktif, kata kunci kuning; gerakan berlangkah (steps), tiada wipe; muzik chiptune 124bpm + blip/coin/hit/power/levelup/select dijana `sfx.py` |

Tengah bersih (KEEP_OUT 160–920 × 480–1340) kosong; kotak kepala dibaca sekali dari grid 1 frame/s (`HEADS`, pad 0.03),
semua grafik 44px jauh; caption + label di jalur bawah, sprite di tepi, tiada wipe skrin penuh.

## Susunan
| TL | Sumber | Ayat | Grafik |
|---|---|---|---|
| 0.00 | 1.30–5.66 (punch-in 1.05 dari 3.72) | ⭐ HOOK "Yang mana runsing-runsing tu, cicak banyak, tahi cicak pula banyak, ya Allah," | MISI 1 RUNSING? · sprite cicak |
| 4.36 | 6.91–10.29 (punch-in 1.06 pada "bau") | "tahi lipas banyak, bau pula kan?" | sprite lipas + BAU! |
| 7.74 | 10.29–10.60 + 11.19–15.22 | "Nah ni, beli ni perangkap lipas ni, dapat banyak ni, 10 pieces satu kotak ni." | ITEM BARU · x10 · LV 2 |
| 12.08 | 15.65–16.73 + 17.17–19.79 | "Dapat sekali dengan perangkap gam ni dan juga dapat dia punya umpan." | BONUS GAM / UMPAN · LV 3 |
| 15.78 | 20.81–25.66 | "Senanglah nak hapuskan, banteras keturunan-keturunan cicak dengan lipas." | LEVEL UP! senang! · LV 4 |
| 20.63 | 25.66–27.20 @0.6x, muzik sahaja | end card | dialog tajuk + TEKAN BEG KUNING |

## Dibuang
5.66–6.91 ulangan "tahi cicak banyak" · 10.60–11.19 satu perkataan tak jelas ("ambo/ampun") · 16.73–17.17 jeda + mula
palsu · 19.79–20.81 "Haa" · 25.70–26.10 "okey?". Tiada ayat harga/promo dalam klip ini; retx preview: tiada perkataan harga.

## Belum pasti
"**Yang** mana" (sebutan "hok"), "**runsing**-runsing" (medium: "rusing"), "**tahi** cicak / **tahi** lipas" (Whisper: "tak"),
"Nah ni, **beli** ni" (retx: "pembeli"; perkataan sebelum tu dibuang).

## Render
```
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out            # preview (~1m35s)
python3 edit.py <work>/master1080.mp4 transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap  # -> ../cover.jpg
```

Final: **23.2s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -11.1 LUFS, sudah render (HyperFrames)
