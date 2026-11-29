# Bantal bunga matahari, video 3 (Taman lebah): edit plan, preview v1 (HyperFrames)

Source: IMG_3088, iPhone, 1080×1920 portrait, HEVC HDR (HLG), **37.2s**
Preview v1: **26.2s** (dipotong ~11s), 720×1280, 30fps, SDR, −11.5 LUFS suara (campuran akhir −11.4 LUFS)
Final: **26.3s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), −11.4 LUFS, sudah render (HyperFrames)
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 3 daripada 3 untuk produk ni (batch 10, #15): dua bantal bentuk bunga matahari, kelopak kuning bercorak
garis (tak berbulu), tengah coklat bulu-bulu dengan jahitan petak, dua saiz (47cm dan 37cm). Satu shot 37.2s di
luar, bawah anjung bangunan (kereta parkir dan tiang di belakang): dia pegang bantal besar dan kecil depan badan,
kepala dia di atas tengah; 4–11s dia tunjuk yang besar, 12–16s dua-dua sebelah-menyebelah, 17–31s dia peluk yang
besar dengan yang kecil tergantung di bawah, 32–37s angkat dua-dua semula. Dia tak pakai hoodie berkarakter dalam
video ni. Muka dia ditutup niqab, jadi potongan dalam ayat tak nampak mulut tak sepadan.

**Sudut video ni:** **kerusi ofis / meja kerja: alas duduk + alas belakang** + **dua jenis material** (tengah
bulu-bulu, kelopak tak berbulu). Video 1 guna sudut sofa / tengok TV, video 2 guna sudut hadiah + kereta, jadi ayat
sofa ("Letak dekat sofa tengok TV...") dan ayat kereta ("Letak dalam kereta...", dua kali) dibuang di sini.

Pipeline sama dengan siri HyperFrames: potongan, suara v2, SFX dan muzik latar "taman lebah" (dijana, bukan lagu
berlesen) guna ffmpeg; lapisan grafik ialah komposisi **HyperFrames** (HTML + CSS + GSAP).

## Peraturan user

- **Tengah frame bersih:** kotak `KEEP_OUT` (x 160–920, y 480–1340 pada 1080×1920) tiada label, lebah atau
  animasi. `place()` dalam komposisi beri kos besar kalau grafik masuk kotak ni.
- **Label sikit & kecil:** 7 label untuk 26.2s (2 kad sarang madu + 5 tag heksagon), semua di jalur atas (bumbung
  anjung atas kepala dia).
- **Muka tak ditutup:** lihat bawah.
- **Peralihan:** tiada wipe skrin penuh. Tiga peralihan di tepi frame sahaja: madu meleleh dari tepi atas di dua
  bucu atas (x 60–250 dan x 725–915, y 183–250) dan seekor lebah kecil terbang sepanjang jalur atas (y ~260),
  sekali menyelam turun di jidar kiri (x 60–150), dengan jejak titik di belakangnya.
- **Tiada harga:** dia tak sebut harga. Tiada label atau hashtag harga.
- **Tiada dakwaan kesihatan.** Tiada nama jenama atau karakter.

## Gaya: "Taman lebah"

Taman lebah: sarang madu heksagon, jalur hitam-kuning lebah, madu meleleh, krim, hijau daun. Easing "buzz"
melantun (`back.out(2.6–3.4)`) dan getaran kecil ±1° ikut rentak muzik (112 bpm), semua di luar tengah frame.

| Warna / font | Nilai | Guna |
|---|---|---|
| Madu | `#F5B700` / `#E09400` / `#FFD54A` | rim kad, lencana heksagon, perkataan aktif, madu meleleh |
| Hitam lebah | `#241B10` / `#3A2A14` | teks, garis luar heksagon, jalur lebah |
| Krim | `#FFF8E1` | badan kad, tag, pil caption |
| Hijau daun | `#5B9A2E` / `#3F7A1F` | kicker, kata kunci caption |
| Font tajuk | **Sniglet** 800 (OFL, `comp/SNIGLET-OFL.txt`) | tajuk kad, end card, cover |
| Font caption/tag | **Fredoka** 600/700 (OFL, `comp/FREDOKA-OFL.txt`) | caption, tag, kicker |

- **Kad sarang madu (2):** kad krim dengan rim madu dan garis luar hitam, jalur lebah hitam-kuning nipis di atas,
  lencana heksagon madu dengan emoji, kicker hijau huruf besar + tajuk Sniglet hitam (kata penting madu bergaris
  hitam). Masuk "terbang" dari kiri (x −60 → 0, skala 0.7 → 1, `back.out(2.8)`), lencana berpusing masuk,
  perkataan melompat satu-satu, kilauan menyapu kad, getar ±0.9° ikut beat; kilauan kecil di bucu kad.
- **Tag heksagon (5):** heksagon panjang (krim atau madu, bergilir) dengan garis luar hitam dan lencana heksagon
  kecil; masuk melantun (skala 0.6 → 1, `back.out(3)`), kilauan menyapu, getar kecil.
- **Caption:** pil krim dengan rim hitam + cincin madu; Fredoka 700 44px; kata kunci hijau daun; perkataan yang
  sedang disebut jadi madu dan melompat, dengan heksagon madu kecil "berdengung" di atasnya.
- **Progress:** bar sarang madu (jalur madu) nipis di atas, lebah kecil (sayap berkibar) menunggang di hujungnya.
- **End card (kecil, jalur atas):** kad sarang madu "*ALAS DUDUK · ALAS BELAKANG* / Bantal **Bunga Matahari**" +
  pil krim `2 saiz · 37cm · 47cm` dan pil madu `Tekan beg kuning 🛒` sebelah-menyebelah, atas kepala dia.
- **SFX:** bunyi baru `honey` (chord F add9 + ding, hook & end card), `drip` (bloop madu + plink, kad), `hexpop`
  (pop kayu kecil, tag), `buzz` (lebah terbang lalu, peralihan tepi). Muzik latar baru: "taman" melantun 112 bpm,
  F–C–Dm–B♭, stab marimba off-beat, bass pluck, kick lembut + petik jari, melodi marimba dari bar 5
  (`music.wav`), perlahan bawah suara (vol 0.24, duck 0.05).

## Muka tak ditutup

- Kotak kepala + hijab + niqab + cermin mata ditanda setiap 1s (0–37s) daripada frame proxy bergrid (`HEADS` dalam
  `edit.py`, `HEAD_PAD` 0.8s). Setiap grafik 44px bebas daripada semua kotak kepala dalam tempohnya.
- Kepala dia paling tinggi y ~365 (32–34s), biasanya y ~420–600, jadi jalur atas (y 165–~380) muat kad dan tag;
  tiada label perlu turun ke jalur bawah.
- `check.py` (`sheet.jpg`): tiada label, caption atau end card atas muka dia, kotak tengah kosong, zon UI bersih.

## Susunan

| TL | Masa asal | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 0.20–3.80 | ⭐ **HOOK** (pembuka asal dia, memang kuat): "Stop, stop, scroll. Ni, comel macam ni." | kad `🐝 Kerusi ofis berbunga!` (kicker *stop, stop, scroll*) |
| 3.6 | 8.36–13.46 (zoom 1.05×), 13.46–17.10 | peralihan + "Best pula material dia jenis yang bulu-bulu dengan yang tepi ni bahagian yang kelopak ni material jenis tak berbulu. Akhirnya ada dua jenis material lah." | tag `☁️ Tengah: bulu-bulu`, tag `🌼 Kelopak: tak berbulu` |
| 12.3 | 17.16–18.44 (zoom 1.05×) | "Sedap aje peluk." | tag `🤗 Sedap peluk · selesa` |
| 13.6 | 21.32–22.63 | "Confirm selesa lah." | (tag sambung) |
| 14.9 | 23.13–25.82 (zoom 1.05×), 25.82–28.18 | peralihan + "letak dekat kerusi ofis. Boleh buat alas duduk, alas belakang. Nak buat peluk pun boleh!" | kad `💺 Alas duduk · alas belakang` (kicker *untuk kerusi ofis*), tag `💛 Nak peluk pun boleh` |
| 20.0 | 31.57–36.05 (zoom 1.05×) | peralihan + "Ada dua saiz 47cm dengan 37cm." | tag `📏 2 saiz · 47cm & 37cm` |
| 24.5 | 36.05–37.12 (slow-mo 0.6×, senyap) | dia angkat dua-dua bantal | end card |

Dibuang: "Letak dalam kereta. Confirm lah. Wah, hampa. Ni, ni, ni, ni, ni." (3.80–8.36: sudut kereta video 2 +
filler), "Letak dekat sofa tengok TV sambil peluk ni" (18.44–21.32: sudut sofa video 1), "Insya Allah" (?) yang tak
jelas sebelum "letak dekat kerusi ofis" (22.63–23.13), "Okey, letak dalam kereta pun sesuai amat ni" (28.18–31.57:
sudut kereta lagi), jeda.

## Belum pasti

- **"letak dekat kerusi ofis"**: bahagian paling tak jelas. Transkripsi penuh dengar "letak dekat kursi ofis";
  potongan semula dengar "letakkan kursi di ..." dan "kita akan pergi ke pejabat"; preview dengar "Kita dekat kursi
  ofis". "Kerusi" + "ofis/pejabat" muncul dalam hampir semua pas, dan ayat seterusnya "boleh buat alas duduk, alas
  belakang" sesuai dengan kerusi, jadi caption tulis "letak dekat kerusi ofis". Potongan mula pada senyap −53 dB
  (23.13) sebelum "letak" (23.17), jadi tiada bunyi terpotong.
- **"Insya Allah"** (22.75–23.10) sebelum ayat tu: mungkin "Insya Allah" atau perkataan lain; dibuang.
- **"Akhirnya"** dalam "Akhirnya ada dua jenis material lah": pas lain dengar "Mungkin" / "Akhirkan". Tiada senyap
  untuk potong perkataan tu sahaja, jadi ia kekal; caption tulis "Akhirnya".
- **"Confirm"**: preview dengar "firm" (bunyi "Con" perlahan); potongan mula pada senyap −47 dB (21.32), caption
  "Confirm".
- **"Best"** dan **"tepi"**: preview sekali dengar "tapi" untuk "tepi"; caption "tepi" (dia tunjuk kelopak tepi).
- **"boleh!"** di hujung "Nak buat peluk pun boleh": dia panjangkan "bolehhh" sampai ~28.1s; dikekalkan penuh,
  dipotong sebelum "Okey".
- **"37cm"**: dia sebut "37 sentimeter" panjang (habis ~35.98); dikekalkan penuh.

Semakan preview (Whisper semula per bahagian): semua perkataan ada dan tak terpotong, termasuk permulaan hook
("STOP" mula 0.00), "Best pula material dia...", "Sedap aje peluk", "Confirm selesa lah", "...kerusi ofis, boleh buat
alas duduk, alas belakang, nak buat peluk pun boleh" dan "Ada dua saiz 47cm dengan 37cm" (habis 24.04, end card
mula 24.46). Dia tak sebut CTA dalam take ni; CTA "Tekan beg kuning 🛒" ada dalam end card.

## Render (HyperFrames)

```
cd comp && npm install && cd ..                      # hyperframes@0.8.181 (dipin dalam comp/package.json)
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
export HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1

python3 sfx.py sfx/                                                  # semua SFX + music.wav (taman lebah) + honey, drip, hexpop, buzz
python3 edit.py proxy.mp4 transcript.json sfx/ out/                  # preview: out/preview.mp4 (720x1280)
python3 edit.py master1080.mp4 transcript.json sfx/ final/ --final   # final:   final/final.mp4 (1080x1920)
python3 edit.py proxy.mp4 transcript.json sfx/ out/ --graphics-only  # ubah grafik sahaja, guna semula out/base.mp4
python3 check.py out/ sheet.jpg                                      # check sheet: zon UI + kotak kepala + kotak tengah

cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap   # cover -> snap/*.png -> ../cover.jpg
```

Master/proxy dibina dengan rantai tone-map HLG:
`zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30`
(master crf 12, proxy 720×1280). Cover: `cover/frame.jpg` = frame master 13.4s.

Kata-kata caption datang daripada transkripsi + `FIX` / `OVERRIDE` / `DROP` dalam `edit.py` (disemak dengan
transkripsi semula per bahagian + envelope bunyi 50ms / 10ms). `BREAK_BEFORE` tetapkan di mana caption pecah baris.

**Masa render:** di container ni (4 CPU, tiada GPU), HyperFrames capture 26.3s (790 frame) ambil 1m 13s;
keseluruhan pipeline preview (klip + audio + HyperFrames + mux) 1m 43s. Render semula `--graphics-only` 1m 17s.
