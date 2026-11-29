# Bolster karakter ungu & pink, video 3 (Konsert lightstick): edit plan, preview v1 (HyperFrames)

Source: IMG_3084, iPhone, 1080×1920 portrait, HEVC HDR (HLG), 29.97fps, **46.0s**
Preview v1: **31.0s** (dipotong ~15s), 720×1280, 30fps, SDR, −11.5 LUFS
Final: **31.1s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), −11.5 LUFS, sudah render (HyperFrames)
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 3 daripada 3 untuk produk ni (batch 10): dua bolster panjang bertema karakter, satu lilac dengan kepala
karakter bertudung hitam, satu pink dengan kepala karakter bertudung arnab. Satu shot 46.0s di bawah anjung: buka
dengan close-up dua kepala karakter (0–4s), kamera undur, lepas tu dia pegang dua-dua bolster depan badan dengan
kepala dia di tengah/atas; dari 36s dia angkat tangan (ibu jari / tunjuk). Muka dia ditutup niqab, jadi potongan
dalam ayat tak nampak mulut tak sepadan.

**Nama karakter / jenama:** kedua-dua karakter mirip karakter berlesen terkenal. Nama mereka **tidak** ditulis di
mana-mana (label, caption, end card, cover, CAPTION.md, hashtag); semua teks sebut "bolster", "karakter comel",
"ungu & pink". Kain bolster ada nama bersulam yang nampak dalam footage asal (itu rakaman dia, bukan teks kita);
cover hanya ambil bahagian atas frame (y 0–1477) supaya nama tu tak kelihatan.

**Sudut video ni:** **"Bukan anak-anak je, mama pun nak peluk"** + **panduan saiz ikut umur** (60cm untuk bawah
5 tahun, 80cm untuk anak darjah 1–2 ke atas). Video 1 = hadiah birthday anak, pilih ungu/pink. Video 2 = hadiah
senyum untuk anak / anak buah / anak murid. Video ni elak sudut hadiah langsung.

Pipeline sama dengan siri HyperFrames: potongan, suara v2, SFX dan muzik latar "konsert" (dijana, bukan lagu
berlesen) guna ffmpeg; lapisan grafik ialah komposisi **HyperFrames** (HTML + CSS + GSAP).

## Peraturan user

- **Tengah frame bersih:** kotak `KEEP_OUT` (x 160–920, y 480–1340 pada 1080×1920) tiada label, confetti atau
  animasi. `place()` dalam komposisi beri kos besar kalau grafik masuk kotak ni. (Dalam preview ni semua 7 label
  muat di jalur atas, tiada yang perlu turun ke jalur bawah.)
- **Label sikit & kecil:** 7 label untuk 31s (2 kad fan-banner + 5 tag lightstick), semua di jalur atas (bumbung
  anjung / langit atas kepala dia).
- **Muka tak ditutup:** lihat bawah.
- **Peralihan:** tiada wipe skrin penuh. Dua "stage turn" di tepi frame sahaja: kilatan lampu pentas menyapu
  sepanjang tepi atas (bawah progress bar) + confetti/bintang kecil jatuh di jidar kiri (x 60–150).
- **Tiada harga:** ayat "Harga tengah promo, jimat-jimat-jimat" dibuang. Tiada label atau hashtag harga.
- **Tiada dakwaan kesihatan.**

## Gaya: "Konsert lightstick"

Konsert K-pop: lightstick bercahaya, kad banner peminat, confetti kecil di tepi sahaja, lampu pentas bergradien,
warna lilac / pink / hitam, easing melantun ceria (di luar tengah frame), denyut cahaya ikut rentak muzik (118 bpm).

| Warna / font | Nilai | Guna |
|---|---|---|
| Hitam pentas | `#140A1F` / `#2A1240` / `#3A1A5A` | badan kad, tag, pil caption |
| Lilac | `#B69CFF` / `#8F6BFF` / `#D9CCFF` | rim neon, tag lilac, kata kunci caption, progress |
| Pink | `#FF5FB0` / `#FF9FD2` / `#FF2E93` | rim neon, glow, perkataan aktif, CTA |
| Font tajuk | **Bungee** 400 (OFL, `comp/BUNGEE-OFL.txt`) | tajuk kad, end card |
| Font caption/tag | **Poppins** 600/700/800 (OFL, `comp/POPPINS-OFL.txt`) | caption, tag, kicker |

- **Kad fan-banner (2):** kaca pentas gelap dengan rim neon lilac-ke-pink dan glow pink, lencana orb lightstick
  dengan emoji, kicker pink huruf besar + tajuk Bungee putih bercahaya (kata penting pink). Masuk naik dari bawah
  dan melantun (`bounce.out`), orb pop, perkataan jatuh satu-satu ikut rentak, sinar cahaya menyapu kad; halo
  berdenyut ikut beat; bintang kecil berkelip di bucu kad.
- **Tag lightstick (5):** orb bercahaya (emoji di dalam) + "pemegang" berbentuk pil dengan gradien lampu pentas,
  rim pink / lilac bergilir; masuk berayun macam lightstick dilambai (`elastic.out` dari −16°), bergoyang ikut
  beat, keluar berayun turun.
- **Caption:** pil gelap lut sinar dengan rim lilac nipis; huruf putih Poppins 800 44px; kata kunci lilac;
  perkataan yang sedang disebut menyala pink dengan glow + orb kecil di atasnya.
- **Progress:** bar gradien lilac-ke-pink nipis di atas, lightstick mini bergoyang bergerak di depan.
- **End card (kecil):** kad fan-banner "*ANAK & MAMA · UNGU & PINK* / BOLSTER **PELUK**" + pil gelap
  `2 saiz · 60cm · 80cm` dan pil gradien `Tekan beg kuning 🛒` yang berdenyut.
- **SFX:** bunyi baru `cheer` (sorakan penonton, hook / stage turn / end card), `glow` (chord synth + sweep, kad),
  `clap` (tepukan, stage turn), `wave` (whoosh + ping, tag) + `twinkle` (tag "Lembut" dan CTA, perlahan supaya tak
  tutup suara). Muzik latar baru: konsert 4/4, 118 bpm, A minor (Am–F–C–G), kick, clap, hat, pad synth, bass,
  arpeggio 16th dari frasa kedua (`music.wav`), perlahan bawah suara (vol 0.26, duck 0.055).

## Muka tak ditutup

- Kotak kepala + hijab + niqab ditanda setiap 1s (0–45s) daripada frame proxy bergrid (`HEADS` dalam `edit.py`,
  `HEAD_PAD` 0.8s). Setiap grafik 44px bebas daripada semua kotak kepala dalam tempohnya.
- 0–4s (hook): kepala dia tersorok di belakang kepala karakter; kotak kecil di tepi kiri sebagai langkah selamat.
- Muka dua karakter ditanda (`FACES`) sebagai kos lembut: label cuba elak, tapi muka dia tetap keutamaan.
- `check.py` (`sheet.jpg`): tiada label, caption atau end card atas muka dia, kotak tengah kosong, zon UI bersih
  (semua 24 caption + 7 label + end card "clear").

## Susunan

| TL | Masa asal | Ayat | Grafik |
|---|---|---|---|
| 0.0 | audio 31.19–32.90 + 33.02–35.64; video 0.25–4.58 | ⭐ **HOOK** (J-cut atas close-up dua kepala karakter): "Bukan anak-anak aje, best peluk ni. Mama pun rasa nak peluk juga bantal macam ni." | kad `🤗 MAMA PUN / NAK PELUK!` (kicker *bukan anak-anak je*) |
| 4.3 | 5.22–9.58 (zoom 1.06× dari 7.40) | "Ada-ada ke belum anak korang punya ni, bantal peluk gini-gini, comel-comel macam ni." | – |
| 8.7 | 9.60–13.16 (zoom 1.06× dari 11.32) | "Kalau minat pink, ambil yang ni. Kalau minat purple, ambil yang ni." | tag `🎀 Pink · Purple` |
| 12.3 | 13.18–14.42, 14.68–17.98 | stage turn + "Dia ada macam size tau. Yang ni size 80cm, yang ni size 60cm." | kad `📏 2 SAIZ · 80 & 60CM` (kicker *pilih ikut umur*) |
| 16.8 | 18.28–21.60, 22.12–24.84 (zoom 1.06×) | "Ikut umur anak korang. Kalau anak korang masih kecil lagi, 5 tahun ke bawah boleh ambil yang kecil ni 60cm." | tag `🧸 Bawah 5 tahun: 60cm` |
| 22.8 | 25.04–26.96, 27.42–29.72 | stage turn + "Kalau anak korang darjah satu, darjah dua, ambil yang ni 80cm." | tag `🎒 Anak lebih besar: 80cm` |
| 27.1 | 29.94–30.88 (zoom 1.06×) | "Lembut macam ni." | tag `☁️ Lembut dipeluk` |
| 28.0 | 44.29–45.34 | CTA: "Tengok dekat bawah sekarang." | tag `🛒 Tengok beg kuning 👇` |
| 29.0 | 38.60–39.80 (slow-mo 0.6×, senyap) | dia peluk dua-dua bolster, ibu jari ke atas | end card |

Dibuang: pembuka "Stop scroll, tengok ni, muka ni yang kiut-kiut, comel-comel ni" (0–5.2; siri ni dah ada dua hook
"Stop scroll": kucing-bambam-3, kucing-tidur-3), jeda dalam "size tau. | Yang ni" (14.42–14.68), jeda/bunyi dalam
"masih kecil lagi, | 5 tahun" (21.60–22.12), jeda dalam "darjah satu, | darjah dua" (26.96–27.42), "Eh," sebelum
"lembut" (29.5–29.9), bunyi pendek selepas "ni." (30.9–31.1), ayat umum "Okey korang, belikan untuk anak korang,
mesti anak best, happy, excited lah" (35.7–41.5), ayat harga "Harga tengah promo, jimat-jimat-jimat" (41.9–44.2),
hujung.

## Belum pasti

- **"darjah satu / darjah dua"**: Whisper dengar "dah je satu / dah je dua" (preview: "dah aja satu, ada aja dua").
  Konteks (umur anak, selepas "5 tahun ke bawah") jelas "darjah". Caption tulis "darjah"; label cuma
  `Anak lebih besar: 80cm`, tak sebut darjah.
- **"rasa"** dalam "Mama pun rasa nak peluk": transkripsi pertama dengar "haus"; transkripsi semula per bahagian
  dengar "rasa". Caption tulis "rasa".
- **"aje"** dalam hook: transkripsi pertama "saja", semua transkripsi semula (sumber & preview) "aje". Caption "aje".
- **"Ada-ada ke belum"**: transkripsi penuh dengar "Ada-ada" (keyakinan rendah); semula per bahagian "Ada ke belum" /
  "Adakah belum". Caption ikut transkripsi penuh.
- **"Dia ada macam size tau"**: mungkin "Dia ada macam-macam size tau" (preview dengar "Ada macam-macam size").
  Caption tulis "macam size".
- **"comel-comel macam ni"**: transkripsi penuh yakin "comel-comel" (0.99); semula per bahagian kadang dengar bunyi
  lain. Caption tulis "comel-comel".
- **"Tengok dekat bawah"**: dalam sumber (dengan konteks) Whisper dengar "Tengok"; dalam preview kadang "tengah".
  Potongan di 44.29 jatuh tepat pada senyap (−41 dB) sebelum letupan "T", jadi bunyi tak terpotong; ia sebutan dia.
- **Potongan "kecil lagi, | 5 tahun" (21.60 → 22.12):** ada bunyi pendek tak jelas (−21 dB) di 21.8–22.1 yang
  dibuang; preview dengar "lagi, 5 tahun ke bawah" lengkap.

Semakan preview (Whisper semula penuh + per bahagian): semua perkataan ada dan tak terpotong, termasuk permulaan
hook ("Bukan anak-anak aje" mula 0.00), sambungan "lagi | 5 tahun", "Lembut macam ni" dan CTA "Tengok dekat bawah
sekarang". Whisper dengar end card senyap sebagai "Terima kasih kerana menonton" (halusinasi biasa atas muzik).

## Render (HyperFrames)

```
cd comp && npm install && cd ..                      # hyperframes@0.8.181 (dipin dalam comp/package.json)
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
export HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1

python3 sfx.py sfx/                                                  # semua SFX + music.wav (konsert) + cheer, glow, clap, wave
python3 edit.py proxy.mp4 transcript.json sfx/ out/                  # preview: out/preview.mp4 (720x1280)
python3 edit.py master1080.mp4 transcript.json sfx/ final/ --final   # final:   final/final.mp4 (1080x1920)
python3 edit.py proxy.mp4 transcript.json sfx/ out/ --graphics-only  # ubah grafik sahaja, guna semula out/base.mp4
python3 check.py out/ sheet.jpg                                      # check sheet: zon UI + kotak kepala + kotak tengah

cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap   # cover -> snap/*.png -> ../cover.jpg
```

Master/proxy dibina dengan rantai tone-map HLG:
`zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30`
(master crf 12, proxy 720×1280). Cover: `cover/frame.jpg` = frame master 38.7s.

Kata-kata caption datang daripada transkripsi + `FIX` / `OVERRIDE` dalam `edit.py` (disemak dengan transkripsi
semula per bahagian + envelope bunyi 50ms). `BREAK_BEFORE` tetapkan di mana caption pecah baris.

**Masa render:** di container ni (4 CPU, tiada GPU), HyperFrames capture 31.0s (932 frame) ambil 1m 9s; keseluruhan
pipeline preview (klip + audio + HyperFrames + mux) 1m 38s.
