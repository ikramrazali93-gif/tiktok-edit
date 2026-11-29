# Beg Selimut Roti, teaser pendek ("Kedai roti bakar"): edit plan, preview v1 (HyperFrames)

Source: IMG_3085, iPhone, 1080×1920 portrait, HEVC HDR (HLG), **8.9s**
Preview v1: **8.7s**, 720×1280, 30fps, SDR, bahagian bercakap −11.1 LUFS (keseluruhan −13.4 LUFS, sebab 5s akhir
muzik sahaja)
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Produk sama dengan `../beg-selimut`: beg selimut 2 in 1 bentuk roti bakar (kuning + pink), yang dibuka jadi selimut.
Video ni teaser pendek dengan hook, rupa dan sudut caption yang lain dari video lama.

Video ni satu shot di luar rumah (jalan tanah, pokok):
- **0–6.4s:** dia angkat kedua-dua beg pada tali.
- **6.4–8.9s:** dia turunkan dan hayun beg.

Muka dia ditutup niqab, jadi J-cut tak nampak mulut tak sepadan. Dia cakap satu soalan sahaja. Bahagian lain
diceritakan dengan 2 label pendek + muzik.

Pipeline sama dengan siri HyperFrames (template `../kucing-bambam-5`). Potongan, suara v2, SFX dan muzik latar
dijana dengan ffmpeg. Lapisan grafik ialah komposisi **HyperFrames** (HTML + CSS + GSAP) dengan rupa baru.

## Peraturan user

- **Muka tak ditutup:**
  - Kotak kepala + hijab + niqab ditanda setiap 1s (`HEADS` dalam `edit.py`, `HEAD_PAD` 0.8s).
  - Semua grafik dijarakkan 44px daripada setiap kotak kepala dalam tempohnya.
  - Muka comel yang tercetak pada beg (`FACES`) dielak oleh label.
- **Tengah bersih:**
  - Dalam kotak `KEEP_OUT` (x 160–920, y 480–1340) tiada label, ikon atau animasi.
  - Pengecualian: tag roti boleh guna 50px paling bawah kotak tu, betul-betul atas caption.
  - End card (2.3s terakhir) boleh guna 320px paling bawah kotak tu, atas badan / beg, jauh dari muka.
- **Label sikit:**
  - 3 label untuk 8.7s: 1 hook + 2 tag roti.
  - Masa tukar bahagian, cuma titisan jem + ketul mentega di jidar kiri.
- **Peralihan:** tiada wipe skrin penuh.
- **Tiada harga / dakwaan kesihatan / nama karakter:** tiada dalam video ni langsung. Perkataan kecil "sweet" yang
  memang tercetak pada beg ialah sebahagian produk, bukan teks kita.

## Gaya: "Kedai roti bakar"

| Warna / font | Nilai | Guna |
|---|---|---|
| Kerak | `#B8642A` / `#7A3B14` | bingkai tag, garis caption, progress |
| Isi roti | `#FFF3D9` / krim `#FFF8EA` | muka tag, bar caption, papan menu |
| Roti bakar | `#F2C27B` | chip "2 in 1", isian progress |
| Mentega | `#FFE07A` / `#E8B83A` | ketul mentega (emoji), garis bawah perkataan aktif |
| Jem strawberi | `#E8476A` / `#B52A4C` | perkataan aktif, kata kunci, titisan jem, pil CTA, kanopi |
| Dakwat | `#4A2612` | teks |

Font: **Fredoka** 600/700 (tag, caption, end card) + **Caveat** 700 (kicker tulisan tangan), semua OFL
(`comp/*-OFL.txt`).

- **Hook (tag roti tegak):**
  - Sekeping roti bakar berdiri di bucu kiri atas (sebelah kepala dia, 212×233px).
  - Kerak perang dengan bucu atas bulat macam roti, isi krim dengan lubang-lubang kecil.
  - Ketul mentega 🍞 atas kerak, kicker Caveat "fresh dari oven".
  - Teks "Dah ada **peneman tidur**?" (kata kunci pink jem).
- **Tag roti (2):** bentuk sama tapi mendatar, dengan ketul mentega memegang emoji (👜 / 🛏️):
  - "Siang jadi **beg**"
  - "Malam jadi **selimut**"
- **Animasi:**
  - Masuk macam roti melompat keluar toaster: naik dari bawah dengan squash + `back.out` (spring).
  - Perkataan mendarat satu-satu, mentega jatuh dengan `bounce` dan bergoyang perlahan.
  - Keluar dengan jatuh balik ke dalam toaster.
- **Tukar bahagian:** 4 titisan jem menitis dari atas jidar kiri + satu ketul mentega meluncur turun (jidar kiri
  sahaja).
- **Caption:**
  - Bar krim bergaris kerak.
  - Perkataan yang disebut jadi pink jem dengan garis bawah mentega yang "dioles" di bawahnya.
  - Kata kunci (peneman, tidur, selimut) warna kerak.
- **Progress:** garis kerak dengan 🍞 bergerak di atasnya.
- **End card:**
  - Papan menu kedai roti dengan kanopi jalur jem/krim.
  - "Beg Selimut **Roti**" + Caveat "siang beg • malam selimut".
  - Chip "2 in 1" / "kuning" / "pink" + pil jem `Tekan beg kuning 🛒` dalam papan yang sama.
  - Papan berayun turun macam papan tanda kedai.
- **SFX (dijana sendiri, `sfx.py`):**
  - `toast` (klik tuil + "boing" spring + ding kecil) untuk setiap tag;
  - `jam` (blop) + `butter` (sapuan pisau mentega) masa tukar bahagian;
  - `bell` (loceng pintu kedai) untuk end card.
- **Muzik latar:** `music.wav` dijana sendiri, bukan lagu berlesen.
  - Ukulele petik (Karplus-Strong) kord C–Am–F–G, bass lembut, shaker, 112 bpm, 10s.
  - Perlahan bawah suara (0.36, duck 0.08).
  - Boleh ditukar dengan sound trending dalam TikTok.

## Susunan

| TL | Masa asal (audio / video) | Ayat | Grafik |
|---|---|---|---|
| 0.0 | audio 2.40–6.00 / video 0.10–3.70 | ⭐ **HOOK** (J-cut atas shot pembuka, dua beg diangkat): "Ada ke belum ni peneman tidur ni, selimut kita ni?" | tag roti tegak `Dah ada peneman tidur?` |
| 3.6 | video 3.70–6.50 (punch-in 1.05) | (muzik) | titisan jem + `Siang jadi beg` → `Malam jadi selimut` |
| 6.4 | video 6.50–8.80 | (muzik) dia turunkan dan hayun beg | end card papan menu |

Dibuang:

| Masa asal | Apa | Sebab |
|---|---|---|
| 0.0–2.40 (audio) | "Haa, Ya Allah." | Seruan sahaja, tiada maklumat. Video 0.10–2.40 tetap dipakai di bawah hook (J-cut). |
| 6.0–8.9 (audio) | Blip tak jelas "Ya" (6.9s) / "boleh" (7.6s) + bunyi angin | Tak jelas, dimatikan bawah end card |
| 8.80–8.87 | Ekor | — |

## Belum pasti

- **"Ada ke belum" (2.56s):**
  - Whisper penuh dengar "Adakah belum ni"; potongan lain dengar "ada kebelakangan" / "Adakah beliau".
  - Semakan preview v1 dengar "Ada kebelom ni".
  - Caption tulis "Ada ke belum ni". Ia sama dengan hook video lama ("Dah ada ke belum…").
  - Potongan asal bermula 2.50 dan semakan preview dengar "Habis kebelom". Ia dianjak ke 2.40 (lepas "Allah" habis
    ~2.16, dalam jeda), dan semakan preview sekarang dengar "Ada".
- **"peneman tidur" (3.6s):** satu potongan dengar "pernah mantidur" / "naman". Whisper penuh dan semakan preview dengar
  "peneman tidur". Caption tulis "peneman tidur".
- Semakan preview bahagian muzik (3.6–8.7s) dengar "Terima kasih kerana menonton". Itu halusinasi biasa Whisper
  atas muzik; tiada suara dalam bahagian tu.

## Render (HyperFrames)

```
cd comp && npm install && cd ..                      # hyperframes@0.8.181 (dipin dalam comp/package.json)
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
export HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1

python3 sfx.py sfx/                                                  # toast, butter, bell, jam, click + music.wav
python3 edit.py proxy.mp4 transcript.json sfx/ out/                  # preview: out/preview.mp4 (720x1280)
python3 edit.py master1080.mp4 transcript.json sfx/ final/ --final   # final:   final/final.mp4 (1080x1920)
python3 edit.py proxy.mp4 transcript.json sfx/ out/ --graphics-only  # ubah grafik sahaja, guna semula out/base.mp4
python3 check.py out/ check.jpg                                      # check sheet: zon UI + kotak kepala + kotak tengah

cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap   # cover -> snap/*.png -> ../cover.jpg
```

Master/proxy dibina dengan rantai tone-map HLG → SDR:
`zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30`
(master crf 12, proxy 720×1280). Cover guna frame master pada 1.8s (`cover/frame.jpg`).

**Suara:** sumber −24.4 LUFS, dinaikkan +12.9 dB ke sasaran −11.5 LUFS. Preview: bahagian bercakap −11.1 LUFS.

**Masa render:** di container ni (4 CPU, tiada GPU), HyperFrames capture 8.7s (261 frame) ambil ~26s. Keseluruhan
pipeline preview ~39s.

**Nota teknikal:**
- Setiap tunjuk/sorok guna `fromTo` dengan kedua-dua hujung (keluar guna `immediateRender: false`), bukan
  `set` + `fromTo`.
  - Renderer capture frame dalam beberapa bahagian serentak dan boleh seek ke belakang.
  - Dengan corak lama, hook (mula pada 0.0s) hilang dalam render pertama, dan ketul mentega peralihan nampak dari
    awal.
  - Diuji dengan seek ikut susunan rawak: keadaan sama.
- Label diletak dengan `place()`, yang mengimbas safe zone untuk tempat paling dekat dengan kedudukan pilihan. Ia
  mengelak:
  - kotak kepala;
  - `KEEP_OUT` (`koTrim` 50px untuk tag, 320px untuk end card);
  - muka pada beg;
  - caption dan label lain.
- Hook cuba bentuk "roti tegak" dulu (52 → 40px, lebar balut 230 → 170px). Kepala dia penuh di jalur atas tengah,
  jadi hanya bucu kiri atas (x 60–312) yang bersih.
- Kunci `OVERRIDE` dalam `edit.py` mesti sama dengan masa mula potongan audio dalam `BLOCKS` (`2.40`).
