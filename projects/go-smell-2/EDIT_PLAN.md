# Deodoran spray (siri GoSmell), video 2 ("Scent palette"): edit plan, preview v1 (HyperFrames)

Source: IMG_4852 (31.4s) + satu ayat IMG_4849 (18.9s), iPhone, 1080×1920 portrait, HEVC HDR (HLG), 29.97fps
Preview v1: **30.2s** (daripada 50.3s footage), 720×1280, 30fps, SDR, −11.6 LUFS
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 2 daripada siri deodoran spray natural based (botol amber, label krim, jalur warna ikut bau). Dua orang
dalam footage: lelaki (selfie dekat kamera) buka setiap take dengan soalan, kemudian perempuan (tudung putih,
purdah, cermin mata) jawab sambil pegang botol. **Sudut video ni: PANDUAN PILIH BAU** (first time? mula dengan
vanilla, bau lain, kurang bau badan bila berpeluh, sebulan tak habis, hadiah untuk suami).

Master = IMG_4852 (0–31.43s) disambung IMG_4849 (31.43–50.31s), tone-map HLG → SDR:
`zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30`
(master crf 12, proxy 720×1280).

## Peraturan user yang dipatuhi

- **Tiada harga / promo:** semua ayat IMG_4849 tentang "harga pula mampu milik", "harga promo, last day promo",
  "jangan simpan kat troli… check out sekarang", "ambil laju-laju", "memang sangat-sangatlah" dibuang. Tiada label
  atau hashtag harga.
- **Tiada jenama dalam grafik:** label, cover, caption dan hashtag guna nama umum ("spray deodoran"). Ayat intro
  lelaki yang sebut nama jenama juga dibuang (hook lain lebih kuat). Nama bau dari label botol: **Vanilla** (jalur
  coklat), **Berry** (jalur pink), **Moon Melon** (jalur teal).
- **Tiada dakwaan kesihatan:** hanya "kurangkan bau badan bila berpeluh" (kosmetik, dia sebut sendiri).
- **Tengah bersih:** kotak `KEEP_OUT` (x 160–920, y 480–1340) tiada label/sticker/animasi. Label di jalur atas
  atau jalur bawah atas caption; titik "mist" hanya di jalur kiri (x < 160) dan dilangkau bila muka sampai ke situ.
- **Muka tak ditutup (dua orang):** kotak kepala ditanda setiap 1s (0.3–0.5s bila kamera bergerak), `HEAD_PAD`
  0.6s, dan sampel kepala hanya dipakai untuk shot yang sama (`SHOT_CUTS`), jadi caption tak lari ke atas bila shot
  seterusnya lain. Close-up muka lelaki IMG_4849 yang penuh skrin (35.5s+) tak dipakai: ayat terakhir dia main atas
  b-roll perempuan (L-cut, purdah jadi tiada mulut tak sepadan).
- **Tiada wipe skrin penuh:** peralihan = potongan terus + kilat krim ringan + glow di tepi atas.

## Gaya: "Scent palette"

| Warna / font | Nilai | Guna |
|---|---|---|
| Krim | `#FFF8EC` | kad, pill caption, chip bau |
| Koko | `#4A2E24` | huruf |
| Vanilla (jalur botol) | `#8A5534` | chip Vanilla, kata "vanilla/vogue", aksen kad hook & "sebulan" |
| Berry (jalur botol) | `#E0307F` | chip Berry, aksen "wangi-wangi", "hadiah suami", CTA |
| Moon Melon (jalur botol) | `#1FB8C9` | chip Moon Melon, aksen "bila berpeluh" |
| Kuning beg | `#FFD43B` | butang CTA end card |
| Font | **Quicksand** 500/600/700 (OFL, `comp/QUICKSAND-OFL.txt`) | semua teks |

- **Kad (4):** krim bucu bulat, 3 titik palet di kiri (warna aksen dulu), kicker berwarna, tajuk bulat, jalur warna
  macam jalur label botol di bawah. Pop-in lembut (back.out), titik pop satu-satu.
- **Chip bau (1 baris):** `PILIH BAU` + chip Vanilla → Berry → Moon Melon pop masa dia sebut, dengan kepulan mist kecil.
- **Pill nipis (2):** "Sebulan pakai, tak habis lagi ⏳" dan CTA "Tekan beg kuning 👇".
- **Caption:** pill krim, perkataan koko; gelembung berwarna (ikut bau / giliran warna) meluncur ke perkataan yang
  disebut; kata kunci berwarna.
- **Progress:** "scent bar" nipis kecerunan coklat → pink → teal di atas.
- **Mist accent (3):** pada pertukaran orang: kilat krim 0.2, glow warna di tepi atas, titik naik di jalur kiri.
- **End card:** pill `● ● ● Pilih bau kegemaran` di atas; `Spray deodoran · natural based` + butang kuning
  `Tekan beg kuning 🛒` di bawah.
- **SFX & muzik:** `sparkle` (hook), `bubble` + `mist` (chip), `twinkle`, `pop`, `ding`, `shimmer` (end card).
  Muzik latar dijana sendiri dalam `sfx.py` (Fmaj7-Em7-Dm7-Cmaj7, 84bpm, kotak muzik lembut), bukan lagu berlesen.
- **Cover:** kicker `● ● ● PANDUAN PILIH BAU` + tajuk "Bau mana **nak cuba?**" di langit; chip 3 bau +
  "First time? Mula dengan **Vanilla**" di bawah botol. Muka & 3 botol tak ditutup; teks dalam kawasan 3:4.

## Susunan

| TL | Masa master (audio / visual) | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 2.60–8.00 (2 jeda kecil dibuang, punch-in) | ⭐ **HOOK** (lelaki): "Aku cuba yang vanilla vogue. Untuk pertama kali, siapa yang nak beli, aku sarankan yang tu." | kad `FIRST TIME? Cuba yang Vanilla dulu` |
| 4.9 | 8.00–10.62 | "Tapi kita ada bauan apa lagi ya?" | – |
| 7.5 | 10.96–16.96 | mist + (perempuan) "Wuih, macam-macam ada: honeydew, ada berry, ada moon melon. Semua wangi-wangi tau." | chip `PILIH BAU` Vanilla/Berry/Moon Melon → kad `Semua wangi-wangi ✨` |
| 13.5 | 17.02–20.80 | "Yang best dia dapat kurangkan bau badan hampa bila hampa berpeluh." | kad `BILA BERPELUH 💦 Kurang bau badan` |
| 17.3 | 34.44–36.24 / 34.44–35.30 + 47.12–48.06 | mist + (lelaki IMG_4849) "Pakai sebulan pun tak habis lagi." (L-cut ke perempuan) | pill `Sebulan pakai, tak habis lagi ⏳` |
| 19.1 | 48.06–49.46 | "Tahan lama tau, banyak ni." | (pill sama) |
| 20.5 | 20.88–23.30 | mist + "Belikan untuk suami, itu yang paling penting sekali." | kad `IDEA HADIAH 💝 Hadiah untuk suami` |
| 22.9 | 25.10–26.00, 26.80–28.86 | "Barulah hampa makin love-love dengan suami hampa." (jeda 0.8s dibuang) | – |
| 25.8 | 28.98–31.14 | CTA: "Wangi tau. Ni, hampa gerak laju-laju." | pill `Tekan beg kuning 👇` |
| 28.0 | 39.62–41.82 (senyap) | dia tunjuk 2 botol | end card |

Dibuang: intro "Aku ada beli produk ni nama dia …" (sebut jenama, hook lemah), "Kan?", jeda, dan semua ayat harga /
promo / troli / "ambil laju-laju" dalam IMG_4849.

## Perkataan "belum pasti"

- "vanilla **vogue**" (label botol nampak macam "VOGUE VANILLA"; dia sebut terbalik), caption ikut sebutan.
- "**berry**": dia sebut macam "bas-berry"/"busy berry"; label pink tak cukup jelas, jadi caption & chip tulis "Berry".
- "**honeydew**": dia sebut, tapi tiada botol honeydew dalam frame; tiada chip untuk honeydew (caption ikut sebutan).
- "bauan" (Whisper: "bawaan"), "Barulah" (Whisper: "Baguslah"/"Haulah"), "love-love" (Whisper: "left love").
- Bunyi "Hei" sebelum "Wangi tau" tak dicaption (tak pasti perkataan).

## Semakan

- Preview ditranscribe semula: tiada perkataan terpotong di hook, "sebulan", "tahan lama" dan CTA.
- `check.py` (27 frame): tiada label/caption atas mana-mana muka, tiada grafik dalam kotak tengah, semua dalam safe zone.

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
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap      # cover.jpg
```
Work dir: scratchpad `work112/` (master1080.mp4, proxy.mp4, sfx/, out/edl.json). `transcript.json` = IMG_4852 +
IMG_4849 (+31.433s), Whisper medium.

Final: **30.2s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -11.6 LUFS, sudah render (HyperFrames)
