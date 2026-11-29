# Bantal Kucing Tidur, video 3 (Gelembung sabun): edit plan, preview v1 (HyperFrames)

Source: IMG_3081, iPhone, 1080×1920 portrait, HEVC HDR (HLG), 29.97fps, **33.6s**
Preview v1: **25.2s** (dipotong ~8s), 720×1280, 30fps, SDR, −11.3 LUFS
Final: **25.2s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), −11.3 LUFS, sudah render (HyperFrames)
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 3 daripada 3 untuk produk yang sama: bantal kucing tidur calico (badan bercorak, ekor kecil), sama dengan
`../kucing-tidur-1` (video 1, tema "Lullaby bulan bintang", sudut "teman tidur anak"), `../kucing-tidur-2` (video 2,
tema "Teh petang bunga vintaj", sudut "hadiah anak buah") dan video lama `../bantal-kucing-tidur`. Satu shot 33.6s
di bawah porch: mula dengan close-up muka tidur kucing (muka dia tersorok di belakang kucing), kemudian dia peluk
kucing (muka menjenguk di kiri, lepas tu di kanan), dan habis dengan kucing didekatkan ke kamera. Muka dia ditutup
niqab, jadi J-cut tak nampak mulut tak sepadan.

**Sudut video ni (lain daripada video 1, 2 & video lama):** "Stop scroll!", untuk **geng dewasa yang tak tahan benda
comel** (teman peluk untuk diri sendiri, hiasan bilik), anak pun suka.

Pipeline sama dengan siri HyperFrames: potongan, suara v2, SFX dan muzik latar "bubbly" (dijana, bukan lagu
berlesen) guna ffmpeg; lapisan grafik ialah komposisi **HyperFrames** (HTML + CSS + GSAP).

## Peraturan user

- **Tengah frame bersih:** kotak `KEEP_OUT` (x 160–920, y 480–1340 pada 1080×1920) tiada label, gelembung atau
  animasi. `place()` dalam komposisi beri kos besar kalau grafik masuk kotak ni.
- **Label sikit & kecil:** 6 label sahaja untuk 25s (2 kad gelembung + 4 tag gelembung bulat), semua di jalur atas.
  Tag boleh turun ke celah tepat atas caption bila kepala dia penuhi jalur atas (tak berlaku dalam video ni).
- **Muka tak ditutup:** lihat bawah.
- **Peralihan:** tiada wipe skrin penuh. Dua "bubble drift": vignette mutiara lembut di tepi frame + gelembung kecil
  naik di jidar kiri (x < 160) dan pecah di dua bucu jalur atas.
- **Tiada harga:** ayat "Harga tengah promo memang berbaloi" dibuang. Tiada label harga.

## Gaya: "Gelembung sabun"

| Warna / font | Nilai | Guna |
|---|---|---|
| Rim iridescent | conic `#8FE3E6 → #B9A8F0 → #F7B7D2 → #FFE3B0 → #BDF0D8` | bingkai kad, tag, caption, progress |
| Mutiara | `#F7FBFF` / `rgba(232,240,255)` | isi kad, tag, pil caption |
| Teal gelap | `#24506A` | huruf utama |
| Lilac | `#7C5CC4` | kicker, kata kunci caption |
| Oren calico | `#E8893A` | kata penting, perkataan aktif caption, CTA (warna bulu kucing) |
| Font bulat tebal | **Fredoka** 700 (OFL, `comp/FREDOKA-OFL.txt`) | tajuk kad, end card |
| Font caption/tag | **Nunito** 700/800 (OFL, `comp/NUNITO-OFL.txt`) | caption, tag, kicker |

- **Kad gelembung (2):** pil mutiara dengan rim iridescent dan kilauan putih di atas kiri, emoji dalam gelembung
  kecil, kicker lilac + tajuk Fredoka (kata penting oren). Masuk dengan "pop" (skala 0.3 → 1, back.out), perkataan
  naik satu-satu, kilauan menyapu sekali, terapung perlahan; keluar dengan "pecah" (kembang sikit, hilang). Tiga
  gelembung kecil di tepi kad naik dan pecah.
- **Tag gelembung bulat (4):** pil mutiara kecil, rim iridescent, emoji dalam gelembung; masuk "pop" melantun,
  terapung, keluar "pecah".
- **Caption:** pil mutiara dengan rim iridescent nipis; huruf teal Nunito 44px; kata kunci lilac; perkataan yang
  sedang disebut jadi oren dengan gelembung kecil melantun di atasnya.
- **Progress:** garis mutiara nipis (isi kecerunan aqua → lilac → pink → emas), gelembung kecil bergerak di depan.
- **End card (kecil):** kad gelembung "*teman peluk paling comel* / Kucing **Tidur** 😴" + tag
  `bulu lembut · fluffy · besar` dan pil oren `Tekan beg kuning 🛒`. Kepala dia di kanan atas masa end card, jadi
  `place()` letak tag + CTA di kiri atas dan kad di jalur bawah (atas badan kucing, bawah kotak tengah).
- **SFX:** bunyi baru `bubpop` (gelembung pecah, untuk tag), `blub` (kelompok gelembung naik, untuk bubble drift),
  `glint` (kilauan mutiara, untuk kad & end card). Muzik latar baru: "bubbly" 4/4, 100 bpm, pad lembut + petikan
  macam marimba + figura gelembung naik (`music.wav`), perlahan bawah suara.

## Muka tak ditutup

- Kotak kepala + hijab + niqab ditanda setiap 1s daripada frame proxy bergrid (`HEADS` dalam `edit.py`,
  `HEAD_PAD` 0.8s). 0–7s kepala dia tersorok di belakang kucing (close-up); 8–10s kotak konservatif di belakang
  kepala kucing. Setiap grafik 44px bebas daripada semua kotak kepala dalam tempohnya.
- Muka kucing ditanda (`FACES`) sebagai kos lembut: label cuba elak, tapi muka dia tetap keutamaan.
- `check.py` (26 frame): tiada label, caption atau end card atas muka dia, dalam kotak tengah atau zon UI.

## Susunan

| TL | Masa asal | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 0.42–3.98 | ⭐ **HOOK** (ayat pembuka dia, atas close-up muka tidur kucing): "Stop scroll! Cuba tengok muka dia ni." | kad `✋ Stop scroll!` (kicker *cuba tengok muka dia ni*) |
| 3.6 | 4.40–5.92 | "Comel kan?" | tag `🥺 Comel kan?` |
| 5.1 | 5.97–8.84 | "Siapa je tak excited tengok comel macam ni." (dia tarik kucing ke belakang, tunjuk) | – |
| 8.0 | 9.12–12.86 | bubble drift + "Dah lah bulu lembut, sedap peluk, fluffy." | tag `☁️ Bulu lembut · fluffy` |
| 11.7 | 15.32–17.68 | bubble drift + "Dah ada ke belum bantal yang comel macam ni?" | kad `🫧 Dah ada ke belum?` (kicker *kucing tidur bulu gebu*) |
| 14.1 | 17.68–22.40 | "Belilah anak korang yang suka sangat dengan meow-meow. Buat bantal peluk, teman tidur." | tag `😴 Bantal peluk + teman tidur` |
| 18.8 | 23.68–26.50 | "Comel, mesti dia bahagia dan excited lah." | – |
| 21.6 | 30.40–31.60 | "Besar pun besar juga ni." (kucing didekatkan ke kamera) | tag `🤗 Besar pun besar!` |
| 22.8 | 31.60–33.55 (slow-mo 0.8×, senyap) | kucing dekat kamera, dia pegang | end card |

Dibuang: senandung "tain tain tain" (13.3–14.9), "Ha," sebelum "dah ada ke belum", "kan?" panjang selepas "teman
tidur", "okey?" selepas "excited lah", ayat harga "Harga tengah promo memang berbaloi" (27.4–30.3), jeda.

## Belum pasti

- **"Dah lah bulu lembut"**: Whisper dengar "Dah lega, bule, lembut" (tiga kali) dan sekali "kebulan". Maksud paling
  munasabah "dah lah bulu lembut"; caption tulis macam tu, label tulis `Bulu lembut · fluffy`.
- **"Stop scroll!"**: Whisper tulis "Stop Scrooge" (bunyi "scroll" dia panjang).
- **"bantal"**: dia sebut "bantai" / "bantian"; caption tulis "bantal".
- **"teman tidur"**: semakan preview dengar "teman tidang".
- **"Besar pun besar juga ni"**: semakan preview dengar "besar je kat ni" / "besar saja".
- **"excited lah"**: "lah" pendek dan perlahan; satu semakan dengar "teruja".

## Render (HyperFrames)

```
cd comp && npm install && cd ..                      # hyperframes@0.8.181 (dipin dalam comp/package.json)
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
export HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1

python3 sfx.py sfx/                                                  # semua SFX + music.wav (bubbly) + bubpop, blub, glint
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
envelope bunyi 50ms). `BREAK_BEFORE` tetapkan di mana caption pecah baris.

**Masa render:** di container ni (4 CPU, tiada GPU, render lain berjalan serentak), HyperFrames capture 25.2s
(754 frame) ambil lebih kurang 1m 15s–1m 40s; keseluruhan pipeline preview ~2–3 minit.
