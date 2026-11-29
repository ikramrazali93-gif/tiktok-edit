# Bantal Kucing Tidur, video 2 (Teh petang bunga vintaj): edit plan, preview v1 (HyperFrames)

Source: IMG_3080, iPhone, 1080×1920 portrait, HEVC HDR (HLG), 29.97fps, **42.1s**
Preview v1: **32.2s** (dipotong ~10s), 720×1280, 30fps, SDR, −11.5 LUFS
Final: **32.2s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), −11.5 LUFS, sudah render (HyperFrames)
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 2 daripada 3 untuk produk yang sama: bantal kucing tidur calico (badan bercorak bunga kecil, ekor kecil),
sama dengan `../kucing-tidur-1` (video 1, tema "Lullaby bulan bintang", sudut "teman tidur anak") dan video lama
`../bantal-kucing-tidur`. Satu shot 42.1s di luar rumah: dia peluk kucing, cakap pasal bagi kepada anak buah,
senaraikan haiwan lain dalam koleksi, dekatkan kucing ke kamera, kemudian tunjuk sebagai alas belakang. Muka dia
ditutup niqab, jadi J-cut tak nampak mulut tak sepadan.

**Sudut video ni (lain daripada video 1 & video lama):** hadiah dari mak su / mak ngah / pak long untuk **anak buah**.

Pipeline sama dengan siri HyperFrames: potongan, suara v2, SFX dan muzik latar teh petang (dijana, bukan lagu
berlesen) guna ffmpeg; lapisan grafik ialah komposisi **HyperFrames** (HTML + CSS + GSAP).

## Peraturan user

- **Tengah frame bersih:** kotak `KEEP_OUT` (x 160–920, y 480–1340 pada 1080×1920) tiada label, sticker, bunga atau
  animasi. `place()` dalam komposisi beri kos besar kalau grafik masuk kotak ni.
- **Label sikit & kecil:** 7 label sahaja untuk 32s (3 kad renda + 4 tag teh). Kad di jalur atas. Tag teh cuba
  tergantung di jalur atas dulu; bila kepala dia tinggi (21–31s), tag duduk dalam celah sempit tepat atas caption
  (boleh sentuh 24px paling bawah kotak tengah, iaitu jubah dia / hujung bawah kucing).
- **Muka tak ditutup:** lihat bawah.
- **Peralihan:** tiada wipe skrin penuh. Dua "garland": vignette krim lembut di tepi frame + ranting bunga kecil
  mekar di empat bucu (tengah kekal jelas).
- **Tiada harga:** klip ni memang tiada sebutan harga. Tiada label harga.

## Gaya: "Teh petang bunga vintaj"

| Warna / font | Nilai | Guna |
|---|---|---|
| Krim kertas | `#FFF9EE` / `#FBF4E6` | kad renda, pil caption, vignette |
| Coklat teh | `#5B3F33` | huruf utama |
| Rose lembut | `#C2707E` / `#E3A3AC` | kata penting (italic), kicker skrip, perkataan aktif caption, bunga, CTA |
| Sage | `#6F8C6B` / `#A9BFA3` | tag teh, kata kunci caption, daun, progress |
| Kuning lembut | `#F6E2A6` | kata penting dalam tag teh, tengah bunga |
| Font serif | **Playfair Display** 700 / 600–700 italic (OFL, `comp/PLAYFAIR-OFL.txt`) | tajuk kad, end card |
| Font skrip | **Dancing Script** 700 (OFL, `comp/DANCING-SCRIPT-OFL.txt`) | kicker |
| Font bulat | **Nunito** 700/800 (OFL, `comp/NUNITO-OFL.txt`) | caption, tag |

- **Kad renda (3):** kertas krim, bucu bulat, tepi renda berkelok (SVG scallop) dengan lubang kecil rose, garis
  putus-putus rose di dalam, lencana cawan teh dalam bulatan pink, kicker skrip rose dan tajuk Playfair (kata penting
  italic rose). Bunga lima kelopak (macam corak badan kucing) dan sehelai daun mekar di bucu kad. Masuk perlahan
  dengan sedikit pusing (−2.5° → 0°).
- **Tag teh (4):** tag hijau sage macam label uncang teh, ada lubang tali, tergantung pada tali krim; masuk dengan
  ayunan lembut (elastic) dan berayun perlahan. Bila duduk di celah bawah, tali disembunyikan.
- **Caption:** pil krim, garis rose dua lapis; huruf coklat teh Nunito 44px; kata kunci sage; perkataan yang sedang
  disebut jadi rose dengan bunga kecil berpusing di atasnya.
- **Progress:** garis nipis dengan sulur sage, bunga kecil mekar bila bar sampai, cawan teh kecil bergerak di depan.
- **End card (kecil):** kad renda "*hadiah comel untuk anak buah* / Bantal **Kucing Tidur**" di jalur atas, tag
  `gebu · lembut · banyak haiwan` + pil rose `Tekan beg kuning 🛒` di jalur bawah.
- **SFX:** bunyi baru `tink` (cawan porselin, untuk kad & end card), `chime` (tag), bunyi baru `bloom` (garland).
  Muzik latar baru: teh petang 6/8, 84 bpm, petikan macam harpa + pad lembut (`music.wav`), perlahan bawah suara.

## Muka tak ditutup

- Kotak kepala + hijab + niqab ditanda setiap 1s daripada frame proxy bergrid (`HEADS` dalam `edit.py`,
  `HEAD_PAD` 0.8s). Setiap grafik 44px bebas daripada semua kotak kepala dalam tempohnya.
- Muka kucing ditanda (`FACES`) sebagai kos lembut: label cuba elak, tapi muka dia tetap keutamaan.
- 0–20s kepala dia di kanan (x 0.56–1.0, y 0.25–0.53): kad di kiri atas. 21–31s kepala dia di kiri/tengah atas:
  tag teh turun ke celah atas caption.
- `check.py` (29 frame): tiada label, caption atau end card atas muka dia, dalam kotak tengah atau zon UI.

## Susunan

| TL | Masa asal (audio / visual) | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 6.42–8.10 + 8.42–9.97 / 22.30, 8.42 | ⭐ **HOOK** (ayat hadiah dia, dipindah ke depan, J-cut atas kucing yang didekatkan ke kamera): "Bagi ada dekat anak buah kan, confirm anak buah senyum." | kad `Hadiah untuk / anak buah 🎁` (kicker *dari mak su, mak ngah, pak long...*) |
| 3.2 | 12.42–14.66 | "“Sayang mak su!” dia cakap kan." | kad `“Sayang / mak su!” 🥰` (kicker *confirm dia cakap*) |
| 5.5 | 0.00–6.02 | garland + "Saya tak sangka bantal yang comel macam ni boleh buat orang senyum dan happy." (ayat pembuka asal) | – |
| 11.5 | 17.41–21.88 + 21.98–26.27 | "Korang boleh tengok, dia ada macam-macam haiwan. Nak kucing ke, nak domba macam kambing tu ke, ataupun nak gajah ke, musang ke semua." | kad `Ada / macam-macam haiwan 🐾` (kicker *kucing · domba · gajah · musang*) |
| 20.2 | 27.60–28.58 | "Besar, lebar macam ni." | – |
| 21.2 | 30.37–32.74 | garland + "Badan pun lembut, kepala pun lembut." | tag `Lembut satu badan ☁️` |
| 23.6 | 32.74–35.02 | "Boleh buat bantal tidur, boleh buat bantal peluk." | tag `Bantal tidur + bantal peluk 🛏️` |
| 25.9 | 36.31–38.98 | "Alas belakang pun boleh juga ni, selesa." (kucing dekat kamera) | tag `Alas belakang, selesa 🪑` |
| 28.6 | 39.02–41.44 | CTA: "Korang tengok dekat bawah sekarang tau." | tag `Tengok beg kuning 👇` |
| 31.0 | 41.44–42.04 (slow-mo 0.5×, senyap) | dia pegang kucing | end card |

Dibuang: jeda 0.4s dalam hook, "Confirm anak buah pun happy" (ulang), "Comel macam ni, siapa dia tak happy" (ulang),
"Ok", jeda 0.6s selepas "kucing ke", "Ada comel macam ni" (ulang), senandung "tu taing taing taing", "Kan?" (filler),
jeda.

## Belum pasti

- **"Badan pun lembut, kepala pun lembut"**: Whisper dengar "Badan perlembut, kepala perlembut" (tiga kali).
  Maksudnya jelas "pun lembut"; label tulis `Lembut satu badan`.
- **"Bagi ada dekat anak buah"**: satu pass dengar "Bagi hadir ke anak buah".
- **"confirm"**: satu pass dengar "Pasti"; dua pass dengar "confirm".
- **"dia cakap kan"**: semakan preview dengar "dia jagat, kan?" (bunyi "cakap" perlahan).
- **"Besar, lebar macam ni"**: semakan preview dengar "nak lepak macam ni" / "sangat lebar"; transkripsi asal jelas
  "besar, lebar".
- **"Korang tengok dekat bawah sekarang tau"**: Whisper dengar "bawah" sebagai "boss" sekali; caption tulis "bawah".
- **Haiwan lain (domba, gajah, musang)**: dia sebut ada dalam koleksi, tapi tak ditunjuk dalam video. Caption sebut
  "ada kawan-kawan haiwan lain juga" tanpa janji stok.

## Render (HyperFrames)

```
cd comp && npm install && cd ..                      # hyperframes@0.8.181 (dipin dalam comp/package.json)
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
export HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1

python3 sfx.py sfx/                                                  # semua SFX + music.wav (teh petang) + tink, bloom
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

**Masa render:** di container ni (4 CPU, tiada GPU, render lain berjalan serentak), HyperFrames capture 32.2s
(966 frame) ambil lebih kurang 1m 30s–3m; keseluruhan pipeline preview ~3–4 minit.
