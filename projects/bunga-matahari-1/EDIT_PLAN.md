# Bantal bunga matahari, video 1 (Ladang bunga matahari): edit plan, preview v1 (HyperFrames)

Source: IMG_3086, iPhone, 1080×1920 portrait, HEVC HDR (HLG), **38.6s**
Preview v1: **28.6s** (dipotong ~10s), 720×1280, 30fps, SDR, −11.5 LUFS suara (campuran akhir −11.3 LUFS)
Final: **28.6s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), −11.3 LUFS, sudah render (HyperFrames)
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 1 daripada 3 untuk produk ni (batch 10, #13): dua bantal bentuk bunga matahari, kelopak kuning velvet bercorak
garis, tengah coklat bulu-bulu fluffy dengan jahitan petak, dua saiz (47cm dan 37cm). Satu shot 38.6s di luar
(pokok + padang di belakang): dia pegang bantal besar di kiri dan kecil di kanan depan badan, kepala dia di atas
tengah; 13–15s dia tunjuk yang besar (47cm), 16–18s angkat yang kecil (37cm); 24–27s close-up tengah dan kelopak
bantal besar; dari 29s dia pegang dua-dua semula, ibu jari ke atas 34–37s, peluk di 38s. Muka dia ditutup niqab,
jadi potongan dalam ayat tak nampak mulut tak sepadan.

**Sudut video ni:** **ceriakan sofa / ruang tamu + teman peluk masa tengok TV.** Video 2 & 3 produk ni kena guna
sudut lain. Video bunga lama (`bantal-bunga-emoji` bunga pelangi, `bantal-bunga-daisy`, `bantal-bunga-korea`,
`bantal-bunga-senyum`, `kusyen-bunga`) ialah produk lain; tema, hook dan pembukaan caption video ni berbeza.

Pipeline sama dengan siri HyperFrames: potongan, suara v2, SFX dan muzik latar "ladang" (dijana, bukan lagu
berlesen) guna ffmpeg; lapisan grafik ialah komposisi **HyperFrames** (HTML + CSS + GSAP).

## Peraturan user

- **Tengah frame bersih:** kotak `KEEP_OUT` (x 160–920, y 480–1340 pada 1080×1920) tiada label, kelopak atau
  animasi. `place()` dalam komposisi beri kos besar kalau grafik masuk kotak ni.
- **Label sikit & kecil:** 8 label untuk 28.6s (2 kad matahari + 6 tag berkelopak), semua di jalur atas (langit +
  pokok atas kepala dia).
- **Muka tak ditutup:** lihat bawah.
- **Peralihan:** tiada wipe skrin penuh. Tiga "angin pagi" di tepi frame sahaja: cahaya matahari menyapu
  sepanjang tepi atas (bawah progress bar), suku sinar matahari terbuka di bucu kiri atas (x 60–200, y 175–315),
  dan kelopak + daun gugur di jidar kiri (x 60–150).
- **Tiada harga:** dia tak sebut harga. (Dalam semakan preview, Whisper sekali tersalah dengar "37cm" sebagai
  "RM3700"; dalam audio memang "37 sentimeter", tiada harga.) Tiada label atau hashtag harga.
- **Tiada dakwaan kesihatan.** Tiada nama jenama.

## Gaya: "Ladang bunga matahari"

Padang bunga matahari waktu pagi: sinar matahari di bucu, tag bertepi kelopak, kuning cerah / madu, coklat tengah
bunga, hijau daun, krim. Easing hangat dan ceria (`back.out`, `sine`) di luar tengah frame, bunga bergoyang
perlahan ikut rentak muzik (104 bpm).

| Warna / font | Nilai | Guna |
|---|---|---|
| Kuning matahari | `#FFC928` / `#FFD84D` / `#FFE98A` | kelopak, tag kuning, sinar, CTA |
| Madu | `#F2A007` / `#E08600` | rim kad/tag/caption, kata penting, perkataan aktif |
| Coklat tengah bunga | `#5A3416` / `#3B2210` / `#4A2A12` | teks, lencana biji (petak macam bantal) |
| Hijau daun | `#4E8C2B` / `#7CB342` / `#3E7A22` | kicker, kata kunci caption, progress batang |
| Krim | `#FFF6DC` | badan kad, tag, pil caption |
| Font tajuk | **Baloo 2** 700/800 (OFL, `comp/BALOO2-OFL.txt`) | tajuk kad, end card, cover |
| Font caption/tag | **Nunito** 700/800/900 (OFL, `comp/NUNITO-OFL.txt`) | caption, tag, kicker |

- **Kad matahari (2):** kad krim dengan rim gradien kuning-madu, lencana bunga matahari (kelopak dua lapis +
  tengah coklat berpetak macam bantal tu) dengan emoji di tengah, halo sinar matahari berpusing perlahan di belakang
  lencana, sinar kecil di bucu kiri atas kad, kicker hijau huruf besar + tajuk Baloo 2 coklat (kata penting madu).
  Masuk "mekar" (skala 0.6 → 1, condong −7° → 0, `back.out`), lencana berpusing masuk, perkataan timbul satu-satu,
  kilauan menyapu kad, bunga bergoyang ±1.2° ikut 2 beat; kilauan kecil di bucu kad.
- **Tag berkelopak (6):** pil krim atau kuning (bergilir) dikelilingi cincin kelopak bunga matahari, lencana biji
  coklat berpetak dengan emoji; kelopak "mekar" satu-satu di sekeliling tag bila masuk, bergoyang perlahan.
- **Caption:** pil krim dengan rim madu; huruf coklat Nunito 900 44px; kata kunci hijau daun; perkataan yang sedang
  disebut jadi madu dan melompat sikit, dengan bunga matahari kecil berpusing di atasnya.
- **Progress:** batang hijau nipis di atas, bunga matahari kecil berpusing bergerak di hujungnya.
- **End card (kecil, jalur bawah):** di hujung video dia peluk bantal dengan kepala tinggi dalam frame, jadi jalur
  atas terlalu sempit; end card jadi satu kumpulan padat di jalur bawah: kad matahari "*CERIAKAN SUDUT SOFA* /
  Bantal **Bunga Matahari**" + pil krim `2 saiz · 37cm · 47cm` dan pil kuning `Tekan beg kuning 🛒` sebelah-menyebelah.
- **SFX:** bunyi baru `sunny` (chord C add9 + ding, hook & end card), `bloom` (pluck naik + kelopak berkibar, kad &
  CTA), `petal` (tick kecil, tag), `breeze` (angin lembut, peralihan tepi). Muzik latar baru: ukulele-ish ceria
  104 bpm, C–G–Am–F, strum + bass + shaker, wisel dari bar 4 (`music.wav`), perlahan bawah suara (vol 0.24, duck
  0.05).

## Muka tak ditutup

- Kotak kepala + hijab + niqab + cermin mata ditanda setiap 1s (0–38s) daripada frame proxy bergrid (`HEADS` dalam
  `edit.py`, `HEAD_PAD` 0.8s). Setiap grafik 44px bebas daripada semua kotak kepala dalam tempohnya.
- 24–27s (close-up bantal besar): kepala dia tersorok; kotak atas-tengah sebagai langkah selamat.
- Hook & "Peluk sambil tengok TV" jadi kad satu baris (kepala dia mula y ~400, jalur atas cuma ~180px); tag
  "Besar · 47cm" jadi tag (12–15s kepala dia lebih tinggi, y ~365).
- `check.py` (`sheet.jpg`): tiada label, caption atau end card atas muka dia, kotak tengah kosong (end card guna 60px
  terbawah kotak tengah: tangan dia / kelopak bawah bantal), zon UI bersih.

## Susunan

| TL | Masa asal | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 0.45–2.56, 3.17–5.34 (zoom 1.05× dari 3.17) | ⭐ **HOOK** (pembuka asal dia, jeda dipotong): "Sofa korang nampak kosong? Dah ada ke belum bantal bunga comel-comel?" | kad `☀️ Tanam bunga matahari!` (kicker *sofa nampak kosong?*) |
| 4.3 | 5.38–7.66 | "Kalau belum ada tengok bantal bunga matahari ni." | (kad hook sambung) |
| 6.6 | 8.05–11.10 (zoom 1.05×) | "Ada dua saiz, comel sangat design dia ni." | – |
| 9.6 | 11.47–12.97 | "Depan belakang design yang sama" | tag `🔄 Depan & belakang sama` |
| 11.1 | 13.47–15.70 | peralihan + "Yang ni size 47cm." (tunjuk yang besar) | tag `📏 Besar · 47cm` |
| 13.3 | 16.57–18.62 (zoom 1.05×) | "Yang ni size 37cm." (angkat yang kecil) | tag `🌼 Kecil · 37cm` |
| 15.4 | 24.98–27.20, 27.20–29.96 (zoom 1.05×) | peralihan + "Yang tengah ni material bulu-bulu fluffy. Yang tepi ni material velvet. Cantik, lembut je." (close-up) | tag `☁️ Tengah: bulu fluffy`, tag `✨ Tepi: velvet` |
| 20.4 | 30.21–33.95 | peralihan + "Buat peluk dekat sofa sambil tengok TV pun boleh tak." | kad `📺 Peluk sambil tengok TV` (kicker *sudut sofa ceria*) |
| 24.1 | 34.27–35.49 (zoom 1.05×) | "Sangat-sangat lawa." (ibu jari) | – |
| 25.3 | 35.67–36.95 | CTA: "korang tengok dekat beg kuning." | tag `🛒 Tengok beg kuning` |
| 26.6 | 36.95–38.50 (slow-mo 0.8×, senyap) | dia peluk dua-dua bantal | end card |

Dibuang: jeda selepas "kosong" (2.56–3.17), jeda sebelum "Ada dua saiz" (7.66–8.05), "okey ni" selepas "sama"
(12.97–13.47), "Nah tengok tu" (15.8–16.4), ayat tak jelas "Lihat saya terlihat tu" (18.6–19.4) dan ulangan
"37cm dengan 47cm" (19.7–21.2), "Okey, lembut macam ni" (21.6–23.0; "lembut" disebut lagi dalam "Cantik, lembut
je"), tersasul "Material dia jenis material" (23.5–25.0), jeda sebelum "Buat peluk" dan "Sangat-sangat", "Okey"
sebelum CTA (35.55–35.67), hujung.

## Belum pasti

- **"peluk"** dalam "Buat peluk dekat sofa": Whisper dengar "pelut" (sumber & preview); konteks jelas "peluk".
  Caption tulis "peluk".
- **"bantal"**: Whisper dengar "banta" / "bantai"; caption "bantal".
- **"comel-comel"** dalam hook: transkripsi penuh "comel-comel"; preview kadang dengar "cumi-cumi". Caption
  "comel-comel".
- **"design"**: dia sebut "desain"; caption tulis "design" (ejaan biasa di Malaysia).
- **"Yang ni size 47cm"**: preview kadang dengar "Sekarang ni size 47cm" (bunyi "Ya-ang" panjang); potongan di 13.47
  jatuh atas senyap (−42 dB), jadi tiada perkataan terpotong.
- **"Yang ni size 37cm"**: bila dipotong sendiri Whisper berhalusinasi ("Adakah yang ini", "Alik-alik..."); audio
  sama dengan sumber "Yang ni size 37cm". Hujung "sentimeter" dipotong pada lekuk −25 dB (18.62) sebelum ayat
  "Lihat saya..." yang dibuang.
- **"lawa"**: preview dengar "lawak" (bunyi hujung nafas); caption "lawa".

Semakan preview (Whisper semula per bahagian): semua perkataan ada dan tak terpotong, termasuk permulaan hook
("Sofa" mula 0.00), "Dah ada ke belum", "Kalau belum ada", "Depan belakang design sama", "Yang tengah ni... velvet,
cantik, lembut" dan CTA "korang tengok dekat beg kuning" (habis 26.59, end card mula 26.61).

## Render (HyperFrames)

```
cd comp && npm install && cd ..                      # hyperframes@0.8.181 (dipin dalam comp/package.json)
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
export HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1

python3 sfx.py sfx/                                                  # semua SFX + music.wav (ladang) + sunny, bloom, petal, breeze
python3 edit.py proxy.mp4 transcript.json sfx/ out/                  # preview: out/preview.mp4 (720x1280)
python3 edit.py master1080.mp4 transcript.json sfx/ final/ --final   # final:   final/final.mp4 (1080x1920)
python3 edit.py proxy.mp4 transcript.json sfx/ out/ --graphics-only  # ubah grafik sahaja, guna semula out/base.mp4
python3 check.py out/ sheet.jpg                                      # check sheet: zon UI + kotak kepala + kotak tengah

cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap   # cover -> snap/*.png -> ../cover.jpg
```

Master/proxy dibina dengan rantai tone-map HLG:
`zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30`
(master crf 12, proxy 720×1280). Cover: `cover/frame.jpg` = frame master 4.8s.

Kata-kata caption datang daripada transkripsi + `FIX` / `OVERRIDE` / `DROP` dalam `edit.py` (disemak dengan
transkripsi semula per bahagian + envelope bunyi 50ms / 10ms). `BREAK_BEFORE` tetapkan di mana caption pecah baris.

**Masa render:** di container ni (4 CPU, tiada GPU), HyperFrames capture 28.5s (857 frame) ambil 1m 10s;
keseluruhan pipeline preview (klip + audio + HyperFrames + mux) 1m 44s.
