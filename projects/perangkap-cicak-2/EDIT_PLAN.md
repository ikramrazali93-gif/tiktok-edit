# Perangkap cicak & lipas, video 2 ("Blueprint"): edit plan, preview v1 (HyperFrames)

Source: IMG_4867, iPhone, 1080×1920 portrait, HEVC HDR (HLG), 30fps, **25.6s**
Preview v1: **17.4s** (lebih 15s, ikut arahan user), 720×1280, 30fps, SDR, suara −11.5 LUFS (keseluruhan −12.2)
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 2 daripada siri perangkap cicak & lipas (satu klip = satu video). Dia duduk atas kerusi di padang, pegang
perangkap "rumah kertas" merah, kemudian jalur sachet umpan. **Sudut video ni: CARA KERJA** (gam dalam rumah kertas →
umpan atas gam → cicak/lipas datang makan → lekat).

Master: tone-map HLG → SDR
`zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30`
(master crf 14, proxy 720×1280).

## Peraturan user yang dipatuhi

- **Lebih 15 saat:** ucapan bersih cuma ~12.3s, jadi ditambah recap muzik sahaja 2.2s (dia angkat jalur umpan +
  perangkap ke kamera) dan end card 2.9s → 17.4s. Tiada ayat promo dipakai untuk panjangkan.
- **Tiada harga / promo:** dibuang "Grab sekarang" (4.8–6.2) dan seluruh ekor 17.7–24.7: "cepat-cepat-cepat, harga,
  harga ya Allah, tak masuk akal lah harga dia, discount kau-kau, ambil cepat". Gambar ekor tu dipakai tanpa suara.
- **Tiada jenama / dakwaan:** label, cover, caption dan hashtag guna nama umum "perangkap cicak & lipas". Tiada
  "hapus terus" atau dakwaan kesihatan; "lekat" ialah cara perangkap gam berfungsi (dia tunjuk gam + umpan).
- **Tengah bersih:** kotak `KEEP_OUT` (x 160–920, y 480–1340) tiada label/animasi. Tag hook + recap + end card di
  jalur bawah (atas caption), blok tajuk di jalur atas, panel langkah di bucu kiri atas sebelah kepala dia,
  pembaris progress menegak di jalur kiri (x < 160), crosshair di bucu atas sahaja.
- **Muka tak ditutup:** kotak kepala + hud + purdah + cermin mata ditanda setiap 1s (`HEADS`, pad 0.8s, semak
  `headcheck.jpg`); semua grafik 44px jauh. Masa hook hud dia tinggi (y ≈ 0.09) jadi jalur atas tak muat: tag hook
  diletak atas caption.
- **Tiada wipe skrin penuh:** potongan terus + punch-in kecil + crosshair registrasi di dua bucu atas.

## Gaya: "Blueprint"

| Warna / font | Nilai | Guna |
|---|---|---|
| Navy blueprint | `#0C2552` + grid putih 48px / 12px | semua kad, jalur caption |
| Garisan | `#EAF4FF` | bingkai dua garisan, garisan dimensi, nombor langkah |
| Cyan | `#9FE3FF` | kata kunci caption, sub-teks, operator + = |
| Merah perangkap | `#E5323B` | kotak bawah perkataan yang disebut, chip FIG, bulatan langkah yang menyala, `LEKAT ✓` |
| Kuning beg | `#FFD23F` | butang CTA |
| Font | **JetBrains Mono** 500/700/800 (OFL, `comp/JETBRAINSMONO-OFL.txt`) | semua teks |

- **Tag hook (1):** chip merah `FIG. 01` + `RUMAH BANYAK CICAK?` (cicak jadi cyan), dilukis masuk dari kiri.
- **Blok tajuk (1):** `FIG. 02 | PERANGKAP GAM / CICAK + LIPAS`, bingkai dua garisan, jalur atas.
- **Panel "Cara kerja" (1):** 3 baris malap → menyala bila dia sebut: `01 GAM · di dalam` ("gam"),
  `02 UMPAN · atas gam` ("umpan", denyut lagi pada "atas gam"), `03 LEKAT! · dia datang` ("main kat situ").
- **Recap (1):** `GAM + UMPAN = LEKAT ✓` muncul satu-satu, bunyi ding.
- **End card:** blok tajuk `DWG. 02 | PERANGKAP CICAK & LIPAS` + butang kuning `Tekan beg kuning 🛒`, jalur bawah.
- **Caption:** jalur blueprint, JetBrains Mono 700 putih, kotak merah meluncur ke perkataan yang disebut.
- **Progress:** pembaris dimensi menegak (10 tanda) di jalur kiri, garis merah turun ikut masa.
- **SFX & muzik:** `draw` (kad dilukis), `tick` + `pop` (langkah menyala), `click` (crosshair), `ding` (recap /
  end card). Muzik latar dijana sendiri dalam `sfx.py` (marimba lembut Am–F–C–G, 100bpm, pad + shaker), bukan
  lagu berlesen.
- **Cover:** blok tajuk `FIG. 02 | PERANGKAP CICAK & LIPAS` di atas hud, 2 callout bergaris penunjuk (`02 UMPAN`
  ke jalur umpan, `01 GAM` ke perangkap), kad besar bawah `FIG. 01 CARA KERJA / RUMAH BANYAK CICAK? / GAM + UMPAN =
  LEKAT ✓`. Muka dan kedua-dua produk tak ditutup; teks dalam kawasan 3:4.

## Susunan

| TL | Masa sumber | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 0.12–3.62 (punch-in 1.07 dari 1.88) | ⭐ **HOOK**: "Terkena FOMO, memandangkan kita, cicak kat rumah memang banyak." | tag `FIG. 01 RUMAH BANYAK CICAK?` |
| 3.5 | 6.46–11.74 (punch-in 1.05 dari 8.74) | "Perangkap lipas dan cicak. Dalam ni ada gam dan dia bagi sekali umpan dia." | blok tajuk `PERANGKAP GAM`; panel: 01 GAM, 02 UMPAN menyala |
| 8.8 | 12.22–14.44 (punch-in 1.08) | "Makanan dia untuk umpan, kita tabur atas gam tu." | 02 berdenyut |
| 11.0 | 14.94–16.28 | "Nanti dia main lah kat situ." | 03 LEKAT! menyala |
| 12.3 | 18.62–20.82 (tanpa suara) | (recap, muzik) | `GAM + UMPAN = LEKAT ✓` |
| 14.5 | 22.30–25.20 (tanpa suara) | (end card) | `PERANGKAP CICAK & LIPAS` + `Tekan beg kuning 🛒` |

Dibuang: "Dah" (terpotong di awal rakaman), "Grab sekarang", "Haa" (11.88–12.21), "Okey, ada gam kat situ"
(16.1–17.4: filler + ulang "ada gam"; "-key" bersambung terus dengan "ada" jadi tak boleh dipotong bersih), semua
ayat harga/promo 17.7–24.7.

## Perkataan "belum pasti"

- "**tabur** atas gam": Whisper (medium & large-v3) dengar "tabung"; boleh jadi "tabur" atau "taruh" (dialek).
- "nanti dia **main** lah": bunyinya "p'main"/"permain" (mungkin "pi main"); caption tulis "main".
- "**FOMO**": large-v3 dengar "FOMO" tanpa prompt, kadang "formal/homo".
- "memandangkan **kita**": "kita" pendek dan separuh hilang.
- Caption guna ejaan standard "cicak" / "lipas" (dia sebut "cicok" / "lipah").

## Semakan

- Preview ditranscribe semula (large-v3): "Terkena FOMO … banyak", "Dalam ni ada gam … umpan dia", "Makanan dia untuk
  umpan … gam tu", "Nanti dia … kat situ" semua lengkap. "Perangkap" didengar "Terangkap" dalam preview (bunyi P
  lembut selepas proses suara), tapi potongan bermula 0.11s sebelum letupan "P" dan sumber pada titik potong yang
  sama didengar "Perangkap", jadi tiada yang terpotong.
- `check.py` (16 frame): tiada label/caption atas muka, tiada grafik dalam kotak tengah, semua dalam safe zone.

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
Work dir: scratchpad `work115/` (master1080.mp4, proxy.mp4, sfx/, out/edl.json). `transcript.json` = IMG_4867,
Whisper medium (perkataan dalam `OVERRIDE` disemak dengan large-v3 per potongan + envelope kekuatan bunyi).

Final: **17.5s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -12.2 LUFS, sudah render (HyperFrames)
