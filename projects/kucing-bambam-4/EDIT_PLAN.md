# Kucing Bambam, video 4/5 (Bento kawaii): edit plan, preview v1 (HyperFrames)

Source: IMG_3074, iPhone, 1080×1920 portrait, HEVC HDR (HLG), 29.97fps, **43.4s**
Preview v1: **27.1s** (dipotong ~16.3s), 720×1280, 30fps, SDR, −11.4 LUFS
Final: **27.1s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), −11.4 LUFS, sudah render (HyperFrames)
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 4 daripada 5 untuk produk yang sama: bantal peluk kucing putih berdiri panjang (tompok oren & coklat), "kucing
bambam" (sama dengan `../kucing-bambam-1`, `../kucing-bambam-2`, `../kucing-bambam-3` dan `../bantal-kucing-bambam`).

Video ni satu shot di jalan:
- **0–1s:** dia berjalan ke kamera bawa kucing.
- **1–37s:** dia peluk kucing (pakai hoodie karakter; nama karakter tak disebut di mana-mana).
- **37–43s:** close-up muka kucing.

Muka dia ditutup niqab, jadi J-cut tak nampak mulut tak sepadan.

Pipeline sama dengan siri HyperFrames (template `../kucing-bambam-3`). Potongan, suara v2, SFX dan muzik latar
perlahan dibuat dengan ffmpeg. Lapisan grafik ialah komposisi **HyperFrames** (HTML + CSS + GSAP) dengan rupa baru.

## Peraturan user

- **Muka tak ditutup:**
  - Kotak kepala + hijab + niqab ditanda setiap 1s (`HEADS` dalam `edit.py`, `HEAD_PAD` 0.8s).
  - Semua grafik dijarakkan 44px daripada setiap kotak kepala dalam tempohnya.
  - Muka kucing (`FACES`, termasuk close-up 37–40s) juga dielak.
- **Tengah bersih:**
  - Dalam kotak `KEEP_OUT` (x 160–920, y 480–1340 pada 1080×1920) tiada label, ikon atau animasi.
  - Pengecualian: tag boleh guna 60px dan sign 50px paling bawah kotak tu, betul-betul atas caption, sama macam
    video 3/5.
  - End card (2.4s terakhir) dibenarkan guna 330px paling bawah kotak tu. Ia duduk atas badan kucing di kiri bawah,
    jauh dari muka dia di kanan atas.
- **Label sikit:** 7 label untuk 27s (4 tag bento + 3 sign kecil), semua pendek.
- **Peralihan:** tiada wipe skrin penuh. Dua peralihan di tepi sahaja: kelopak sakura jatuh di jidar kiri (x < 150)
  dan cahaya peach lembut di bucu.
- **Tiada harga:** ayat harga dipotong habis (lihat "Dibuang"). Video senyap dari bahagian tu dipakai di bawah end
  card tanpa suara.

## Gaya: "Bento kawaii"

| Warna / font | Nilai | Guna |
|---|---|---|
| Nasi | `#FFF9EE` | petak teks tag, sign, caption, end card |
| Kicap | `#5A3A2A` | garis bento, teks |
| Peach | `#FFC2A8` / `#F2805F` | petak emoji, kata kunci |
| Mint | `#B4E8D2` / `#4FB48E` | petak emoji, progress |
| Sakura | `#FFCFDE` / `#EE7FA6` | petak emoji, kelopak peralihan |
| Tamago | `#FFD86B` / `#F5A623` | highlight perkataan aktif, butang CTA |
| Nori | `#2F3D34` | jalur nori pada sign, onigiri |

Font: **Mochiy Pop One** (tajuk/label) + **Fredoka** 600/700 (caption), semua OFL (`comp/*-OFL.txt`).

- **Tag bento (4):**
  - Kotak bento bergaris kicap: petak emoji berwarna (peach/mint/sakura) + petak nasi dengan teks Mochiy Pop One.
  - Satu doodle kecil (onigiri / sakura / bintang) di bucu.
  - Masuk "mochi": jatuh dalam keadaan penyek (squash), melantun sikit, kemudian duduk. Emoji berpusing pop masuk,
    perkataan muncul satu-satu, dan tag "bernafas" perlahan selagi ia di skrin.
- **Sign kecil (3):** pil nasi dengan jalur nori di kiri (emoji atas nori).
- **Caption:** pil nasi. Perkataan yang disebut dapat blok tamagoyaki "squish" di belakangnya, dan kata kunci
  berwarna peach.
- **Progress:** trek mint dengan onigiri kecil menunggang di hujungnya.
- **End card:**
  - Bento dua tingkat: "Kucing Bambam" + "ceriakan bilik tidur si kecil 🌸" di atas.
  - Tiga chip di bawah: tidur / peluk / alas belakang.
  - Pil tamago `Tekan beg kuning 🛒`.
- **SFX:**
  - Bunyi baru `mochi` (boing lembut, pitch bengkok) untuk tag, dan `sakura` (tiga loceng tinggi + whoosh) untuk
    peralihan.
  - `pop` untuk sign.
  - Muzik latar dijana sendiri (`music.wav`, 118 bpm, 32s, bukan lagu berlesen), perlahan bawah suara (0.32,
    duck 0.05).

## Susunan

| TL | Masa asal | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 0.88–3.18 | ⭐ **HOOK** (ayat pembuka dia sendiri): "Bilik tidur anak korang kosong sangat." | tag `🛏️ Bilik anak kosong?` |
| 2.3 | 3.54–6.78 | "Lepas tu anak pula minat meow-meow kucing macam ni." | sign `🐱 Minat kucing` |
| 5.5 | 11.66–13.74, 14.76–15.48, 16.32–17.42, 17.52–19.05 | kelopak sakura + "Gebu macam ni, mami-mami mesti buat surprise lah. Dekat birthday anak ke kan." (punch-in 1.06 pada potongan ke-2 dan ke-4) | tag `🎂 Surprise birthday` |
| 11.0 | 19.32–24.28 | kelopak sakura + "Comel lembut macam ni, buat bantal tidur, bantal peluk, alas belakang." (punch-in 1.05 dari 22.04) | tag `😴 Bantal tidur + peluk` |
| 15.9 | 25.68–29.38, 29.68–32.00 | "Macam-macam kegunaan, anak korang nak minum susu, nak baring atas ni pun boleh. Tak kira umur apa-apa pun boleh." (punch-in 1.06 bahagian kedua) | tag `🍼 Minum susu • baring` → sign `👶 Tak kira umur` |
| 22.0 | 33.62–35.08 | "Comel, lembut, fluffy." | (tiada label) |
| 23.4 | 39.55–40.82 | CTA: "Hampa tengok dekat beg kuning ni." (close-up muka kucing) | sign `👇 Tengok beg kuning` |
| 24.7 | 35.10–37.50 (senyap) | dia peluk kucing, melambai | end card bento |

Dibuang:

| Masa asal | Apa | Sebab |
|---|---|---|
| 0.00–0.88 | Jalan masuk sebelum dia bercakap | — |
| 3.18–3.54 | "Ah," | — |
| 6.78–11.66 | "Korang belilah buat hadiah untuk anak korang, comel macam ni. Kan?" | Ayat hadiah. Sudut take ni ialah bilik tidur & banyak guna; sudut hadiah dah dipakai oleh video 2/5. |
| 13.74–14.76 | Jeda / teragak-agak | — |
| 15.48–16.32 | "apa tu" | — |
| 24.28–25.68 | "sandar-sandar" | Tak jelas |
| 32.00–33.62 | Jeda | — |
| 35.10–39.48 | **Ayat harga:** "Harga tengok promo. Saya tak sangka harga dia … murah macam ni." | Video senyapnya dipakai di bawah end card. |
| 40.82–43.43 | Ekor "okey?" dan close-up senyap | — |
| 19.05–19.32, 29.38–29.68 | Jeda kecil | — |

## Belum pasti

- **"Gebu" (11.7s):** Whisper dengar "Kebun" / "Gubur" / "Mereka", dan semakan preview dengar "Kalau". Bunyi awal
  K/G + b paling kerap. Caption tulis "Gebu macam ni" (gebu = tembam lembut). Kalau salah, kemungkinan lain ialah
  "Kalau macam ni".
- **"Dekat birthday anak ke kan" (17.6s):** satu semakan dengar "Mereka berdia anak ke kainan". Transkrip penuh dan
  semakan preview dengar "Dekat/Dekah birthday anak ke kan".
- **"mesti" (14.8s):** transkrip penuh dengar "mesti" (0.93). Bila potongan disambung, Whisper dengar "ni" atau
  "masih", sebab sebutannya laju. Envelope tunjuk perkataan bermula 14.78, jadi tiada yang terpotong.
- **"baring atas ni" (28.2s):** transkrip penuh dengar "bareng yang tahan"; semakan potongan dengar "baring atas".
  Caption tulis "baring atas ni".
- **"umur":** Whisper dengar "umut" / "umat". Caption tulis "umur".
- **"Hampa … beg kuning" (39.6s):** "hampa" ialah loghat utara (= korang); Whisper dengar "Hampat". Dia sebut "beg
  ku… ni" laju; caption tulis "beg kuning".
- **"surprise":** potongan asal bermula 16.46 dan Whisper cuma dengar "priz". Ia dianjak ke 16.32, dan semakan
  semula dengar "surprise".

## Render (HyperFrames)

```
cd comp && npm install && cd ..                      # hyperframes@0.8.181 (dipin dalam comp/package.json)
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
export HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1

python3 sfx.py sfx/                                                  # semua SFX + music.wav (+ mochi, sakura)
python3 edit.py proxy.mp4 transcript.json sfx/ out/                  # preview: out/preview.mp4 (720x1280)
python3 edit.py master1080.mp4 transcript.json sfx/ final/ --final   # final:   final/final.mp4 (1080x1920)
python3 edit.py proxy.mp4 transcript.json sfx/ out/ --graphics-only  # ubah grafik sahaja, guna semula out/base.mp4
python3 check.py out/ check.jpg                                      # check sheet: zon UI + kotak kepala + kotak tengah

cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap   # cover -> snap/*.png -> ../cover.jpg
```

Master/proxy dibina dengan rantai tone-map HLG → SDR:
`zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30`
(master crf 12, proxy 720×1280). Cover guna frame master pada 30.5s (`cover/frame.jpg`).

**Suara:** sumber −23.9 LUFS, dinaikkan +12.4 dB ke sasaran −11.5 LUFS; preview diukur −11.4 LUFS.

**Masa render:** di container ni (4 CPU, tiada GPU, render lain berjalan serentak), HyperFrames capture 27.1s
(~813 frame) ambil lebih kurang 2m 0s – 2m 20s; keseluruhan pipeline preview ~3m 20s (198s).

**Nota teknikal:**
- Semua tween GSAP `y` pada elemen yang diletak dengan `style.top` mesti guna offset relatif (contoh `y: -26 → 0`).
- Tag diletak dengan `place()`, yang mengimbas safe zone untuk tempat paling dekat dengan kedudukan pilihan. Penalti
  yang dikenakan:
  - Kotak kepala dan `KEEP_OUT`: 1e7.
  - Muka kucing: 2e5.
  - Bertindih dengan label lain: 1e6.

  Tag cuba saiz font 50px dulu (turun sampai 32px, atau balut 2 baris, hanya kalau tiada tempat bersih); sign 38 → 28px.
  Tajuk end card dikecilkan sampai minimum 62px. Dalam preview ni tag keluar sekitar 40–50px.
