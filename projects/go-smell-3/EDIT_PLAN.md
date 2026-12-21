# Deodoran spray (GoSmell), video 3 ("Cool mist", cara guna): edit plan, preview v1 (HyperFrames)

Sumber: **IMG_4843** (28.4s) + **IMG_4849** (18.9s), iPhone, 1080×1920 portrait, HEVC HDR (HLG), 29.97fps
Preview v1: **25.5s** (daripada 47.3s gabungan), 720×1280, 30fps, SDR, suara −11.5 LUFS
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 3 daripada siri deodoran spray (folder GoSmell). Format klip: seorang lelaki (selfie dekat, topi + cermin
mata) mula dengan soalan / komplen, kemudian dia (tudung putih + purdah) jawab sambil pegang botol. **Dua muka**,
kedua-duanya dijaga. Video 2 (`../go-smell-2`) ialah panduan pilih bau; video ni sudut **cara guna / rutin**:
berpeluh? spray je, mudah; sebotol lama habis. Video lama `../go-smell` (jogging, ketiak bau masam, oren/teal/ungu)
tak diulang.

## Sumber master (dua klip jadi satu garis masa)

```
ffmpeg -i dl105/input.bin -i dl109/input.bin -filter_complex "
  [0:v]<tonemap>,trim=end_frame=852,setpts=PTS-STARTPTS[v0]; [0:a]atrim=0:28.4[a0];
  [1:v]<tonemap>,trim=end_frame=566,setpts=PTS-STARTPTS[v1]; [1:a]atrim=0:18.8667[a1];
  [v0][a0][v1][a1]concat=n=2:v=1:a=1" master1080.mp4        # + proxy.mp4 720x1280
tonemap = zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,
          zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30
```

Master 0.00–28.40 = IMG_4843, 28.40–47.27 = IMG_4849. Semua masa dalam `edit.py` ialah masa master ini.

## Peraturan yang dipatuhi

- **Tiada harga / promo:** dibuang "Yang penting harga tengah murah sekarang. Promo. Stok tak banyak dah, laju-laju"
  (IMG_4843 23.3–28.0), "harga pula mampu milik", "Tengah harga promo. Last day promo. Ambil laju-laju" (IMG_4849).
  "Stok tak banyak" (dakwaan stok terhad) pun dibuang.
- **Tiada dakwaan kesihatan:** cuma "kurangkan bau badan bila berpeluh" dan "tahan lama" seperti disebut.
- **Tiada jenama dalam grafik:** label, cover, caption & hashtag guna "deodoran spray". Nama "GoSmell" cuma muncul
  dalam caption perkataan sebab dia sebut ("Kita punya GoSmell ni"). Kalau nak tambah jenama dalam label: tukar
  teks `lab(...)` dalam `graphics()` dan render `--graphics-only`.
- **Tengah bersih:** kotak `KEEP_OUT` (x 160–920, y 480–1340) tiada label, sticker atau partikel. Kepulan kabus
  hanya di jalur kiri (x < 160) dan dilangkau kalau tak ada ruang bersih.
- **Muka tak ditutup:** kotak kepala setiap ~0.5s untuk kedua-dua orang (`HEADS`, `HEAD_PAD` 0.55s), 44px bebas.
  Lelaki: dari topi sampai hujung janggut (shot selfie IMG_4849 janggut sampai y≈0.70, jadi caption duduk rendah
  y≈1410–1480 dan tiada label dalam shot dia). Dia: dari atas tudung sampai dagu bawah purdah.
- **Tiada wipe skrin penuh:** peralihan = garis kabus di tepi atas + tepi kiri dan kelipan putih ringan.

## Gaya: "Cool mist"

| Warna / font | Nilai | Guna |
|---|---|---|
| Ais | `#DDF4FF` / `#A9E4FF` | kad frosted, bingkai chip, kata kunci caption |
| Mint | `#3EE0A8` | titisan pada chip, highlighter caption, progress, CTA |
| Langit | `#4CC3F5` | gradien progress |
| Navy | `#0B2C44` | huruf label, jalur caption (lut 80%) |
| Font | **Barlow Condensed** 600–900 (OFL, `comp/BARLOW-CONDENSED-OFL.txt`) | semua teks |

- **Kad "stack"** (2): kad ais frosted, kicker mint dengan titisan, huruf condensed tebal. Hook `CARA GUNA ·
  SPRAY JE! ✨` di jalur atas (atas kepala dia), `NI DIA · DEODORAN SPRAY 🧴` di jalur atas kiri.
- **Chip** (4): pil putih frosted, titisan mint jatuh (bounce), huruf besar condensed, di jalur bawah atas caption.
- **Caption:** jalur navy frosted, perkataan putih, kata kunci biru ais, highlighter mint meluncur ke perkataan
  yang sedang disebut (perkataan melonjak sedikit).
- **Kabus:** kepulan partikel putih/ais di tepi kiri bila dia spray (bunyi spray sebenar dikekalkan + lapisan
  `mist`), masa botol diangkat, dan masa end card.
- **Progress:** garis ais nipis dengan isi gradien langit→mint dan kepala titisan mint.
- **End card:** chip `DEODORAN SPRAY NATURAL` + pil mint `TEKAN BEG KUNING 🛒` di jalur bawah (kiri).
- **Bunyi:** `drop` (titisan air) untuk kad, `pop`/`swish` untuk chip, `whoosh` antara babak, `mist` pada spray,
  `chime` kaca untuk end card. Muzik latar dijana (`music.wav`: pad maj7 + pluck lembut + titisan air, bukan lagu
  berlesen), perlahan bawah suara.

## Susunan

| TL | Masa master | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 16.86–18.26, 19.04–20.80 | ⭐ **HOOK** (dia): "Spray je dekat sini tau. Spray je, mudah." + bunyi spray sebenar | kad `CARA GUNA · SPRAY JE! ✨`, kabus tepi kiri |
| 3.2 | 2.66–5.86 | (lelaki) "Nak cari stok, tak ada. Mari kita tanya tuan yang jual ni." (kamera berpusing ke arah dia) | chip `CARI STOK, TAK ADA? 😩` |
| 6.4 | 6.88–7.94, 8.20–11.28 | "Ya Allah, ya Rabbi. Ni hampa, tu dia. Dah ada ke belum?" (dia angkat dua botol) | kad `NI DIA · DEODORAN SPRAY 🧴` |
| 10.5 | 11.62–12.89, 14.33–16.66 | "Kita punya GoSmell ni, kurangkan bau badan hampa bila hampa berpeluh." | chip `BERPELUH? SPRAY JE 💦` |
| 14.1 | 20.86–22.90 | "Haa, ada macam-macam jenis bau." | chip `BANYAK PILIHAN BAU 🌸` |
| 16.1 | 28.50–29.62, 31.43–33.22 | (lelaki) "Dia yang terbaik. Pakai sebulan pun tak habis lagi." | (tiada label: janggut dia isi jalur bawah) |
| 18.9 | 45.20–46.40 | "Tahan lama tau, banyak ni." | chip `SEBULAN PUN TAK HABIS ✔️` |
| 20.1 | 37.32–39.94 | CTA: "Jangan simpan kat troli dah. Check out sekarang." | |
| 22.7 | 39.96–42.56 (senyap) | dia angkat dua botol | end card |

Dibuang: pembuka lelaki 0.0–2.6 ("…bau busuk … ni weh": perkataan pertama & ketiga tak jelas), "masyaAllah" selepas
"GoSmell ni", "Kalau dia", semua ayat harga / promo / stok terhad, "Memang sangat-sangatlah" (tak habis ayat),
perkataan pertama IMG_4849 yang terpotong masa rakaman mula, "Ha ni hampa" sebelum CTA, dan jeda.

## Belum pasti

- **"Mari kita tanya tuan yang jual ni"**: "tuan" boleh jadi "tu"; Whisper dengar kedua-duanya.
- **"Ni hampa, tu dia"** dan **"hampa bila hampa berpeluh"**: loghat utara; "hampa" kadang dengar "hampir".
- **"Haa, ada macam-macam jenis bau"**: "jenis" kadang dengar "je ni".
- **"Dia yang terbaik"**: perkataan pertama "Dia" (rakaman baru mula); medium kadang dengar "Ini dia".
- **"Jangan simpan kat troli dah"**: "dah" kadang dengar "dia".
- **"Tahan lama tau, banyak ni"**: dia sebut "banyo" (loghat), caption tulis "banyak".

## Render (HyperFrames)

```
cd comp && npm install && cd ..                      # hyperframes@0.8.181 (dipin dalam comp/package.json)
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
export HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1

python3 sfx.py sfx/                                                  # semua SFX + music.wav
python3 transcribe.py proxy.mp4 transcript.json medium               # transcript.json (ada dalam folder ni)
python3 edit.py proxy.mp4 transcript.json sfx/ out/                  # preview: out/preview.mp4 (720x1280)
python3 edit.py master1080.mp4 transcript.json sfx/ final/ --final   # final:   final/final.mp4 (1080x1920)
python3 edit.py proxy.mp4 transcript.json sfx/ out/ --graphics-only  # ubah grafik sahaja, guna semula out/base.mp4
python3 check.py out/ check.jpg                                      # check sheet: zon UI + kotak kepala + kotak tengah

cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap   # cover -> snap/*.png -> ../cover.jpg
```

Kata-kata caption datang daripada `OVERRIDE` dalam `edit.py` (disemak dengan transkripsi semula per bahagian dengan
2–3 tetapan + envelope bunyi 10ms). `BREAK_BEFORE` tetapkan di mana caption pecah baris.

**Masa render:** di container ni (4 CPU, render lain berjalan serentak), pipeline preview penuh ~2m 40s–3m
(HyperFrames capture 25.5s / 765 frame ~1m 27s–1m 45s); render grafik sahaja ~2m 30s–3m.

Final: **25.5s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -11.4 LUFS, sudah render (HyperFrames)
