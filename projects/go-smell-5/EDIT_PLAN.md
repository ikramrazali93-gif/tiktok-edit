# Deodoran spray (GoSmell), video 5 ("Stopwatch sporty", tak payah fikir panjang): edit plan, preview v1 (HyperFrames)

Sumber: **IMG_4850** (19.4s) + **IMG_4853** (27.9s), iPhone, 1080×1920 portrait, HEVC HDR (HLG), 29.97fps
Preview v1: **24.9s** (daripada 47.2s gabungan), 720×1280, 30fps, SDR, suara −11.6 LUFS
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 5 daripada siri deodoran spray (folder GoSmell). Lelaki (selfie dekat, topi + cermin mata) buka dengan soalan,
kemudian dia (tudung putih + purdah) jawab sambil pegang tiga botol. **Dua muka**, kedua-duanya dijaga.
Sudut video ni: **berhenti fikir panjang / survey lama-lama, try satu dulu**. Brief asal minta sudut "hari kerja
panjang", tapi bila disemak dengan Whisper large-v3, ayat dia ialah "(Dok) fikir panjang sahaja, survey lama-lama,
hampa try sahaja produk ni" dan "Tak payah fikir panjang, terus ambil je" (dia gosok muka macam penat berfikir),
bukan pasal kerja. Jadi sudut ikut apa yang dia betul-betul cakap; motif jam randik (stopwatch) kekal sebab sesuai
dengan "survey lama-lama".
Siri: video 2 (`../go-smell-2`) panduan pilih bau, video 3 (`../go-smell-3`) cara guna + simpan spare, video 4
testimoni. Video lama `../go-smell` (jogging, oren/teal/ungu) tak diulang.

## Sumber master (dua klip jadi satu garis masa)

```
ffmpeg -i dl110/input.bin -i dl113/input.bin -filter_complex "
  [0:v]<tonemap>,trim=end_frame=581,setpts=PTS-STARTPTS[v0]; [0:a]atrim=0:19.3667[a0];
  [1:v]<tonemap>,trim=end_frame=836,setpts=PTS-STARTPTS[v1]; [1:a]atrim=0:27.8667[a1];
  [v0][a0][v1][a1]concat=n=2:v=1:a=1" master1080.mp4        # + proxy.mp4 720x1280
tonemap = zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,
          zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30
```

Master 0.00–19.37 = IMG_4850, 19.37–47.23 = IMG_4853. Semua masa dalam `edit.py` ialah masa master ini.

## Peraturan yang dipatuhi

- **Tiada harga / promo:** dibuang "Tu lah jangan simpan kat troli je, nanti promo ni habis, hampa check out
  sekarang" (IMG_4850 12.0–17.3), "Produk ni harga dia memang berpatutan, mampu milik, nak cuba" (IMG_4853, master
  23.6–26.7) dan "harganya tengah diskaun" (master 43.2–45.0, di bawah end card tanpa suara). Cerita troli ("hari tu
  aku dah masuk dalam troli tapi lupa, hampa macam tu juga ke?") pun dibuang sebab video 3 dah guna CTA troli.
- **Tiada dakwaan kesihatan:** cuma "kurangkan bau badan" dan "fresh" seperti disebut.
- **Tiada jenama dalam grafik:** label, cover, caption & hashtag guna "deodoran spray". "GoSmell" tak disebut dalam
  bahagian yang dipakai. Jenama yang tercetak pada botol (dalam footage & gambar kecil cover) ialah produk itu sendiri.
- **Tengah bersih:** kotak `KEEP_OUT` (x 160–920, y 480–1340) tiada label, sticker atau animasi.
- **Muka tak ditutup:** kotak kepala setiap ~0.5s untuk kedua-dua orang (`HEADS`, `HEAD_PAD` 0.55s), 44px bebas.
  Lelaki: dari topi sampai dagu (tangan yang gosok muka 19.4–20.9 dikira sekali). Dia: dari atas tudung sampai dagu
  bawah purdah. Shot selfie lelaki penuhkan jalur atas, jadi label dia di sudut atas kanan yang kosong (hook, TRY JE)
  atau chip kecil tanpa senget di jalur nipis atas caption (SURVEY LAMA-LAMA?). Label shot dia di jalur atas.
- **Tiada wipe skrin penuh:** peralihan = pita hazard kuning-hitam di tepi atas + tepi kiri dan kelipan ringan.

## Gaya: "Stopwatch sporty"

| Warna / font | Nilai | Guna |
|---|---|---|
| Kuning keselamatan | `#FFD60A` | sticker tag, blok perkataan aktif, kata kunci caption, CTA |
| Arang | `#1D1D1F` | chip, jalur caption, huruf sticker, bayang keras |
| Pita hazard | jalur −45° kuning/arang | atas sticker, progress, peralihan tepi |
| Font label | **Anton** (OFL, `comp/ANTON-OFL.txt`) | sticker, chip, end card |
| Font caption | **Rubik** 600–900 (OFL, `comp/RUBIK-OFL.txt`) | caption |

- **Sticker tag** (2): kad kuning senget ±3–4°, jalur hazard di atas, kicker pil arang, huruf Anton besar, bayang
  keras arang; "ditampar" masuk (scale 1.35 → 1, bunyi `slap`). `KETIAK KITA · BAU BANGKAI?! 😵` (hook) dan
  `⏱ STOP! · TAK PAYAH FIKIR PANJANG` (jarum jam randik pusing laju kemudian berhenti di 12, bunyi `stop`).
- **Chip** (5): pil arang, bingkai + bayang keras kuning, ikon kuning: jam randik berdetik (`SURVEY LAMA-LAMA?`,
  bunyi `tick`), tanda ✓ dilukis (`TRY JE!`), `BELUM CUBA? AMBIL SATU ☝️`, `SEMUA BAU FRESH 🍃`, `BAU BADAN` + meter
  5 bar yang turun ke 1 dan anak panah ↓ (bunyi `meter`).
- **Caption:** jalur arang dengan bucu kuning di kiri, perkataan putih, kata kunci kuning; blok kuning senget meluncur
  ke perkataan yang disebut dan perkataan itu jadi arang.
- **Progress:** trek jam randik di atas: isi pita hazard + ikon jam randik bergerak, jarumnya berpusing.
- **End card:** pil `⏱ SPRAY DEODORAN` + butang kuning besar `TEKAN BEG KUNING 🛒` di jalur atas (atas kepala dia;
  botol di bawah tak ditutup), bunyi loceng `bell`.
- **Bunyi:** muzik latar dijana sendiri (`music.wav`: kick lembut, clap, hat, bass pluck, stab synth, Am–F–C–G
  112bpm, bukan lagu berlesen), perlahan dan duck bawah suara. SFX semua dijana dalam `sfx.py`.

## Susunan

| TL | Masa master | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 1.03–6.40 | ⭐ **HOOK** (lelaki): "Produk ni yang untuk ketiak kita ni tak berbau kan, yang mana bau bangkai tu kan?" | sticker `KETIAK KITA · BAU BANGKAI?! 😵` |
| 5.4 | 19.86–23.58 | (lelaki gosok muka) "Fikir panjang sahaja, survey lama-lama. Hampa try sahaja produk ni." | chip `SURVEY LAMA-LAMA?` (jam berdetik), chip `TRY JE!` ✓ |
| 9.1 | 27.20–28.74 | "Try yang vanilla dulu kan." | |
| 10.6 | 29.58–31.06 | "Tak payah fikir panjang, terus ambil je." (kamera pusing ke dia) | sticker `STOP! · TAK PAYAH FIKIR PANJANG` |
| 12.1 | 31.40–33.34 | (dia) "Yang mana tak pernah try, try satu dulu." | chip `BELUM CUBA? AMBIL SATU ☝️` |
| 14.1 | 33.72–37.30 | "Semua bau dia best-best, fresh-fresh kan." | chip `SEMUA BAU FRESH 🍃` |
| 17.6 | 37.70–40.38 | "Dia boleh macam kurangkan kita punya bau badan." (dia spray ke ketiak) | chip `BAU BADAN` + meter turun |
| 20.3 | 41.12–43.26 | CTA: "Siapa nak, tengok dekat beg kuning bawah sekarang." | |
| 22.5 | 43.30–45.75 (senyap) | dia pegang tiga botol | end card |

Dibuang: saat pertama IMG_4850 ("…riki-riki", tak jelas), cerita troli + ayat promo dia, perkataan pertama IMG_4853
yang terpotong masa rakaman mula ("Dok…"), "harga dia memang berpatutan, mampu milik, nak cuba", "kan?" sebelum "Tak
payah", "…nya kan" yang meleret selepas "bau badan", "harganya tengah diskaun", dan jeda. Bunyi "Ya" sebelum "yang
mana tak pernah try" kekal dalam audio tapi tak dicaption.

## Belum pasti

- **"Tak payah fikir panjang, terus ambil je"**: Whisper large-v3 dengar "Tak payah" 4 kali daripada 5; medium dengar
  "Nak yang pikir panjang". Dipilih "Tak payah" sebab hanya itu yang masuk akal dalam ayat. Label `STOP! · TAK PAYAH
  FIKIR PANJANG` bergantung pada ini.
- **"Fikir panjang sahaja"**: loghat utara ("fikiaq"), Whisper dengar "pikap / pick up / pekiak / pikir panjang".
  Perkataan sebelumnya ("Dok bekerja/berkira"?) tak jelas dan dibuang.
- **"survey lama-lama"**: large-v3 dengar "survei/survey" setiap kali; medium "server/servis".
- **"tengok dekat beg kuning bawah"**: disebut laju; large-v3 dengar "beg kuning bawah" dengan konteks.
- **"Produk ni yang untuk ketiak…"**: perkataan sebelum "produk" dibuang (tak jelas).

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

Kata-kata caption datang daripada `OVERRIDE` dalam `edit.py` (disemak dengan Whisper large-v3 + medium pada setiap
bahagian dan pada audio potongan yang dicantum, + envelope bunyi 40ms). `BREAK_BEFORE` tetapkan di mana caption
pecah baris.

**Masa render:** di container ni (4 CPU), pipeline preview penuh ~2m (HyperFrames capture 24.9s / 747 frame ~1m 20s);
render grafik sahaja ~2m 30s.

Final: **24.9s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -11.6 LUFS, sudah render (HyperFrames)
