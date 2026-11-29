# Kucing Bambam, video 5/5 (Retro TV / VHS): edit plan, preview v1 (HyperFrames)

Source: IMG_3075, iPhone, 1080×1920 portrait, HEVC HDR (HLG), 29.97fps, **26.8s**
Preview v1: **18.6s** (dipotong ~8.2s), 720×1280, 30fps, SDR, −11.3 LUFS
Final: **18.6s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), −11.3 LUFS, sudah render (HyperFrames)
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 5 daripada 5 untuk produk yang sama: bantal peluk kucing putih berdiri panjang (tompok oren & coklat), "kucing
bambam" (sama dengan `../kucing-bambam-1` hingga `-4` dan `../bantal-kucing-bambam`).

Video ni satu shot pegang tangan di bawah anjung:
- **0–17s:** dia pegang kucing di depan badan (pakai hoodie karakter; nama karakter tak disebut di mana-mana).
- **17–21s:** dia tolak kucing dekat ke lensa.
- **21–26.8s:** kucing dipeluk semula, dia tunjuk ke bawah.

Muka dia ditutup niqab, jadi J-cut tak nampak mulut tak sepadan. Lebih kurang separuh video ni cakap pasal harga;
semua dipotong.

Pipeline sama dengan siri HyperFrames (template `../kucing-bambam-4`). Potongan, suara v2, SFX dan muzik latar
perlahan dibuat dengan ffmpeg. Lapisan grafik ialah komposisi **HyperFrames** (HTML + CSS + GSAP) dengan rupa baru.

## Peraturan user

- **Muka tak ditutup:**
  - Kotak kepala + hijab + niqab ditanda setiap 1s (`HEADS` dalam `edit.py`, `HEAD_PAD` 0.8s).
  - Semua grafik dijarakkan 44px daripada setiap kotak kepala dalam tempohnya.
  - Muka kucing masa dia tolak ke lensa (`FACES`, 18–21s asal) juga dielak.
  - REC + timecode dan garis progress **disorokkan** (fade) bila kepala dia lalu di kawasan tu
    (`rec_hidden()` dalam `edit.py`).
- **Tengah bersih:**
  - Dalam kotak `KEEP_OUT` (x 160–920, y 480–1340 pada 1080×1920) tiada label, ikon atau animasi.
  - Pengecualian: tag skrin boleh guna 60px dan sign OSD 50px paling bawah kotak tu, betul-betul atas caption.
  - End card (2.5s terakhir) dibenarkan guna 330px paling bawah kotak tu. Ia duduk atas badan kucing, jauh dari
    muka dia.
- **Label sikit:** 5 label untuk 18.6s (2 tag skrin CRT + 3 sign OSD kecil), semua pendek, + 2 badge "CH" kecil
  masa tukar bahagian.
- **Peralihan:** tiada wipe skrin penuh. "Tukar channel" cuma di jidar kiri: 7 bar noise berwarna + "CH 02" /
  "CH 03" hijau VT323, sekejap (~0.3s).
- **Tiada harga:** ayat harga dipotong habis (lihat "Dibuang"). Video senyap dari bahagian tu dipakai di bawah end
  card tanpa suara.

## Gaya: "Retro TV / VHS"

| Warna / font | Nilai | Guna |
|---|---|---|
| Krim | `#F6EBD4` | bezel tag, bar caption, label kaset, teks atas skrin |
| Dakwat | `#1C2B2D` | garis, teks caption |
| Teal | `#1E6F73` / `#0E3B40` | skrin CRT, sign OSD, kata kunci caption |
| Oren | `#F28C28` / `#FFB347` | badge channel, perkataan aktif, kata kunci, progress, butang CTA |
| Merah | `#E63946` | titik REC, jalur VHS |
| Cyan / pink | `#3FD0D4` / `#FF4D6D` | RGB split pada teks label sahaja |

Font: **VT323** (OSD, timecode, CH) + **Fredoka** 600/700 (tag, caption, end card), semua OFL (`comp/*-OFL.txt`).

- **Tag skrin CRT (2):**
  - Bezel krim + badge bulat oren dengan nombor channel ("01", "02") + skrin teal bucu bulat dengan scanline.
  - Teks krim dengan RGB split merah/cyan sikit; kata kunci oren.
  - Masuk macam TV dihidupkan: garis nipis (scaleY 0.03) terus terbuka + kelip sekejap, kilauan lalu atas skrin;
    keluar "collapse" balik jadi garis. Easing laju (power3.out / steps), tiada lantunan.
- **Sign OSD (3):** kotak teal lut sinar bergaris krim, teks VT323 ditaip huruf demi huruf, simbol oren (▶ ★ 👇),
  keluar dengan berkelip.
- **REC chrome:** titik merah berkelip + "REC" + timecode berjalan (VT323) di bucu kanan atas dalam safe zone
  (x 685–915, y 195–243), hilang bila kepala dia lalu di situ, dan hilang masa end card.
- **Caption:** bar krim. Perkataan yang disebut jadi oren dengan RGB split; kata kunci teal.
- **Progress:** garis "tape counter" krim dengan isian oren dan ▶ merah di hujung.
- **End card:**
  - Label kaset: jalur VHS + dua reel, "Kucing Bambam" + "teman me-time atas katil 📺" (VT323).
  - Tiga chip: ± 70–75 cm / gebu / fluffy.
  - Pil oren `Tekan beg kuning 🛒`.
- **SFX:**
  - Bunyi baru `crt` (dentum rendah + desing naik + static, macam TV dihidupkan) untuk tag skrin, `chan` (klik dail
    + static pita pendek) untuk tukar channel, `osd` (satu bip segi empat) untuk sign.
  - Muzik latar dijana sendiri (`music.wav`, lo-fi retro 92 bpm, 24s, kord saw dilembutkan + wow pita + hiss,
    bukan lagu berlesen), perlahan bawah suara (0.30, duck 0.05).

## Susunan

| TL | Masa asal | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 13.66–16.02, 16.30–19.02 | ⭐ **HOOK** (senarai berirama dia sendiri, dialih ke depan): "Gebu macam ni, tinggi macam ni, lebar macam ni, fluffy macam ni." (punch-in 1.06 bahagian kedua, masa dia bawa kucing ke lensa) | tag skrin `01 Gebu • tinggi • fluffy` |
| 5.1 | 0.02–3.96 | "Tak sangka bantal segebu macam ni, besar macam ni." | sign `▶ Tak sangka segebu ni` |
| 9.0 | 10.92–13.42 | tukar channel `CH 02` + "Saiz dia 70 ataupun 75cm." (punch-in 1.04) | tag skrin `02 ± 70–75 cm` |
| 11.5 | 20.33–21.98 | tukar channel `CH 03` + "Gebu sangat-sangat korang." | sign `★ Gebu sangat-sangat` |
| 13.2 | 22.52–24.47, 25.36–26.30 | CTA: "Cepat-cepat tengok dekat bawah. Check out satu." (punch-in 1.05 bahagian kedua) | sign `👇 Tengok beg kuning` |
| 16.1 | 4.10–6.60 (senyap) | dia pegang kucing, tunjuk | end card kaset |

Dibuang:

| Masa asal | Apa | Sebab |
|---|---|---|
| 3.96–9.64 | **Ayat harga:** "tapi harga dia semurah ini. Korang tengok dekat bawah sekarang dapat harga berapa?" | Video senyap 4.10–6.60 dipakai di bawah end card. |
| 9.64–10.92 | "Ya Allah tahu ada saiz dia apa?" | Tak jelas, dan ulang ayat saiz |
| 13.42–13.66 | Jeda | — |
| 16.02–16.30 | Jeda dalam hook | — |
| 19.02–20.33 | "Tuh," + jeda | — |
| 21.98–22.52 | "Okey," | — |
| 24.47–25.36 | "okey?" / "Ah," + jeda | — |
| 26.30–26.82 | Ekor senyap | — |

## Belum pasti

- **"Saiz dia" (11.0s):** Whisper dengar "side dia" / "sider" / "Saya dia", dan semakan preview dengar "Sebab dia".
  Transkrip penuh ada "tahu ada side dia apa, side dia 70…", jadi "saiz" (sebutan "sais") paling munasabah. Potongan
  asal bermula 10.98 dan semakan preview dengar "Kali dia"; ia dianjak ke 10.92 (envelope: senyap −48 dB pada
  10.90, perkataan bermula ~11.00) supaya bunyi "S" tak terpotong.
- **"lebar" (16.3s):** Whisper dengar "lebak". Caption tulis "lebar".
- **"bantal" (1.0s):** Whisper dengar "bantai". Caption tulis "bantal".
- **"korang" (21.3s):** Whisper dengar "kurang" (sebutan cepat). Caption tulis "korang".
- **"Check out satu" (25.4s):** potongan sendiri dengar "Check out Zata"; semakan lain dengar "cek up satu" /
  "cakap satu". Envelope tunjuk perkataan bermula selepas jeda pada 25.35, jadi tiada yang terpotong. Caption tulis
  "Check out satu".
- **"dekat bawah" (23.7s):** semakan preview dengar "link di bawah"; potongan sumber dengar "tengok di bawah" /
  "tengok dekat bawah". Caption tulis "tengok dekat bawah".

## Render (HyperFrames)

```
cd comp && npm install && cd ..                      # hyperframes@0.8.181 (dipin dalam comp/package.json)
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
export HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1

python3 sfx.py sfx/                                                  # semua SFX + music.wav (+ crt, chan, osd)
python3 edit.py proxy.mp4 transcript.json sfx/ out/                  # preview: out/preview.mp4 (720x1280)
python3 edit.py master1080.mp4 transcript.json sfx/ final/ --final   # final:   final/final.mp4 (1080x1920)
python3 edit.py proxy.mp4 transcript.json sfx/ out/ --graphics-only  # ubah grafik sahaja, guna semula out/base.mp4
python3 check.py out/ check.jpg                                      # check sheet: zon UI + kotak kepala + kotak tengah

cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap   # cover -> snap/*.png -> ../cover.jpg
```

Master/proxy dibina dengan rantai tone-map HLG → SDR:
`zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30`
(master crf 12, proxy 720×1280). Cover guna frame master pada 5.3s (`cover/frame.jpg`).

**Suara:** sumber −23.6 LUFS, dinaikkan +12.1 dB ke sasaran −11.5 LUFS; preview diukur −11.3 LUFS.

**Masa render:** di container ni (4 CPU, tiada GPU), HyperFrames capture 18.6s (~557 frame) ambil 1m 8.5s;
keseluruhan pipeline preview 98s. Ubah grafik sahaja (`--graphics-only`) ~73s.

**Nota teknikal:**
- Semua tween GSAP `y` pada elemen yang diletak dengan `style.top` mesti guna offset relatif.
- Label diletak dengan `place()`, yang mengimbas safe zone untuk tempat paling dekat dengan kedudukan pilihan, dan
  mengelak kotak kepala + `KEEP_OUT` (dengan `koTrim` 60/50px untuk tag/sign, 330px untuk end card), muka kucing,
  label lain dan kotak REC.
- Tag skrin cuba 52px dulu (turun sampai 34px atau balut lebar 250–320px hanya kalau tiada tempat bersih); sign OSD
  50 → 38px. Dalam preview ni semua label duduk dalam jalur bawah, betul-betul atas caption.
- Kunci `OVERRIDE` dalam `edit.py` mesti sama dengan masa mula potongan dalam `BLOCKS` (contoh `10.92`).
