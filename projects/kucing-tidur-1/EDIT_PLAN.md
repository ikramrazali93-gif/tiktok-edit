# Bantal Kucing Tidur, video 1 (Lullaby bulan bintang): edit plan, preview v1 (HyperFrames)

Source: IMG_3079, iPhone, 1080×1920 portrait, HEVC HDR (HLG), 29.97fps, **35.9s**
Preview v1: **24.0s** (dipotong ~12s), 720×1280, 30fps, SDR, −11.5 LUFS
Final: **24.0s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), −11.5 LUFS, sudah render (HyperFrames)
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 1 daripada 3 untuk produk yang sama: bantal kucing tidur calico (badan bercorak bunga kecil, ekor kecil),
sama dengan produk dalam `../bantal-kucing-tidur` (video lama). Satu shot 35.9s di luar rumah: dia pegang
kucing, tepuk kepala, pusing tunjuk ketebalan, kemudian close-up muka tidur kucing. Muka dia ditutup niqab, jadi
J-cut tak nampak mulut tak sepadan.

Pipeline sama dengan siri HyperFrames: potongan, suara v2, SFX dan muzik latar lullaby (dijana, bukan lagu
berlesen) guna ffmpeg; lapisan grafik ialah komposisi **HyperFrames** (HTML + CSS + GSAP).

## Peraturan user

- **Tengah frame bersih:** kotak `KEEP_OUT` (x 160–920, y 480–1340 pada 1080×1920) tiada label, sticker,
  bintang atau animasi. `place()` dalam komposisi beri kos besar kalau grafik masuk kotak ni.
- **Label sikit & kecil:** 7 label sahaja untuk 24s (3 kad lampu tidur + 4 pil bulan), semua di jalur atas.
- **Muka tak ditutup:** lihat bawah.
- **Peralihan:** tiada wipe skrin penuh. Dua "lampu tidur malap": vignette gelap di tepi frame sahaja (tengah
  kekal jelas) + 7 bintang berkelip sepanjang tepi atas.
- **Tiada harga:** ayat "lah harga dia tengok promo" dipotong daripada CTA. Tiada label harga.

## Gaya: "Lullaby bulan bintang"

| Warna / font | Nilai | Guna |
|---|---|---|
| Biru malam | `#1C2150` / `#2A3170` | kad, pil, jalur caption, langit cover |
| Krim | `#FFF6E3` | huruf utama |
| Amber lampu tidur | `#FFC46B` | kata penting, cahaya kad, bulan, perkataan aktif caption, CTA |
| Lavender | `#C3B4F5` | kicker skrip, "zzz", kata kunci caption |
| Kuning bintang | `#FFE79A` | bintang berkelip, titik progress |
| Font bulat | **Fredoka** 500/600/700 (OFL, `comp/FREDOKA-OFL.txt`) | tajuk, caption, pil |
| Font skrip | **Caveat** 700 (OFL, `comp/CAVEAT-OFL.txt`) | kicker, ayat "selamat tidur, si comel" |

- **Kad lampu tidur (3):** kad kaca biru malam, bucu bulat, bingkai amber nipis, cahaya amber berdenyut
  perlahan, lencana bulan sabit dalam bulatan amber, kicker skrip lavender dan tajuk Fredoka (kata penting
  amber). "zzz" lavender terapung naik dari bucu kanan atas. Masuk perlahan dengan blur → jelas. Kalau ruang
  sempit, kad jadi 2 baris dan lencana bulan dibuang.
- **Pil bulan (4):** pil biru malam, ikon bulan sabit amber, bintang kecil berkelip di bucu.
- **Caption:** pil biru malam lembut, huruf krim Fredoka 46px; kata kunci lavender; perkataan yang sedang
  disebut jadi amber bercahaya dengan bintang kecil ✦ bergerak di atasnya.
- **Progress:** garis titik-titik bintang di tepi atas, bulan sabit kecil bergerak sepanjang garis.
- **End card (kecil):** kad lampu tidur "*selamat tidur, si comel* / Bantal **Kucing Tidur**" di jalur atas, pil
  `± 56 cm · gebu · lembut` + pil amber `Tekan beg kuning 🛒` di jalur bawah.
- **SFX:** `twinkle` (kad), bunyi baru `chime` (pil), bunyi baru `hush` (lampu malap), `shimmer` (end card).
  Muzik latar baru: lullaby kotak muzik 3/4, 66 bpm (`music.wav`), perlahan bawah suara.

## Muka tak ditutup

- Kotak kepala + hijab + niqab ditanda setiap 1s daripada frame proxy bergrid (`HEADS` dalam `edit.py`,
  `HEAD_PAD` 0.8s). Setiap grafik 44px bebas daripada semua kotak kepala dalam tempohnya.
- Muka kucing ditanda (`FACES`) sebagai kos lembut: label cuba elak, tapi muka dia tetap keutamaan.
- Hook ada dua kad, satu untuk setiap shot: close-up (kepala dia di kiri atas → kad di kanan atas) dan shot
  kedua (kepala dia di kanan → kad di kiri atas).
- `check.py` (27 frame): tiada label, caption atau end card atas muka dia, dalam kotak tengah atau zon UI.

## Susunan

| TL | Masa asal (audio / visual) | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 0.32–1.72 + 3.01–4.20 / 24.6, 2.9 | ⭐ **HOOK** (ayat pembuka dia, J-cut atas close-up muka tidur kucing): "Anak korang tak ada bantal peluk lagi? Dia minat kucing pula." | kad `Belum ada / bantal peluk? 🌙` → kad `Si kecil / minat kucing? 🐱` |
| 2.6 | 4.30–9.40 | "Tengok kucing yang comel ni, daripada kepala sampai ke badan dia semua lembut." (dia tepuk kepala kucing) | pil `Lembut kepala sampai badan ☁️` |
| 7.7 | 9.52–10.30 | "Gebu macam tu," | – |
| 8.5 | 11.15–15.30 | lampu malap + "Saiz dia lebih kurang dalam 56cm macam tu lah." | pil `Saiz ± 56 cm 📏` |
| 12.6 | 15.34–17.00 + 19.46–21.42 | "Tapi dia memang betul-betul lembut. Besar macam ni. Tu ketebalan dia." (pusing tunjuk sisi) | pil `Tebal & gebu ☁️` |
| 16.2 | 22.72–24.62 | lampu malap + "Close up material dia pun best tau." | – |
| 18.1 | 26.22–27.44 + 27.90–29.08 | dia bersenandung "🎶 tain tain tain 🎶" atas close-up muka tidur, kemudian "Comel!" | kad `shh... dia tidur / Muka tidur, comel! 😴` |
| 20.5 | 32.22–33.11 + 34.35–35.06 | CTA: "Cepat-cepat tengok sekarang!" (dia tunjuk ke bawah) | pil `Tengok beg kuning 👇` |
| 22.1 | 34.95–35.88 (slow-mo 0.5×, senyap) | dia peluk kucing | end card |

Dibuang: jeda + "haa, lepas tu" (tak jelas) dalam hook, "Kau" sebelum "tengok", jeda selepas "Gebu macam tu",
"dan lebak tau, lebak macam ni" (tak jelas), "Kita" sebelum "close up" (tak jelas), "tu" sebelum senandung, bunyi
"tutup mata kucing ni (?)" dan "Okey korang?" (tak jelas), **"lah harga dia tengok promo"** (harga), hujung klip.

## Belum pasti

- **Saiz "56cm"**: dua pass dengar "56cm", satu pass fokus dengar "55cm". Label & caption tulis **56 cm**.
- **"Gebu macam tu"**: satu pass dengar "Bunga/Gubung macam tu". Dia picit kucing masa tu, jadi "Gebu".
- **"Besar macam ni"**: transkripsi asal dengar "besar" (yakin), tapi semakan preview dengar "sebab/sap macam ni".
- **"Dia minat kucing pula"**: semakan preview dengar "kena minat kucing" (suku kata pertama perlahan).
- **"sekarang!"** (CTA): Whisper dengar "kan" sahaja selepas "tengok"; bunyi "seka-" perlahan.
- **Senandung "tain tain tain"**: bunyi main-main (bukan perkataan); caption tulis "🎶 tain tain tain 🎶".

## Render (HyperFrames)

```
cd comp && npm install && cd ..                      # hyperframes@0.8.181 (dipin dalam comp/package.json)
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
export HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1

python3 sfx.py sfx/                                                  # semua SFX + music.wav (lullaby) + chime, hush
python3 edit.py proxy.mp4 transcript.json sfx/ out/                  # preview: out/preview.mp4 (720x1280)
python3 edit.py master1080.mp4 transcript.json sfx/ final/ --final   # final:   final/final.mp4 (1080x1920)
python3 edit.py proxy.mp4 transcript.json sfx/ out/ --graphics-only  # ubah grafik sahaja, guna semula out/base.mp4
python3 check.py out/ check.jpg                                      # check sheet: zon UI + kotak kepala + kotak tengah

cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap   # cover -> snap/*.png -> ../cover.jpg
```

Master/proxy dibina dengan rantai tone-map HLG:
`zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30`
(master crf 12, proxy 720×1280).

Kata-kata caption datang daripada `OVERRIDE` dalam `edit.py` (disemak dengan transkripsi semula per bahagian +
envelope bunyi 10ms). `BREAK_BEFORE` tetapkan di mana caption pecah baris.

**Masa render:** di container ni (4 CPU, tiada GPU, render lain berjalan serentak), HyperFrames capture 24.0s
(720 frame) ambil lebih kurang 1m 30s–2m 10s; keseluruhan pipeline preview ~2–3 minit.
