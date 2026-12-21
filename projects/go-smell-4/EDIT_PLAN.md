# Deodoran spray (siri GoSmell), video 4 ("Diary notes"): edit plan, preview v1 (HyperFrames)

Source: IMG_4845 (19.9s) + IMG_4851 (23.8s), iPhone, 1080×1920 portrait, HEVC HDR (HLG), 29.97fps
Preview v1: **20.6s** (daripada 43.7s footage), 720×1280, 30fps, SDR, −11.5 LUFS
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 4 daripada siri deodoran spray natural based. Dua orang dalam footage: lelaki (selfie dekat kamera, cap
terbalik, cermin mata) dan perempuan (tudung putih, purdah, cermin mata, batik coklat). **Sudut video ni: TESTIMONI**
(bila stok habis terus bau ketiak; sejak pakai bau kurang, jarang dah bau, fresh setiap hari, tahan lama; yang belum
cuba ambil satu dulu, yang nak repeat ambil dua tiga).

**Panjang 20.6s (bawah sasaran 25s):** IMG_4851 hampir semuanya ayat harga / promo / stok sikit, jadi semua tu
dibuang dan tak dipanjangkan dengan ayat promo. Yang tinggal ialah ayat yang bersih sahaja.

Master = IMG_4845 (0–19.86s) disambung IMG_4851 (19.86–43.67s), tone-map HLG → SDR:
`zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30`
(master crf 12, proxy 720×1280).

## Peraturan user yang dipatuhi

- **Tiada harga / promo:** dibuang "sekarang tengah murah ni" (IMG_4845), dan dalam IMG_4851: "harga produk dia
  patut tiba-tiba harga dia naik balik", "boleh tamat bila-bila masa promosi dia", "tak banyak stok, ramai yang grab"
  (dakwaan stok, boleh mengelirukan), "ambil laju-laju", "jangan ambil satu, ambil dua, tiga". Tiada label atau
  hashtag harga.
- **Tiada jenama dalam grafik:** label, cover, caption dan hashtag guna nama umum ("spray deodoran"). Jenama hanya
  nampak pada botol dalam footage.
- **Tiada dakwaan kesihatan:** hanya "bau dah kurang / jarang ada bau / fresh setiap hari / tahan lama" (dia sebut
  sendiri, kosmetik).
- **Tengah bersih:** kotak `KEEP_OUT` (x 160–920, y 480–1340) tiada label/sticker/animasi. Nota di jalur atas, caption
  di jalur bawah, aksen washi tape hanya di jalur kiri (x < 160) dan dilangkau kalau muka sampai ke situ.
- **Muka tak ditutup (dua orang):** kotak kepala ditanda setiap 0.25s untuk lelaki (kepala dia penuh separuh kiri
  dan bergerak ke kanan sampai x 0.74 pada 4.0–4.8s) dan setiap 0.5–1s untuk perempuan; pad 0.3s (lelaki) / 0.6s
  (perempuan); sampel hanya dipakai dalam shot yang sama (`SHOT_CUTS`). Nota hook kecil di kanan atas hilang sebelum
  kepala dia bergerak ke kanan.
- **Tiada wipe skrin penuh:** peralihan = potongan terus + kilat kertas ringan (0.14) + washi tape di tepi kiri.

## Gaya: "Diary notes"

| Warna / font | Nilai | Guna |
|---|---|---|
| Kraft | `#E3C9A0` | nota kraft (hook, tip "Cuba 1 dulu") |
| Kertas buku | `#FBF4E6` + garis biru `#B9CCE0` + margin `#DE9A88` | nota bergaris, checklist, jalur caption, end card |
| Terracotta | `#C0563B` | kicker, kata kunci caption, tanda ✔, washi tape |
| Dakwat navy | `#22304A` | huruf |
| Sage | `#8FA37E` | washi tape |
| Mustard | `#E9B949` | highlighter bawah perkataan yang disebut, pensel progress |
| Kuning beg | `#FFD43B` | butang CTA end card |
| Font | **Caveat** 600/700 + **Patrick Hand** 400 (OFL, `comp/CAVEAT-OFL.txt`, `comp/PATRICKHAND-OFL.txt`) | tajuk tulisan tangan / teks |

- **Nota (4):** kertas kraft atau kertas bergaris, senget sikit, washi tape di atas, jatuh masuk + goyang perlahan.
- **Checklist buku nota (1):** lubang spiral di atas, 2 washi tape di bucu, tajuk "Sejak pakai ✍️" bergaris
  terracotta, 4 kotak kosong 2×2; setiap item ditulis (reveal tulisan) dan ditanda ✔ masa dia sebut.
- **Caption:** jalur kertas bergaris dengan garis margin merah, Patrick Hand navy; highlighter mustard meluncur ke
  perkataan yang disebut; kata kunci terracotta.
- **Progress:** garis pensel nipis di atas dengan pensel kuning kecil bergerak.
- **Aksen tepi (3):** dua washi tape ditampal di jalur kiri + kilat kertas ringan, pada potongan ke shot lain.
- **End card:** nota bergaris "Rutin fresh setiap hari ✍️" + "Spray deodoran · natural based" + butang kuning
  "Tekan beg kuning 🛒", semua di jalur atas (botol di bawah tak ditutup).
- **SFX & muzik:** `thump` (hook), `tape` + `pop` (nota), `page` (checklist / potongan), `scribble` + `tick` (item
  checklist), `chime` (end card). Muzik latar dijana sendiri dalam `sfx.py` (petikan gitar akustik G–Em7–Cmaj7–D,
  90bpm, shaker lembut), bukan lagu berlesen.
- **Cover:** nota bergaris "Diari pemakai ✍️ / Bila stok **habis…**" di langit; nota kraft "Sejak pakai: ✔ Bau kurang
  ✔ Fresh setiap hari" atas lengan batik di kiri bawah. Muka & 2 botol tak ditutup; teks dalam kawasan 3:4.

## Susunan

| TL | Masa master (audio / visual) | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 1.70–6.06 / 1.70–4.87 (punch-in 1.07 dari 3.20) + b-roll dia 7.12–8.31 | ⭐ **HOOK** (lelaki): "Aku bila habis je produk ni, memang bau ketiak tu, ya Allah." | nota kraft `Bila stok habis…` (0.1–1.9) → potong ke dia: washi tape + nota `Stok habis = Terus bau ketiak 😩` |
| 4.4 | 6.06–7.10 | (perempuan) "Betul ya hampa." | (nota sama) |
| 5.4 | 8.76–10.62 (punch-in 1.06) | "Sejak pakai ni, ya Allah, masyaAllah." | checklist `Sejak pakai ✍️` muncul (4 kotak kosong) |
| 7.3 | 10.80–16.72 (punch-in pada 13.80) | "Dah kurang tau, dah jarang dah bau-bau tu, kekal fresh saja setiap hari, insyaAllah." | ✔ Bau dah kurang → ✔ Jarang ada bau → ✔ Fresh setiap hari |
| 13.2 | 34.16–35.12 (IMG_4851) | washi tape + "Lepas tu, tahan lama." | ✔ Tahan lama |
| 14.1 | 38.40–40.22, 40.44–42.42 | washi tape + "Yang mana belum cuba, boleh cuba satu dulu. Yang mana dah nak repeat, ambil dua, tiga." | nota `Belum cuba? Cuba 1 dulu ☝️` + nota `Nak repeat? Ambil 2–3 botol` |
| 17.9 | 30.00–32.60 (senyap) | dia tunjuk 3 botol | end card |

Dibuang: "Pakai satu produk ni hampa" (permulaan take terpotong), swing kamera 4.87–6.06 (dia duduk rendah tepat
atas jalur caption: diganti b-roll dia, purdah jadi tiada mulut tak sepadan), perkataan tak jelas 7.18–8.72
(Whisper dengar lain setiap kali), semua ayat harga / promo / stok / "ambil laju-laju" IMG_4851, ekor tak jelas
selepas "tiga" ("botol / try-try"), dan semua ucapan lelaki dalam IMG_4851 (semuanya pasal harga).

## Perkataan "belum pasti"

- "**Sejak pakai ni**": dalam konteks penuh Whisper dengar "sejak pakai ni" (medium & small), tapi bila dipotong
  sendiri ia dengar lain ("sekejap lagi ni"); audio berangin.
- "**masyaAllah**" lepas "ya Allah": separuh pass dengar "insyaAllah", separuh "ma-sya-Allah"; caption ikut bunyi "ma-".
- "dah jarang **dah** bau-bau tu" (ada pass dengar "jarang **ada**"), "kurang **tau**" (ada pass dengar "tak").
- "**Lepas tu**, tahan lama" (preview: "dah su"; sumber: "lepas itu"), "**repeat**" (Whisper: "repik"), "Betul ya
  **hampa**" (preview: "betul pun").

## Semakan

- Preview ditranscribe semula: hook, "sejak pakai ni", "kekal fresh … insyaAllah", "tahan lama" dan CTA
  "ambil dua tiga" semua lengkap; tiada serpihan perkataan selepas "tiga".
- `check.py` (19 frame): tiada label/caption atas mana-mana muka, tiada grafik dalam kotak tengah, semua dalam safe zone.

## Render

```
cd comp && npm install && cd ..
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
export HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out                  # preview (720x1280)
python3 edit.py <work>/master1080.mp4 transcript.json <work>/sfx <work>/final --final  # final (1080x1920)
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out --graphics-only  # ubah grafik sahaja
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out --no-render --data  # data.js sahaja (semak susunan)
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap      # cover.jpg
```
Work dir: scratchpad `work107/` (master1080.mp4, proxy.mp4, sfx/, out/edl.json). `transcript.json` = IMG_4845 +
IMG_4851 (+19.86s), Whisper medium.

Final: **20.6s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -11.5 LUFS, sudah render (HyperFrames)
