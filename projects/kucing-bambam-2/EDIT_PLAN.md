# Kucing Bambam, video 2/5 (Neon malam Tokyo): edit plan, preview v1 (HyperFrames)

Source: IMG_3072, iPhone, 1080×1920 portrait, HEVC HDR (HLG), 29.97fps, **33.5s**
Preview v1: **30.1s** (dipotong ~3.5s), 720×1280, 30fps, SDR, −11.6 LUFS
Final: **30.1s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), −11.6 LUFS, sudah render (HyperFrames)
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 2 daripada 5 untuk produk yang sama: bantal peluk kucing putih berdiri (tompok oren & coklat), "kucing bambam"
(sama dengan `../kucing-bambam-1` dan `../bantal-kucing-bambam`). Satu shot di jalan tanah: dia pegang kucing dan
bercakap hampir sepanjang masa, 30.7–33.4s close-up muka kucing (senyap). Muka ditutup niqab, jadi J-cut tak nampak
mulut tak sepadan.

Pipeline sama dengan siri HyperFrames (template `../kucing-bambam-1` ← `../kusyen-duduk-2`): potongan, suara v2, SFX
dan muzik latar perlahan guna ffmpeg; lapisan grafik ialah komposisi **HyperFrames** (HTML + CSS + GSAP).

## Peraturan user

- **Muka tak ditutup:** kotak kepala + hijab + niqab ditanda setiap 1s (`HEADS` dalam `edit.py`, `HEAD_PAD` 0.8s);
  semua grafik 44px bebas daripada semua kotak kepala dalam tempohnya.
- **Tengah bersih:** kotak `KEEP_OUT` (x 160–920, y 480–1340 pada 1080×1920): tiada label, ikon atau animasi.
  Papan neon kecil (`sign`) boleh guna 50px paling bawah kotak tu, betul-betul atas caption (sama macam siri
  kusyen), sebab masa kepala dia penuhi jalur atas tiada ruang lain.
- **Label sikit:** 7 label sahaja untuk 30s (3 tag neon + 4 papan neon kecil).
- **Peralihan:** tiada wipe skrin penuh. Dua "kelip neon" di tepi sahaja: garis neon pink di tepi atas + garis cyan
  di tepi kiri, cahaya magenta di bucu skrin 0.4s, dan titisan hujan di jidar kiri.
- **Tiada harga:** klip ni memang tiada sebutan harga.

## Gaya: "Neon malam Tokyo"

| Warna / font | Nilai | Guna |
|---|---|---|
| Kaca gelap | `rgba(14,9,34,0.74)` | badan tag, papan, jalur caption, end card |
| Neon pink | `#FF3EA5` | tiub tag pink, perkataan aktif caption, garis bawah tiub, tajuk end card |
| Neon cyan | `#2EF2FF` | tiub tag cyan, kata kunci caption, pil CTA |
| Ungu | `#8B5CFF` | tengah gradient progress bar |
| Font | **Tilt Neon** (kata kunci neon, tajuk) + **Fredoka** 600/700 (teks, caption), OFL (`comp/*-OFL.txt`) | |

- **Tag neon (3):** kotak kaca gelap dengan bingkai tiub neon (pink/cyan) bercahaya, kata kunci dalam Tilt Neon
  bercahaya, ikon garisan neon di bucu (bintang, telinga kucing, hati) dilukis sendiri. Masuk dengan "kelip" macam
  papan neon dinyalakan, kemudian cahaya bernafas perlahan; keluar dengan kelip pendek.
- **Papan neon kecil (4):** pil kaca nipis, tiub nipis, kata kunci neon.
- **Caption:** jalur kaca gelap, huruf putih Fredoka, kata kunci cyan; perkataan yang disebut menyala pink dengan
  garis tiub neon di bawahnya (berkelip on).
- **Progress:** garis neon pink → ungu → cyan dengan titik putih bercahaya.
- **End card:** papan neon kecil "Kucing Bambam" + pil cyan `Tekan beg kuning 🛒`, di jalur atas atas kepala kucing.
- **SFX:** bunyi baru `neon` (tiub dinyalakan: tik-tik + dengung), `blip` (papan kecil), `zap` (kelip tepi);
  `ding` lembut untuk hook, `sparkle` untuk end card. Muzik latar dijana sendiri (`music.wav`, 100 bpm, bukan lagu
  berlesen), perlahan bawah suara.

## Susunan

| TL | Masa asal | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 0.85–5.68 | ⭐ **HOOK** (ayat pembuka dia sendiri, dia muncul dari belakang kucing): "Tak sangka bantal ni boleh buat anak buah korang tersenyum, happy." (jeda sebelum "happy" dipotong + punch-in) | tag `Tak sangka! 😮` → papan `Anak buah tersenyum 😊` |
| 4.6 | 5.93–11.27 | "Cuba bayangkan korang bagi waktu birthday dia, dah lah dia minat sangat dengan meow-meow kucing-kucing itu." | papan `Hadiah birthday 🎂` → papan `Geng pencinta kucing 🐾` |
| 9.7 | 11.28–16.88 | "Kalau orang bagi ni, tengok kucing yang bam-bam gini, mesti dia lagi happy kan?" | tag `Bam-bam comel! 😻` + ikon telinga kucing |
| 15.3 | 17.27–21.03 | kelip neon + "Gebu macam ni, fluffy. Tebal macam ni, sedap." | papan `Gebu · fluffy · tebal ☁️` |
| 18.4 | 21.33–24.33 | "Boleh buat bantal kepala, bantal peluk, macam-macam kegunaan lah." | tag `Bantal kepala + peluk 😴` + ikon hati |
| 21.4 | 24.73–30.66 | kelip neon + "Korang buatlah anak korang ataupun anak buah korang tersenyum, happy, gembira." | – |
| 27.4 | 30.75–33.45 (senyap) | close-up muka kucing | end card neon |

Dibuang:
- Senyap di awal (0–0.85s) dan jeda kecil (4.48–4.72, 8.24–8.46).
- "Okey," sebelum "gebu" (17.0–17.27).
- Jeda + satu suku kata tersasul ("tu") sebelum "tebal" (19.28–19.93).
- "Nah," sebelum "korang buatlah" (24.33–24.73) dan "Okey." di hujung.
- Dia tak sebut CTA beg kuning dalam klip ni, jadi CTA hanya di end card.

## Belum pasti

- **"gebu":** dia sebut lebih kurang "kebu"; Whisper dengar "Gubu" / "Kebumbu". Caption tulis "Gebu".
- **"Kalau orang bagi ni":** semakan preview dengar "korang bagi ni" (sebutan laju). Caption ikut transkrip penuh.
- **"happy kan?" (16.2s):** satu semakan dengar "gembira, kan?". Caption ikut transkrip penuh ("happy").
- **Saiz:** dia tak sebut saiz dalam klip ni, jadi tiada label saiz.

## Render (HyperFrames)

```
cd comp && npm install && cd ..                      # hyperframes@0.8.181 (dipin dalam comp/package.json)
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
export HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1

python3 sfx.py sfx/                                                  # semua SFX + music.wav (+ neon, blip, zap)
python3 edit.py proxy.mp4 transcript.json sfx/ out/                  # preview: out/preview.mp4 (720x1280)
python3 edit.py master1080.mp4 transcript.json sfx/ final/ --final   # final:   final/final.mp4 (1080x1920)
python3 edit.py proxy.mp4 transcript.json sfx/ out/ --graphics-only  # ubah grafik sahaja, guna semula out/base.mp4
python3 check.py out/ check.jpg                                      # check sheet: zon UI + kotak kepala + kotak tengah

cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap   # cover -> snap/*.png -> ../cover.jpg
```

Master/proxy dibina dengan rantai tone-map HLG → SDR:
`zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30`
(master crf 12, proxy 720×1280).

**Masa render:** di container ni (4 CPU, tiada GPU, render lain berjalan serentak), HyperFrames capture 30.1s
(~900 frame) ambil lebih kurang 1m 25s – 2m 25s; keseluruhan pipeline preview ~2–3 minit.
