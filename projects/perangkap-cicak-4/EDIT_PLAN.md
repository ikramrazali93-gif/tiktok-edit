# Perangkap cicak & lipas, video 4 ("Fail kes detektif"): edit plan, preview v1 (HyperFrames)

Source: IMG_4869, iPhone, HEVC HDR (HLG), 30fps, **34.3s**
Preview v1: **23.6s** (lebih 15s, ikut arahan user), 720×1280, 30fps, SDR, suara −11.5 LUFS (keseluruhan −11.7)
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 4 daripada siri perangkap cicak & lipas (satu klip = satu video). Klip buka dengan tahi cicak atas birai
dinding, lepas tu dia duduk di padang tunjuk perangkap, umpan dan kotak hijau. **Sudut video ni: KENAL TANDA**
("nampak tahi cicak? maksudnya dia selalu lalu situ" → letak perangkap kat situ).

Master: tone-map HLG → SDR
`zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30`

## Peraturan user yang dipatuhi

- **Lebih 15 saat:** 23.6s, semua daripada ucapan dia + end card 1.4s (tiada ayat promo untuk panjangkan).
- **Tiada harga / promo:** dibuang "Ambil laju-laju" (33.55–34.11, gambarnya dipakai tanpa suara bawah end card)
  dan CTA pertama yang berserabut ("Okey. Oh. Jadi tekan dekat beg kuning"). CTA yang tinggal cuma "Tekan tu dekat
  beg kuning".
- **Tiada jenama / dakwaan:** nama umum "perangkap cicak & lipas" sahaja; tiada "hapus terus" / kesihatan.
- **Tengah bersih:** `KEEP_OUT` (x 160–920, y 480–1340) tiada label/animasi; label di jalur atas/bawah, garis masa
  pen merah di jalur kiri, bracket foto di bucu atas sahaja.
- **Muka tak ditutup:** kotak kepala (hud + purdah + cermin mata) ditanda setiap 0.5–1s (`HEADS`, pad 0.75s), semua
  grafik 44px jauh; shot dinding (0–3.4) tiada muka.
- **Tiada wipe skrin penuh:** potongan terus + punch-in kecil + bunyi shutter + bracket foto.

## Gaya: "Fail kes detektif"

| Warna / font | Nilai | Guna |
|---|---|---|
| Manila | `#F5E8C6` / tab `#D9BE80` | tab folder, tag bukti, nota, jalur caption |
| Hitam dakwat | `#17130F` | teks |
| Pen merah | `#C8202A` | garis bawah perkataan yang disebut, kata kunci, cop, kaunter bukti |
| Pita amaran | kuning `#F5C400` / hitam | jalur nipis di tepi caption, tag hook, CTA, tepi atas/bawah cover sahaja |
| Font | **Oswald** 500/700 + **Archivo Narrow** 500/600/700 (OFL, lesen dalam `fonts/`, `comp/`, `cover/`) | semua teks |

Label (6 + end card): tag `BUKTI #1→#2→#3 | TAHI CICAK` (kaunter naik setiap "ni/tu", bunyi pen) · tab
`TINDAKAN | PERANGKAP CICAK & LIPAS` · cop `UMPAN ✓ ada sekali` · cop `LEKAT!` · tag `1 KOTAK | BANYAK KEPING` · nota
`TIP SIASATAN / NAMPAK TAHI? / Letak perangkap situ 📍` · end card `FAIL KES | PERANGKAP CICAK & LIPAS` + butang
`Tekan beg kuning 🛒`. Ikon kanta pembesar kecil pada tag/nota. SFX & muzik dijana dalam `sfx.py` (shutter, kertas,
pen, cop, ding; muzik walking bass + vibes 92bpm), bukan lagu berlesen.

Cover: foto bukti (tahi cicak, 2.2s) dipin kiri atas dengan bulatan pen merah + cop `BUKTI`, tab `FAIL KES 04 |
PERANGKAP CICAK & LIPAS` kanan atas (atas hud), kad manila bawah `TIP SIASATAN / NAMPAK TAHI CICAK? / → Letak
perangkap kat situ 📍`. Muka dan kedua-dua produk tak ditutup; teks dalam kawasan 3:4.

## Susunan

| TL | Masa sumber | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 0.00–3.40 (punch-in 1.07, 1.14) | ⭐ **HOOK**: "Tahi cicak. Ni tahi cicak. Tu tahi cicak." | tag BUKTI #1→#3 |
| 3.4 | suara 3.43–4.72 + 5.58–6.88, gambar 4.29–6.88 | "Lepas tu kita nak buat apa sekarang ni? Apa kita boleh buat?" | shutter |
| 6.0 | 8.41–10.34 (zoom 1.12) | "Perangkap cicak dengan perangkap lipas ni." | tab TINDAKAN |
| 7.9 | 12.13–18.20 (punch-in 1.06 dari 15.10) | "Yang ni dah dapat sekali dengan umpan dia. Letak ni, buka gam, dia akan masuk dekat dalam sini." | cop UMPAN ✓ |
| 14.0 | 19.08–21.30 | "Dia nak makan. Lepas tu tiba-tiba dia lekat." | cop LEKAT! |
| 16.2 | 25.41–26.84 | "Satu kotak ni ada banyak tau." | tag 1 KOTAK |
| 17.6 | 28.21–29.03 | "Boleh guna kat rumah." | |
| 18.5 | 29.69–32.30 | "Rumah kita memang tak lari daripada cicak dengan lipas ni." | nota TIP SIASATAN |
| 21.1 | suara 24.17–25.30, gambar 32.30–33.43 | "Tekan tu dekat beg kuning." | end card bermula |
| 22.2 | 33.43–34.30 (0.62×, tanpa suara) | (end card) | FAIL KES + Tekan beg kuning 🛒 |

Dibuang: "Ha?" (4.90–5.02), kamera lalu sebelah kereta (3.4–4.29), "Ada ni…" + bunyi panjang (7.00–8.36),
"Ya Allah" (10.36–11.30), "Okey. Oh. Jadi tekan dekat beg kuning" (21.70–24.15), "Ha" (27.94–28.20), partikel "apa"
(29.12–29.40), "kita kan" (32.41–32.62), "Ambil laju-laju" (33.55–34.11).

## Perkataan "belum pasti"

- "kita **nak** buat apa": Whisper dengar "dah buat pok / dah buat apa" (mungkin dialek "nok buat gapo").
- "Ni" pertama sebelum "tahi cicak" terpotong oleh mula rakaman, jadi hook bermula "Tahi cicak."
- Caption guna ejaan standard "tahi cicak" / "lipas" (dia sebut "tai cicok" / "lipah").

## Semakan

- Preview ditranscribe semula (large-v3): semua ayat lengkap. "Tekan" asalnya terpotong (Whisper dengar "kantor"),
  jadi CTA dimulakan pada 24.17 (letupan "T" 24.20); lepas render semula didengar "Tekan tu dekat beg kuning".
  "rumah. Rumah kita" didengar "Pembangunan tu" (dua "rumah" bersambung), tapi envelope menunjukkan potongan
  29.03 / 29.69 dalam senyap, jadi tiada yang terpotong.
- `check.py` (26 frame): tiada label/caption atas muka, tiada grafik dalam kotak tengah, semua dalam safe zone.

## Render

```
cd comp && npm install && cd ..
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
export HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out                  # preview (720x1280)
python3 edit.py <work>/master1080.mp4 transcript.json <work>/sfx <work>/final --final  # final (1080x1920)
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out --graphics-only  # ubah grafik sahaja
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap      # snap/*.png -> ../cover.jpg
```
Work dir: scratchpad `work117/` (master1080.mp4, proxy.mp4, sfx/, out/edl.json). `transcript.json` = IMG_4869,
Whisper medium; perkataan dalam `WORDS` disemak dengan large-v3 per potongan + envelope kekuatan bunyi.
Render penuh ~3 min 13s (capture HyperFrames 1m51s); graphics-only ~1.5 min.

Final: **23.6s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -11.7 LUFS, sudah render (HyperFrames)
