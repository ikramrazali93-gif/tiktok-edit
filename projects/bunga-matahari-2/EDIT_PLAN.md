# Bantal bunga matahari, video 2 (Poster vintaj 70an): edit plan, preview v1 (HyperFrames)

Source: IMG_3087, iPhone, 1080×1920 portrait, HEVC HDR (HLG), **35.9s**
Preview v1: **33.9s** (dipotong ~2s, dan disusun semula), 720×1280, 30fps, SDR, −11.5 LUFS
Final: **33.9s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), −11.5 LUFS, sudah render (HyperFrames)
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 2 daripada 3 untuk produk ni (batch 10): dua bantal/kusyen bunga matahari kuning dengan tengah coklat
bercorak petak (waffle), dua saiz (47cm & 37cm). Satu shot 35.9s di luar rumah (pokok, jalan tanah merah): dia
pegang bunga besar dan bunga kecil depan badan, kepala dia (tudung + niqab) di atas; 25–29s close-up bunga (kepala
naik keluar frame / tersorok di belakang bunga besar); 31.5–32.5 dia peluk dua-dua bunga; 34s dia lambai. Muka dia
ditutup niqab, jadi potongan dalam ayat tak nampak mulut tak sepadan.

**Sudut video ni:** **"Idea hadiah"**: untuk mak, kawan ofis, adik-beradik (ayat dia sendiri) + **cantik dalam
kereta** + **2 saiz 47cm & 37cm**. Video 1 (`bunga-matahari-1`) = "ceriakan sofa / ruang tamu, peluk sambil
tengok TV" dengan hook "Sofa korang nampak kosong?"; video ni elak sudut sofa / ruang tamu dan hook tu langsung.

**Hook:** "Bayangkan kalau korang bagi hadiah dekat mak korang, bantal bunga yang comel macam ni. Mesti mak korang
happy." Ayat pembuka asal "Tak sangka bantal yang cantik macam ni boleh buat orang tersenyum" dialih ke hujung
sebagai penutup sebelum CTA (siri ni dah banyak pembuka "Tak sangka … senyum"), jadi video terus buka dengan
gambaran hadiah.

Pipeline sama dengan siri HyperFrames: potongan, suara v2, SFX dan muzik latar soul/funk 70an (dijana, bukan lagu
berlesen) guna ffmpeg; lapisan grafik ialah komposisi **HyperFrames** (HTML + CSS + GSAP).

## Peraturan user

- **Tengah frame bersih:** kotak `KEEP_OUT` (x 160–920, y 480–1340 pada 1080×1920) tiada label, daisy, pelangi
  atau animasi. `place()` dalam komposisi beri kos besar kalau grafik masuk kotak ni. Jalur 70an di tepi kiri
  (x 8–38) dan pelangi peralihan (x 0–142) duduk di luar kotak tengah.
- **Label sikit & kecil:** 7 label untuk 33.9s (2 kad poster + 5 tag berjalur). 6 di jalur atas (langit / pokok
  atas kepala dia); tag "Jahitan tip-top" turun ke jalur bawah atas caption sebab kepala dia naik tinggi masa
  close-up bunga (28–29s).
- **Muka tak ditutup:** lihat bawah.
- **Peralihan:** tiada wipe skrin penuh. Tiga "turn" di tepi frame sahaja: pelangi separuh bulatan (krim, mustard,
  oren, karat, zaitun) yang "dilukis" keluar dari tepi kiri + reben tiga jalur yang meluncur sepanjang tepi atas
  (bawah progress bar).
- **Tiada harga:** ayat "Okey, tengok harga dia dekat beg ku ni" dibuang. Tiada label atau hashtag harga.
- **Tiada dakwaan kesihatan. Tiada jenama. Tiada label penghantaran** (tiada dalam footage).

## Gaya: "Poster vintaj 70an"

Poster retro 1970an: huruf groovy bulat, jalur mustard / oren terbakar / zaitun / krim, pelangi di tepi, tekstur
halftone pada tag, lencana sunburst, easing licin "groovy" (di luar tengah frame), goyang ikut rentak muzik (96 bpm).

| Warna / font | Nilai | Guna |
|---|---|---|
| Krim | `#FCF2DD` / `#F6E6C4` | badan kad poster, tag krim, pil caption |
| Mustard | `#F4BE45` / `#E9A421` | penanda perkataan aktif, tag mustard, sinar matahari, jalur |
| Oren terbakar / karat | `#DC6324` / `#B1401C` | kata kunci, bayang bertingkat, jalur, CTA |
| Zaitun | `#6F7428` | kicker, jalur pelangi |
| Coklat | `#4A2914` / `#6E4023` | teks, garis luar |
| Font tajuk | **Shrikhand** 400 (OFL, `comp/SHRIKHAND-OFL.txt`) | tajuk kad poster, end card, cover |
| Font caption/tag | **Rubik** 700/800/900 (OFL, `comp/RUBIK-OFL.txt`) | caption, tag, kicker, CTA |

- **Kad poster (2):** kertas krim dengan titik halftone, garis luar coklat, bayang bertingkat mustard → oren →
  karat, lencana sunburst (16 sinar mustard/oren berselang) yang berpusing perlahan dengan emoji di tengah, kicker
  zaitun huruf besar + tajuk Shrikhand coklat (kata penting oren). Masuk meluncur turun dengan sedikit lajak
  (`back.out(1.5)`), perkataan masuk satu-satu macam ombak, bergoyang perlahan ikut groove; 3 daisy 70an kecil
  berpusing di bucu kad.
- **Tag berjalur (5):** pil krim / mustard bergilir, halftone, garis luar coklat dan bayang oren / coklat,
  lencana matahari kecil (emoji di dalam) dan tiga jalur 70an di hujung. Masuk bergolek licin dari kiri
  (`power3.out`, tiada lantun), matahari berpusing, jalur naik satu-satu, terapung naik-turun ikut beat.
- **Caption:** pil krim dengan garis luar coklat dan bayang karat; Rubik 800 44px coklat; kata kunci oren; penanda
  mustard meluncur di bawah perkataan yang sedang disebut.
- **Progress:** bar berjalur tiga warna (mustard / oren / karat) dengan garis luar coklat, matahari kecil
  bergolek di depan. Tiga jalur nipis 70an di tepi kiri frame sepanjang video.
- **End card (kecil):** kad poster "*IDEA HADIAH · MAK · KAWAN · ADIK* / Bantal **Bunga**" dengan lencana 🌻 +
  pil krim `2 saiz · 47cm · 37cm` dan pil oren `Tekan beg kuning 🛒` (kilauan menyapu + denyut perlahan).
- **SFX:** bunyi baru `wah` (kord gitar wah-wah, kad poster + end card), `clav` (petik clavinet funky, tag),
  `swirl` (desir udara macam phaser, pelangi), `tom` (roto-tom tiga nada, turn), `vibe` (vibrafon dua nada, tag
  "senyum", CTA dan end card, perlahan supaya tak tutup suara). Muzik latar baru: soul/funk 70an, 96 bpm, D dorian
  (Dm9 | G9 ×2, Fmaj7 | Em7 | Dm9 | G9), kick, snare + ghost note, hat swing, piano elektrik, bass bulat
  bersinkop, "chk" gitar wah dari frasa kedua, kehangatan pita + sedikit bunyi piring hitam (`music.wav`),
  perlahan bawah suara (vol 0.24, duck 0.05).

## Muka tak ditutup

- Kotak kepala + tudung + niqab ditanda setiap 1s (0–35s) daripada frame proxy bergrid (`HEADS` dalam `edit.py`,
  `HEAD_PAD` 0.8s). Setiap grafik 44px bebas daripada semua kotak kepala dalam tempohnya.
- 28s: kepala dia tersorok di belakang bunga besar; kotak kecil di tempat kepala terjengah sebagai langkah
  selamat. 34s: tambah kotak tangan yang melambai.
- Tiada muka bercetak pada bantal (`FACES` kosong).
- End card guna footage 31.6–32.6 (dia peluk dua-dua bunga, kepala rendah sikit) supaya kad poster muat di jalur
  atas; dalam v0 (footage 33.3–34.3, kepala lebih tinggi) kad turun ke bawah dan bertindih dengan CTA.
- `check.py` (`sheet.jpg`): tiada label, caption atau end card atas muka dia, kotak tengah kosong, zon UI bersih.

## Susunan

| TL | Masa asal | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 5.05–7.45, 7.45–10.32 (zoom 1.06× dari 7.45) | ⭐ **HOOK**: "Bayangkan kalau korang bagi hadiah dekat mak korang, bantal bunga yang comel macam ni. Mesti mak korang happy." | kad `🌻 Hadiah untuk mak` (kicker *idea hadiah comel*) |
| 5.3 | 10.32–12.55, 12.55–17.12 (zoom 1.06×) | "Bagi dekat kawan ofis ke, bagi dekat adik-adik, kakak korang, adik korang ke. Mesti dia orang happy," | tag `🎁 Kawan ofis · adik-beradik` |
| 12.1 | 17.12–20.05 | "Letak dalam kereta pun cantik kan? Comel je." | tag `🚗 Cantik dalam kereta` |
| 15.0 | 20.05–22.18, 22.48–24.80 (zoom 1.06×) | turn + "Besar macam ni size 47cm, yang kecil sikit ni size 37cm." | kad `📏 2 saiz · 47 & 37cm` (kicker *besar & kecil*) |
| 19.5 | 24.85–28.10 | turn + "Lawa, lawa weh, comel gini." (close-up bunga) | – |
| 22.7 | 28.10–30.20, 30.20–31.45 (zoom 1.06×) | "Jahitan pun tip-top, material pun best." | tag `🧵 Jahitan tip-top` (jalur bawah) |
| 26.0 | 0.00–4.95 | turn + penutup: "Tak sangka bantal yang cantik macam ni boleh buat orang tersenyum." | tag `😊 Hadiah yang buat senyum` |
| 31.0 | 34.36–35.60 (zoom 1.06×) | CTA: "Tengok dekat bawah sekarang." | tag `🛒 Tengok beg kuning 👇` |
| 32.2 | 31.60–32.60 (slow-mo 0.6×, senyap) | dia peluk dua-dua bunga | end card |

Dibuang: jeda dalam "size 47cm, | yang kecil sikit ni" (22.18–22.48), ayat harga "Okey, tengok harga dia dekat beg
ku ni" (31.52–34.36; gambar 31.6–32.6 diguna semula tanpa suara bawah end card), hujung (35.6–35.9). Ayat pembuka
(0–5s) tak dibuang, cuma dialih ke hujung.

## Belum pasti

- **"hadiah"** dalam hook: Whisper dengar "bagi hari dekat mak" (transkripsi semula per bahagian: "hari" /
  "hari-hari"). Konteks (bagi … dekat mak, lepas tu "bagi dekat kawan ofis") jelas "hadiah". Caption tulis
  "hadiah"; label `Hadiah untuk mak`.
- **"kereta"**: transkripsi penuh dengar "letak dalam rata"; per bahagian dengar "kereta". Caption tulis "kereta".
- **"Jahitan"**: transkripsi penuh dengar "Macam hitam pun tip top"; per bahagian dengar "Jahitan". Caption tulis
  "Jahitan pun tip-top".
- **"Lawa, lawa weh, comel gini"**: transkripsi penuh dengar "comel macam ni"; transkripsi semula dengan konteks
  (sumber) dan preview dengar "comel gini" / "comel kini". Caption tulis "comel gini". (Satu transkripsi semula
  tanpa konteks berhalusinasi ayat lain.)
- **"kereta"** dalam preview: Whisper dengar "rita" (sebutan laju "k'reta"); "Letak" kadang didengar "ke? Tak"
  tapi suku kata "Le" ada.
- **"best"** dalam "material pun best": transkripsi penuh "best"; preview kadang "bagus" / "bad". Potongan di 31.45
  jatuh pada senyap (−46 dB), jadi tak terpotong.

Semakan preview (Whisper semula per bahagian): semua perkataan ada dan tak terpotong, termasuk permulaan hook
("Bayangkan" mula 0.00), sambungan "happy, | Letak", "Jahitan pun tip-top", penutup "… boleh buat orang
tersenyum" dan CTA "Tengok dekat bawah sekarang". Whisper dengar end card senyap sebagai "Terima kasih kerana
menonton" / "Sampai jumpa…" (halusinasi biasa atas muzik). Loudness preview: −11.5 LUFS.

## Render (HyperFrames)

```
cd comp && npm install && cd ..                      # hyperframes@0.8.181 (dipin dalam comp/package.json)
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
export HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1

python3 sfx.py sfx/                                                  # semua SFX + music.wav (soul 70an) + wah, clav, swirl, tom, vibe
python3 edit.py proxy.mp4 transcript.json sfx/ out/                  # preview: out/preview.mp4 (720x1280)
python3 edit.py master1080.mp4 transcript.json sfx/ final/ --final   # final:   final/final.mp4 (1080x1920)
python3 edit.py proxy.mp4 transcript.json sfx/ out/ --graphics-only  # ubah grafik sahaja, guna semula out/base.mp4
python3 check.py out/ sheet.jpg                                      # check sheet: zon UI + kotak kepala + kotak tengah

cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap   # cover -> snap/*.png -> ../cover.jpg
```

Master/proxy dibina dengan rantai tone-map HLG:
`zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30`
(master crf 12, proxy 720×1280). Cover: `cover/frame.jpg` = frame master 23.4s.

Kata-kata caption datang daripada transkripsi + `FIX` / `OVERRIDE` dalam `edit.py` (disemak dengan transkripsi
semula per bahagian + envelope bunyi 50ms). `BREAK_BEFORE` tetapkan di mana caption pecah baris.

**Masa render:** di container ni (tiada GPU), HyperFrames capture 33.9s (1018 frame) ambil 1m 27s; keseluruhan
pipeline preview (klip + audio + HyperFrames + mux) 2m 26s.
