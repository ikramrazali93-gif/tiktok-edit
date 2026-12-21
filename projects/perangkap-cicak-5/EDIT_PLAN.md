# Perangkap cicak & lipas, video 5 ("Komik pop-art"): edit plan, preview v1 (HyperFrames)

Source: IMG_4870, iPhone HEVC HLG, **25.9s** → Preview v1: **17.6s** (> 15s), 720×1280, 30fps, suara −11.6 LUFS.
Cover `cover.jpg` (1080×1536, frame 9.9s) · Caption `CAPTION.md` · Safe zone: kanan 165, bawah 435, atas 165 (1080×1920).
Sudut: **SANGAT BERGUNA** untuk rumah yang banyak lipas DAN cicak. Engine = perangkap-cicak-4 (data + tema sahaja ditukar).

## Gaya
| Unsur | Nilai |
|---|---|
| Warna | kuning `#FFE11A`, merah `#E8222E`, cyan `#19B5E8`, hitam `#111` (outline tebal + bayang offset), titik halftone |
| Font | **Bangers** (label) + **Comic Neue** 700 (caption), OFL, lesen dalam `fonts/`, `comp/`, `cover/` |
| Label (6 + end card) | shout bubble hook `SANGAT-SANGAT BERGUNA TAU!` (perkataan muncul ikut sebutan, jalur bawah) · starburst `LIPAS!` · `CICAK!` (jalur atas) · panel `PERANGKAP CICAK & LIPAS` · bubble `ADA GAM KAT TENGAH!` · bubble `UMPAN ADA SEKALI ✓` · end card panel + butang `TEKAN BEG KUNING 🛒` |
| Lain | caption kotak naratif kuning + cip cyan pada perkataan aktif; kilat halftone bucu kiri atas pada potongan; progress bar komik di jalur kiri; muzik kartun 118bpm + pop/boing/pow/whoosh/ding dijana `sfx.py` |

Tengah bersih (KEEP_OUT 160–920 × 480–1340) kosong; kotak kepala dibaca sekali dari grid 1 frame/s (`HEADS`, pad 0.03),
semua grafik 44px jauh; tiada wipe skrin penuh.

## Susunan
| TL | Sumber | Ayat | Grafik |
|---|---|---|---|
| 0.00 | 9.42–11.70 (punch-in 1.07) | ⭐ HOOK "Sangat-sangat berguna tau." | shout bubble |
| 2.28 | 11.96–15.86 (punch-in 1.07 dari 13.84) | "Sebab apa dia, bila rumah kita banyak lipas, banyak cicak kan." | LIPAS! · CICAK! |
| 6.18 | suara 15.92–17.55, gambar 3.40–5.03 | "Kita perangkap kat depan ni lah." | |
| 7.81 | gambar 5.03–6.70, muzik sahaja | (dia tunjuk perangkap + kotak) | panel tajuk |
| 9.48 | 18.52–19.95 | "Ada gam kat tengah dia." | bubble GAM |
| 10.93 | 20.15–22.60 | "Ada sekali dengan umpan dia bagi." (+tunjuk umpan) | bubble UMPAN |
| 13.38 | 22.72–24.15 | "Guna, guna, guna ni." | |
| 14.81 | 24.15–25.85 @0.6x, muzik sahaja | end card | panel + TEKAN BEG KUNING |

## Dibuang
0.0–2.6 "Voucher... siapa ada voucher sebab tekan" · 3.2–7.7 "Murah-murah, harga promo, last day promo" (gambar
dipakai senyap) · 7.9–9.1 "Ambil laju-laju" · 18.2–18.42 "Nah, okey". Retx preview: tiada perkataan harga/promo.

## Belum pasti
"Kita **perangkap** kat depan ni lah" (Whisper: "berangkat/berperangkat"); "(Ha) guna, guna, guna ni" (perkataan pertama).

## Render
```
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out            # preview (1m17s)
python3 edit.py <work>/master1080.mp4 transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap  # -> ../cover.jpg
```

Final: **17.6s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -11.6 LUFS, sudah render (HyperFrames)
