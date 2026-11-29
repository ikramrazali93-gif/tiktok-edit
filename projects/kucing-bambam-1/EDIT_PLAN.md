# Kucing Bambam, video 1/5 (Sketchbook pensel warna): edit plan, preview v1 (HyperFrames)

Source: IMG_3071, iPhone, 1080×1920 portrait, HEVC HDR (HLG), 29.97fps, **44.3s**
Preview v1: **35.3s** (dipotong ~9s), 720×1280, 30fps, SDR, −11.5 LUFS
Final: **35.3s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), −11.5 LUFS, sudah render (HyperFrames)
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 1 daripada 5 untuk produk yang sama: bantal peluk kucing putih berdiri (tompok oren & coklat), "kucing bambam"
(produk sama dengan `../bantal-kucing-bambam`). Satu shot 44.3s di jalan tanah, dia peluk kucing dan bercakap
sepanjang masa. Muka ditutup niqab, jadi J-cut tak nampak mulut tak sepadan.

Pipeline sama dengan siri HyperFrames (template `../kusyen-duduk-2`): potongan, suara v2, SFX dan muzik latar
perlahan guna ffmpeg; lapisan grafik ialah komposisi **HyperFrames** (HTML + CSS + GSAP).

## Peraturan user

- **Muka tak ditutup:** kotak kepala + hijab + niqab ditanda setiap 1s (`HEADS` dalam `edit.py`, `HEAD_PAD` 0.8s);
  semua grafik 44px bebas daripada semua kotak kepala dalam tempohnya.
- **Tengah bersih:** kotak `KEEP_OUT` (x 160–920, y 480–1340 pada 1080×1920): tiada label, doodle atau animasi.
- **Label sikit:** 7 label sahaja untuk 35s (3 kad sketchbook + 4 nota pensel), semuanya di jalur atas, kiri
  kepala dia (kad boleh pecah 2 baris supaya muat sebelah kepala).
- **Peralihan:** tiada wipe skrin penuh. Dua "coretan pensel" di tepi sahaja (garis pensel di tepi atas + garis
  pink menegak di tepi kiri) dengan kilat kertas ringan 0.25s.
- **Tiada harga:** dua ayat harga dibuang.

## Gaya: "Sketchbook pensel warna"

| Warna / font | Nilai | Guna |
|---|---|---|
| Kertas sketchbook | `#FBF6EC` + grain (feTurbulence) | kad, nota, jalur caption, end card |
| Grafit | `#3A3330` | huruf, garis pensel dua lapis |
| Pink pensel warna | `#E27D97` / `#C24F6E` | arcing (hatching) belakang kata kunci, scribble bawah kata aktif |
| Coklat / peach | `#9C5A3C` / `#F2B27F` | kata kunci caption, doodle, pita (tape) |
| Font | **Patrick Hand** (kad, caption) + **Caveat** Bold (nota, tajuk end card), OFL (`comp/*-OFL.txt`) | |

- **Kad sketchbook (3):** kertas bergrain, garis pensel dua lapis yang dilukis sendiri (stroke-dashoffset),
  kata kunci dengan arcing pensel warna pink, perkataan "ditulis" satu-satu, doodle kecil di bucu (bulan, tapak
  kaki kucing, misai) dilukis garis demi garis, kad senget sikit dan bergoyang perlahan.
- **Nota pensel (4):** slip kertas bertepi koyak, pita peach, tulisan Caveat, garis bawah pensel pink.
- **Caption:** jalur kertas bergrain, huruf grafit Patrick Hand 52px, kata kunci coklat, scribble zig-zag pink
  dilukis bawah perkataan yang sedang disebut.
- **Progress:** garis pensel grafit di atas dengan ✏️ bergerak di hujungnya.
- **End card:** halaman sketchbook kecil (cincin spiral) "Kucing **Bambam**" di kiri atas + slip CTA
  `Tekan beg kuning 🛒` di bawah kiri.
- **SFX:** bunyi baru `pencil` (calit pensel) untuk label, `scribble` untuk coretan tepi, `ding` lembut untuk hook
  & CTA, `page` untuk end card. Muzik latar dijana sendiri (`music.wav`, 84 bpm, bukan lagu berlesen), perlahan
  bawah suara.

## Susunan

| TL | Masa asal | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 0.00–1.98 | ⭐ **HOOK** (ayat pembuka dia sendiri): "Anak korang peluk apa malam-malam?" | kad `Anak peluk apa malam-malam? 🌙` + doodle bulan |
| 2.0 | 2.72–8.70 | "Kalau bantal peluk yang dah lama tu dah busuk-busuk tu, korang tukarlah dengan bantal yang comel ni." | nota `Bantal lama dah busuk? 🙅‍♀️` |
| 8.0 | 9.12–12.20 | coretan pensel + "Kalau anak peminat meow-meow, beli yang macam ni." | kad `Peminat meow-meow 🐱` + doodle tapak kaki |
| 11.1 | 12.22–15.34 | "Saiz dia dalam 75cm, 70cm macam tu." | nota `± 70–75 cm 📏` |
| 14.2 | 17.66–22.58 | "Bulu-bulu fluffy, lembut je. Dalam dia pun material yang sangat-sangat lembut, kapas." | kad `Bulu fluffy, isi kapas ☁️` + doodle misai |
| 19.1 | 22.94–27.12 | "Dan dia lebar, elok, besar macam ni kan? Memang selesa sangat." | – |
| 23.3 | 27.22–31.26 | coretan pensel + "Ini kalau kita nak buat bantal kepala pun sangat-sangat selesa." | nota `Bantal kepala pun boleh 😴` |
| 27.3 | 37.12–40.32 | "Saya tak sangka yang besar macam ni dengan comel macam ni." | – |
| 30.5 | 42.06–44.12 | CTA: "Tengok dekat bawah sekarang." | nota `Tengok beg kuning 👇` |
| 32.6 | 32.20–34.90 (senyap) | dia peluk kucing, thumbs up | end card sketchbook |

Dibuang:
- Bunyi pendek antara "malam-malam?" dan "Kalau" (2.0–2.7s).
- "Okey, ini … semua material" (15.8–17.6s), sebab tak jelas. Disimpan "bulu-bulu fluffy, lembut je" sahaja.
- "Ok korang rasa tu, bolehlah anak korang buat bantal tidang" (31.3–34.7s): perkataan terakhir tak jelas
  ("tidang", mungkin "tidur").
- **Ayat harga:** "Harga pun sangat-sangat murah" (35.5–37.0s) dan "Harganya sangat-sangat murah tau" (40.6–42.0s).
- Jeda dan hujung klip.

## Belum pasti

- **"75cm, 70cm macam tu":** dia sebut dua saiz (75 kemudian 70), jadi label tulis `± 70–75 cm`.
- **"lebar, elok, besar":** semakan preview dengar "lebar and look besar"; caption tulis "elok".
- **"Bulu-bulu fluffy":** sebelum ni ada ayat tak jelas ("ini seulah / sulam semua material"), jadi dipotong.

## Render (HyperFrames)

```
cd comp && npm install && cd ..                      # hyperframes@0.8.181 (dipin dalam comp/package.json)
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
export HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1

python3 sfx.py sfx/                                                  # semua SFX + music.wav (+ pencil, scribble)
python3 edit.py proxy.mp4 transcript.json sfx/ out/                  # preview: out/preview.mp4 (720x1280)
python3 edit.py master1080.mp4 transcript.json sfx/ final/ --final   # final:   final/final.mp4 (1080x1920)
python3 edit.py proxy.mp4 transcript.json sfx/ out/ --graphics-only  # ubah grafik sahaja, guna semula out/base.mp4
python3 check.py out/ check.jpg                                      # check sheet: zon UI + kotak kepala + kotak tengah

cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap   # cover -> snap/*.png -> ../cover.jpg
```

Master/proxy dibina dengan rantai tone-map HLG → SDR:
`zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30`
(master crf 12, proxy 720×1280).

**Masa render:** di container ni (4 CPU, tiada GPU, render lain berjalan serentak), HyperFrames capture 35.3s
(1,058 frame) ambil lebih kurang 2m 15s; keseluruhan pipeline preview ~3m 35s.
