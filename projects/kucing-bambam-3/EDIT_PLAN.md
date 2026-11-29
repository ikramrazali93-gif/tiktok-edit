# Kucing Bambam, video 3/5 (Scrapbook kertas & selotip): edit plan, preview v1 (HyperFrames)

Source: IMG_3073, iPhone, 1080×1920 portrait, HEVC HDR (HLG), 29.97fps, **42.5s**
Preview v1: **30.2s** (dipotong ~12.3s), 720×1280, 30fps, SDR, −11.4 LUFS
Final: **30.2s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), −11.4 LUFS, sudah render (HyperFrames)
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 3 daripada 5 untuk produk yang sama: bantal peluk kucing putih berdiri panjang (tompok oren & coklat), "kucing
bambam" (sama dengan `../kucing-bambam-1`, `../kucing-bambam-2` dan `../bantal-kucing-bambam`). Satu shot di jalan:
0–1.2s dia melambai dengan kucing, 1.5–6.5s kamera tolak masuk ke close-up muka kucing, 7–42s dia peluk kucing (pakai
hoodie karakter, nama karakter tak disebut di mana-mana). Muka ditutup niqab, jadi J-cut tak nampak mulut tak sepadan.

Pipeline sama dengan siri HyperFrames (template `../kucing-bambam-2` ← `../kucing-bambam-1`): potongan, suara v2, SFX
dan muzik latar perlahan guna ffmpeg; lapisan grafik ialah komposisi **HyperFrames** (HTML + CSS + GSAP).

## Peraturan user

- **Muka tak ditutup:** kotak kepala + hijab + niqab ditanda setiap 1s (`HEADS` dalam `edit.py`, `HEAD_PAD` 0.8s);
  semua grafik 44px bebas daripada semua kotak kepala dalam tempohnya. Masa close-up muka kucing (2–6s) titik muka
  kucing (`FACES`) juga dielak.
- **Tengah bersih:** kotak `KEEP_OUT` (x 160–920, y 480–1340 pada 1080×1920): tiada label, ikon atau animasi.
  Tag boleh guna 60px dan cop kecil 50px paling bawah kotak tu, betul-betul atas caption (sama macam siri kusyen),
  sebab masa kepala dia penuhi jalur atas tiada ruang lain.
- **Label sikit:** 8 label untuk 30s (5 tag kertas koyak + 3 cop dakwat kecil), semua pendek.
- **Peralihan:** tiada wipe skrin penuh. Dua "selotip" di tepi sahaja: jalur washi meluncur di tepi atas + cebisan
  kertas jatuh di jidar kiri.
- **Tiada harga:** dua ayat harga dipotong habis (lihat "Dibuang").

## Gaya: "Scrapbook kertas & selotip"

| Warna / font | Nilai | Guna |
|---|---|---|
| Krim | `#FFF8EC` | kertas tag, cop, end card |
| Kraft | `#D9B48A` | kertas tag kraft, jalur caption, tiket CTA |
| Dakwat | `#3B2A20` | teks mesin taip |
| Merah cop | `#D2485A` | kata kunci tulisan tangan, bingkai cop, "No. 03" |
| Washi pink / mint | `#F6A9C0` / `#A6DEC8` | selotip, highlight perkataan aktif, progress |
| Font | **Courier Prime** (mesin taip) + **Caveat** (tulisan tangan) + **Fredoka** 600 (caption), semua OFL (`comp/*-OFL.txt`) | |

- **Tag kertas koyak (5):** kertas krim/kraft dengan tepi koyak (clip-path rawak tetap), selotip washi di bucu kiri
  atas, teks mesin taip + kata kunci tulisan tangan merah. Masuk "berkibar" (putar + jatuh sikit), selotip ditampal
  (scaleX), perkataan ditaip; kemudian bergoyang perlahan.
- **Cop dakwat kecil (3):** bingkai merah garis berganda atas cebisan kertas krim, masuk dengan "dup" (1.45 → 1).
- **Caption:** jalur kertas kraft koyak; perkataan yang disebut dapat jalur washi pink di belakangnya.
- **Progress:** jalur washi mint dengan klip kertas.
- **End card:** kad krim ditampal selotip, "Kucing Bambam", "khas untuk geng pencinta kucing 🐾", cop "No. 03", tiket
  kraft `Tekan beg kuning 🛒`.
- **SFX:** bunyi baru `tape` (selotip dikoyak + ditekan) dan `flutter` (kertas berkibar); `stamp` untuk cop. Muzik
  latar dijana sendiri (`music.wav`, 108 bpm, bukan lagu berlesen), perlahan bawah suara.

## Susunan

| TL | Masa asal | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 0.02–4.32 | ⭐ **HOOK** (ayat pembuka dia sendiri, kamera tolak ke muka kucing): "Stop scroll, cuba korang tengok muka ni, kiut-miut kan?" | tag `Stop scroll! ✋` → tag `Tengok muka ni 🥹` |
| 4.3 | 4.55–8.30 | "Comel macam ni, takkan tak minat dengan meow yang comel-comel ni." | cop `Meow comel-comel 🐾` |
| 8.1 | 8.62–11.80 | "Peminat-peminat kucing semua, korang tengoklah ni." | tag `Peminat kucing 😻` |
| 11.2 | 16.47–19.52 | selotip tepi + "Gebu-gebas macam ni, sukanya-sukanya." | cop `Gebu-gebas ☁️` |
| 14.3 | 20.72–26.34 | "Saiz dia lebih kurang 70cm ataupun 75cm. Gebu macam ni, lembut, fluffy." (punch-in 1.06 bahagian kedua) | tag `± 70–75 cm 📏` |
| 19.9 | 27.84–34.43 | selotip tepi + "Tebal tau, ni sangat-sangat selesa buat bantal peluk boleh. Nak buat bantal tidur, alas kepala pun sangatlah sesuai." (punch-in 1.05 bahagian kedua) | tag `Bantal peluk + tidur 😴` |
| 26.5 | 41.37–42.26 | CTA: "Tengok dekat bawah sekarang." | cop `Tengok beg kuning 👇` |
| 27.4 | 38.50–41.30 (senyap) | dia peluk kucing | end card scrapbook |

Dibuang:
- Ayat harga 1 (12.14–16.10): "Harga dia tengok promo … harga sekarang dekat bawah".
- "Ya Allah," (16.10–16.47), bersambung terus dengan ayat harga.
- "Ha tu," (19.90–20.44 dan 26.40–27.82).
- Ayat harga 2 (34.44–38.80): "Harga tengok promo, jangan tak grab, rugi tau sayang".
- "Tengok-tengok-tengok" berulang (38.80–41.37); video senyap 38.50–41.30 dipakai semula di bawah end card.
- Jeda kecil (4.32–4.55, 8.30–8.62, 19.52–20.72).

## Belum pasti

- **"Stop scroll":** Whisper dengar "Top Scrooge" / "SUBSCRIBE"; envelope tunjuk suara memang ada. Caption tulis
  "Stop scroll".
- **"kiut-miut":** Whisper dengar "cute-miut". Caption tulis "kiut-miut".
- **"Comel" (4.6s):** satu semakan dengar "Komen" / "Macam". Caption tulis "Comel".
- **"Tebal tau" (27.9s):** transkrip penuh dengar "Terbaik tau", semakan preview dengar "tebal tau". Caption tulis
  "Tebal" (ikut bunyi yang lebih jelas).
- **Saiz "70cm ataupun 75cm":** ikut sebutan dia, label tulis `± 70–75 cm`. Tiada spesifikasi lain ditambah.
- "Terima kasih kerana menonton" dalam semakan preview di end card ialah halusinasi Whisper atas bahagian senyap.

## Render (HyperFrames)

```
cd comp && npm install && cd ..                      # hyperframes@0.8.181 (dipin dalam comp/package.json)
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
export HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1

python3 sfx.py sfx/                                                  # semua SFX + music.wav (+ tape, flutter)
python3 edit.py proxy.mp4 transcript.json sfx/ out/                  # preview: out/preview.mp4 (720x1280)
python3 edit.py master1080.mp4 transcript.json sfx/ final/ --final   # final:   final/final.mp4 (1080x1920)
python3 edit.py proxy.mp4 transcript.json sfx/ out/ --graphics-only  # ubah grafik sahaja, guna semula out/base.mp4
python3 check.py out/ check.jpg                                      # check sheet: zon UI + kotak kepala + kotak tengah

cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap   # cover -> snap/*.png -> ../cover.jpg
```

Master/proxy dibina dengan rantai tone-map HLG → SDR:
`zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30`
(master crf 12, proxy 720×1280). Cover guna frame master pada 36.4s (`cover/frame.jpg`).

**Masa render:** di container ni (4 CPU, tiada GPU, render lain berjalan serentak), HyperFrames capture 30.2s
(~905 frame) ambil lebih kurang 1m 25s – 2m 10s; keseluruhan pipeline preview ~3 minit.

**Nota teknikal:** dalam komposisi, semua tween GSAP `y` pada elemen yang diletak dengan `style.top` mesti guna
offset relatif (contoh `y: -26 → 0`), bukan kedudukan mutlak, kalau tak elemen terlukis di 2× y (luar skrin).
