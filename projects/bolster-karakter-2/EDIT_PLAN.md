# Bolster karakter ungu & pink, video 2 (Candy pop gula-gula): edit plan, preview v1 (HyperFrames)

Source: IMG_3083, iPhone, 1080×1920 portrait, HEVC HDR (HLG), 29.97fps, **40.4s**
Preview v1: **30.0s** (dipotong ~10s), 720×1280, 30fps, SDR, −11.3 LUFS
Final: **30.0s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), −11.3 LUFS, sudah render (HyperFrames)
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 2 daripada 3 untuk produk ni (batch 10): dua bolster panjang bertema karakter, satu lilac dengan kepala
karakter bertudung hitam, satu pink dengan kepala karakter bertudung arnab. Satu shot 40.4s di luar, tepi jalan:
dia jalan ke kamera (0–2s), lepas tu pegang dua-dua bolster depan badan; close-up 24–29s. Muka dia ditutup niqab,
jadi potongan dalam ayat tak nampak mulut tak sepadan.

**Nama karakter / jenama:** kedua-dua karakter mirip karakter berlesen terkenal. Nama mereka **tidak** ditulis di
mana-mana (label, caption, end card, cover, CAPTION.md, hashtag); semua teks sebut "bolster comel", "karakter
comel", "ungu & pink". Kain bolster ada nama bersulam yang nampak dalam footage asal (itu rakaman dia, bukan teks
kita); cover hanya ambil bahagian atas frame supaya nama tu tak kelihatan.

**Sudut video ni:** **hadiah senyum untuk budak-budak yang kita sayang**: bukan anak sendiri je, tapi anak buah
dan anak murid (dia sendiri cakap "tak ada anak lagi, beli untuk anak buah, anak murid"). Video 1 = hadiah birthday
anak sendiri, pilih ungu/pink. Video 3 patut ambil sudut lain lagi (contoh: teman tidur panjang, hiasan bilik remaja,
set adik-beradik, untuk diri sendiri).

Pipeline sama dengan siri HyperFrames: potongan, suara v2, SFX dan muzik latar "kedai gula-gula" (dijana, bukan
lagu berlesen) guna ffmpeg; lapisan grafik ialah komposisi **HyperFrames** (HTML + CSS + GSAP).

## Peraturan user

- **Tengah frame bersih:** kotak `KEEP_OUT` (x 160–920, y 480–1340 pada 1080×1920) tiada label, sprinkle atau
  animasi. `place()` dalam komposisi beri kos besar kalau grafik masuk kotak ni. Tag jelly-bean yang jatuh ke jalur
  bawah (bila kepala dia penuhkan jalur atas, close-up 22–27s) boleh sentuh 24px paling bawah kotak (badan bolster).
- **Label sikit & kecil:** 7 label untuk 30s (2 kad lollipop + 5 tag jelly-bean), kebanyakannya di jalur atas
  (langit/pokok atas kepala dia); tag `2 saiz` turun ke jalur bawah atas caption masa close-up.
- **Muka tak ditutup:** lihat bawah.
- **Peralihan:** tiada wipe skrin penuh. Dua "candy turn" di tepi frame sahaja: dua batang candy-cane meluncur
  turun di jidar kiri (x < 160) + sprinkle gula jatuh di situ.
- **Tiada harga:** ayat "Harga pula tengah promo, tak mahal pun, jimat-jimat je harga ni" dibuang. Tiada label
  harga.
- **Tiada dakwaan kesihatan.**

## Gaya: "Candy pop gula-gula"

Kedai gula-gula: lollipop berpusar, tag gula-gula jelly bean, jalur candy-cane di tepi, sprinkle gula, warna
bubblegum pink / lilac / mint, easing "squishy pop" yang melantun (di luar tengah frame).

| Warna / font | Nilai | Guna |
|---|---|---|
| Berry | `#6A1F55` / `#8E2D72` | outline, huruf caption, bayang |
| Bubblegum | `#FF6FB5` / `#FF9FCF` / `#FFD3EA` | kad lollipop, jalur candy-cane, perkataan aktif (`#FF3E9A`), CTA |
| Lilac | `#B99CFF` / `#9A78F2` | hujung kad, tag lilac, end card |
| Mint | `#7FE3C9` / `#36C4A2` | tag mint, kata kunci caption (`#139C80`), pil end card |
| Gula / lemon | `#FFFDF7` / `#FFE27A` | rim gula, kata penting dalam kad |
| Font tajuk | **Sniglet** 800 (OFL, `comp/SNIGLET-OFL.txt`) | tajuk kad, end card |
| Font caption/tag | **Baloo 2** 700/800 (OFL, `comp/BALOO2-OFL.txt`) | caption, tag, kicker |

- **Kad lollipop (2):** kapsul pink-ke-lilac dengan rim gula putih + outline berry, kilauan di atas, lencana
  lollipop berpusar dengan emoji, kicker putih + tajuk Sniglet (kata penting kuning lemon). Masuk "squish" (jatuh
  penyek lalu melantun, `elastic.out`), lencana berpusing macam lollipop dipusing, perkataan melompat satu-satu,
  sprinkle gula meletup di sisi kad; keluar dipicit mengecil.
- **Tag jelly-bean (5):** kapsul gula-gula berkilat (mint / pink / lilac bergilir), outline berry, lencana gula-gula
  bulat dengan emoji, huruf Baloo 40px; masuk macam gummy (`elastic.out`), bergoyang perlahan, keluar penyek.
- **Caption:** pil putih dengan rim jalur candy-cane pink-putih; huruf berry Baloo 44px; kata kunci mint-teal;
  perkataan yang sedang disebut jadi bubblegum dengan gula-gula bulat kecil melantun di atasnya.
- **Progress:** bar jalur candy-cane nipis di atas, lollipop kecil bergerak di depan.
- **End card (kecil):** papan kedai gula-gula dengan kanopi berjalur: "*ungu & pink · teman peluk* / Bolster
  **Comel**" + pil mint `2 saiz · 80cm · 60cm` dan pil pink `Tekan beg kuning 🛒`.
- **SFX:** bunyi baru `candy` (dua "plink" berkilat, hook & end card), `squish` ("bwomp" getah untuk kad), `gummy`
  ("boing" gummy untuk tag), `sprinkle` (rattle shaker untuk candy turn) + `twinkle`. Muzik latar baru: kedai
  gula-gula 4/4, 112 bpm, C major (C–Am–F–G), petikan marimba, bass bulat, shaker, melodi glockenspiel asal
  (`music.wav`), perlahan bawah suara (duck 0.06).

## Muka tak ditutup

- Kotak kepala + hijab + niqab ditanda setiap 1s (0–40s) daripada frame proxy bergrid (`HEADS` dalam `edit.py`,
  `HEAD_PAD` 0.8s). Setiap grafik 44px bebas daripada semua kotak kepala dalam tempohnya.
- Muka dua karakter ditanda (`FACES`) sebagai kos lembut: label cuba elak, tapi muka dia tetap keutamaan.
- End card guna detik "kan" yang dibuang (22.1–23.0, slow-mo 0.5×) sebab kepala dia lebih rendah di situ, jadi papan
  kedai muat di langit atas kepala (hujung klip asal 38.9–40.3 terlalu dekat, papan terpaksa turun dan bertindih).
- `check.py` (`check.jpg`): tiada label, caption atau end card atas muka dia, kotak tengah kosong, zon UI bersih.

## Susunan

| TL | Masa asal | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 0.42–5.12 (zoom 1.45× → 1.15× → 1.0×) | ⭐ **HOOK** (ayat pembuka dia, jalan ke kamera): "Tak sangka bantal ni boleh buat orang senyum tau." | kad `😆 Tak sangka!` (kicker *bantal pun buat senyum*) |
| 4.7 | 5.18–10.22 (zoom 1.06× dari 8.36) | "Anak korang mesti tersenyum gembira lah kalau dapat bantal yang comel macam ni." | tag `😁 Senyum sampai telinga` |
| 9.7 | 10.55–12.75 | "Tambah-tambah dia pun pulak minat macam ni." | tag `💜 Minat karakter comel?` |
| 11.9 | 13.46–18.02 (zoom 1.06× dari 16.30) | candy turn + "Belilah buat apa tu, hadiah ke, anak buah ke, anak sendiri ke." | kad `🎁 Buat hadiah!` (kicker *anak sendiri · anak buah*) |
| 16.5 | 18.08–20.82, 21.16–22.10 (zoom 1.06×) | "Tak ada anak lagi, beli dah untuk anak buah pula, anak murid ke." | tag `📚 Anak buah · anak murid` |
| 20.2 | 23.02–24.36, 24.54–25.20 (zoom 1.06×) | "Comel sangat-sangat, lembut macam ni." | – |
| 22.2 | 25.20–27.10, 27.58–30.10 | candy turn + "Ni yang size 80cm, yang sebelah ni size 60cm." | tag `📏 2 saiz · 80cm · 60cm` |
| 26.6 | 32.45–34.08 | "Fluffy, gebu-gebas!" | tag `☁️ Fluffy, gebu!` |
| 28.2 | 22.10–23.00 (slow-mo 0.5×, senyap) | dua-dua bolster depan, dia pegang | end card |

Dibuang: permulaan (0–0.42), "ampun/hampir" (12.75–13.45, tak jelas), jeda dalam "pula, | anak murid"
(20.82–21.16), "kan" panjang (22.10–23.00, audio), jeda + "ha" dalam "sangat-sangat | lembut" (24.36–24.54), jeda
selepas "80cm" (27.10–27.58), nyanyi "tan tan tan" (30.1–32.4), ayat harga "Harga pula tengah promo, tak mahal pun,
jimat-jimat je harga ni" (34.1–39.2), hujung. Dia tak sebut "beg kuning", jadi CTA cuma di end card.

## Belum pasti

- **"bantal"**: Whisper tulis "bantai" (dua kali); konteks jelas "bantal". Caption tulis "bantal".
- **"Fluffy, gebu-gebas!"**: Whisper dengar "Fluffy ke buka bas". Caption tulis "Fluffy, gebu-gebas!" (agak pasti
  "gebu", "gebas" kurang pasti); label cuma `Fluffy, gebu!`.
- **"Ni yang size 80cm"**: Whisper dengar "Anak ni yang size"; bunyi pertama pendek ("ha"/"ya"), tak dimasukkan
  dalam caption.
- **"dia pun pulak minat"**: mungkin "budak pun pulak minat". Caption tulis "dia pun pulak".
- **"Belilah buat apa tu hadiah ke"**: "apa tu" kurang jelas (mungkin "apa-apa"). Caption ikut Whisper.
- **"ampun/hampir"** selepas "minat macam ni": bahagian yang dibuang; tak jelas apa yang dia sebut.

Semakan preview (Whisper semula per bahagian, dengan konteks): semua perkataan ada dan tak terpotong, termasuk
permulaan hook ("Tak sangka..."), "Belilah", "Tak ada anak lagi", "Comel sangat-sangat", "ni yang size 80cm" dan
"Fluffy". Potongan di 32.45 jatuh tepat pada senyap (−39 dB) selepas nyanyian; Whisper dengar bahagian nyanyian tu
sebagai "Terima kasih kerana menonton" (halusinasi biasa atas muzik/nyanyian), jadi tiada perkataan dibuang di situ.

## Render (HyperFrames)

```
cd comp && npm install && cd ..                      # hyperframes@0.8.181 (dipin dalam comp/package.json)
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
export HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1

python3 sfx.py sfx/                                                  # semua SFX + music.wav (kedai gula-gula) + candy, gummy, squish, sprinkle
python3 edit.py proxy.mp4 transcript.json sfx/ out/                  # preview: out/preview.mp4 (720x1280)
python3 edit.py master1080.mp4 transcript.json sfx/ final/ --final   # final:   final/final.mp4 (1080x1920)
python3 edit.py proxy.mp4 transcript.json sfx/ out/ --graphics-only  # ubah grafik sahaja, guna semula out/base.mp4
python3 check.py out/ check.jpg                                      # check sheet: zon UI + kotak kepala + kotak tengah

cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap   # cover -> snap/*.png -> ../cover.jpg
```

Master/proxy dibina dengan rantai tone-map HLG:
`zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30`
(master crf 12, proxy 720×1280). Cover: `cover/frame.jpg` = frame master 36.5s.

Kata-kata caption datang daripada transkripsi + `FIX` / `OVERRIDE` dalam `edit.py` (disemak dengan transkripsi
semula per bahagian + envelope bunyi 50ms). `BREAK_BEFORE` tetapkan di mana caption pecah baris.

**Masa render:** di container ni (4 CPU, tiada GPU, render lain berjalan serentak), HyperFrames capture 30.0s
(901 frame) ambil 1m 14s; keseluruhan pipeline preview (klip + audio + HyperFrames + mux) 1m 45s. Render pertama
(sebelum end card dialih) ambil 3m 28s sebab render lain berjalan serentak.
