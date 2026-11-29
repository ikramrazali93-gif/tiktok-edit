# Bolster karakter ungu & pink, video 1 (Gothic-cute ungu pink): edit plan, preview v1 (HyperFrames)

Source: IMG_3082, iPhone, 1080×1920 portrait, HEVC HDR (HLG), 29.97fps, **26.5s**
Preview v1: **20.4s** (dipotong ~6s), 720×1280, 30fps, SDR, −11.1 LUFS
Final: **20.4s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), −11.1 LUFS, sudah render (HyperFrames)
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 1 daripada 3 untuk produk ni (#9–#11 dalam batch 10): dua bolster panjang bertema karakter, satu lilac dengan
kepala karakter bertudung hitam, satu pink dengan kepala karakter bertudung arnab. Satu shot 26.5s di luar, tepi
jalan, dia pegang dua-dua bolster depan badan; muka dia ditutup niqab, jadi J-cut tak nampak mulut tak sepadan.

**Nama karakter / jenama:** kedua-dua karakter mirip karakter berlesen terkenal. Nama mereka **tidak** ditulis di
mana-mana (label, caption, end card, cover, CAPTION.md, hashtag); semua teks sebut "bolster comel", "ungu & pink".
Kain bolster ada nama bersulam yang nampak dalam footage asal (itu rakaman dia, bukan teks kita); cover dipilih dan
disusun supaya nama tu tak kelihatan.

**Sudut video ni:** **idea hadiah birthday anak** yang minat karakter comel: dua warna (ungu & pink), dua saiz
(60cm & 80cm), gebu & lembut, best dipeluk, buat anak happy. Video 2 dan 3 patut ambil sudut lain.

Pipeline sama dengan siri HyperFrames: potongan, suara v2, SFX dan muzik latar "kotak muzik seram-comel" (dijana,
bukan lagu berlesen) guna ffmpeg; lapisan grafik ialah komposisi **HyperFrames** (HTML + CSS + GSAP).

## Peraturan user

- **Tengah frame bersih:** kotak `KEEP_OUT` (x 160–920, y 480–1340 pada 1080×1920) tiada label, bintang atau
  animasi. `place()` dalam komposisi beri kos besar kalau grafik masuk kotak ni. Satu pengecualian kecil: kumpulan
  bawah end card (pil + CTA) dibenarkan sentuh 60px paling bawah kotak (`ko` param) supaya tak naik bertindih
  dengan kad tajuk; ia duduk pada y ≈ 1339, atas badan bolster.
- **Label sikit & kecil:** 7 label untuk 20s (3 kad renda + 4 tag pil lilac), semua di jalur atas (y ≈ 197–371).
- **Muka tak ditutup:** lihat bawah.
- **Peralihan:** tiada wipe skrin penuh. Dua "bat turn" di tepi frame sahaja: seekor kelawar kecil terbang lintas
  jalur atas kiri, bintang pink berkelip di jidar kiri (x < 160), vignette ungu lembut.
- **Tiada harga:** ayat "ok korang cepat-cepat tengok harga tengok promo ni" dibuang. Tiada label harga.
- **Tiada dakwaan kesihatan.**

## Gaya: "Gothic-cute ungu pink"

Soft gothic-kawaii: lilac + hitam-ungu + pink, sayap kelawar kecil, hati & bintang (tiada tengkorak), tepi renda,
garis "candy" berkilat, easing berayun yang main-main.

| Warna / font | Nilai | Guna |
|---|---|---|
| Ink plum | `#24132F` / `#3A2150` | isi kad, pil caption, sayap kelawar, outline |
| Lilac | `#C8A6F5` / `#A47BE6` | tag pil, kicker, progress |
| Pink candy | `#FF7CC0` / `#FFC4E3` | kata penting, perkataan aktif caption, hati, bintang, CTA |
| Krim renda | `#FFF6FB` | renda scallop, huruf utama |
| Font bulat tebal | **Fredoka** 700 (OFL, `comp/FREDOKA-OFL.txt`) | tajuk kad, end card |
| Font caption/tag | **Nunito** 700/800 (OFL, `comp/NUNITO-OFL.txt`) | caption, tag, kicker |

- **Kad renda (3):** kad ink-plum dengan renda scallop krim + titik pink, outline candy (ink + kilauan putih + garis
  pink), lencana hati pink dengan emoji, kicker lilac + tajuk Fredoka (kata penting pink). Masuk berayun macam
  loket tergantung (`elastic.out`, dari −14°), dua sayap kelawar kecil muncul dan kepak, perkataan naik satu-satu;
  berayun perlahan; keluar melompat ke atas.
- **Tag pil lilac (4):** pil lilac berkilat dengan outline ink, lencana hati, huruf Nunito 40px; masuk berayun
  (`elastic.out`), bergoyang perlahan, keluar mengecil.
- **Caption:** pil ink-plum dengan tepi renda bertitik; huruf putih Nunito 44px; kata kunci lilac; perkataan yang
  sedang disebut jadi pink dengan hati kecil melantun di atasnya.
- **Progress:** garis lilac nipis, hati kecil bergerak di depan.
- **End card (kecil):** kad renda "*ungu & pink · hadiah birthday* / Bolster **Comel** 💜" + pil
  `pink · purple · 60cm · 80cm` dan pil pink `Tekan beg kuning 🛒`.
- **SFX:** bunyi baru `swing` (siulan slide berayun, untuk tag), `flap` (kepak kelawar, untuk kad & bat turn),
  `candy` (dua "plink" berkilat, untuk hook & end card), + `twinkle`. Muzik latar baru: kotak muzik waltz 3/4,
  118 bpm, A minor (Am–F–C–E), bass pizzicato + petikan kotak muzik + melodi asal (`music.wav`), perlahan bawah suara
  (duck 0.06).

## Muka tak ditutup

- Kotak kepala + hijab + niqab ditanda setiap 1s daripada frame proxy bergrid (`HEADS` dalam `edit.py`,
  `HEAD_PAD` 0.8s). Setiap grafik 44px bebas daripada semua kotak kepala dalam tempohnya.
- Muka dua karakter ditanda (`FACES`, sekitar x 0.27 / 0.78) sebagai kos lembut: label cuba elak, tapi muka dia
  tetap keutamaan.
- `check.py` (25 frame, `check3.jpg`): tiada label, caption atau end card atas muka dia, kotak tengah kosong, zon UI
  bersih.

## Susunan

| TL | Masa asal | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 0.28–2.42 | ⭐ **HOOK** (ayat pembuka dia): "Birthday anak korang dah ada kan?" | kad `🎂 Birthday anak?` (kicker *idea hadiah*) |
| 2.1 | 2.42–6.45 (zoom 1.06× dari 4.60) | "Anak pula minat yang ni, macam ni, comel gini ni." | tag `🖤 Comel gini!` |
| 6.2 | 7.64–10.82 | bat turn + "Warna pink pun ada, warna purple pun ada, ada banyak size tau." | kad `💜 Pink · Purple` (kicker *2 warna*) |
| 9.4 | 11.12–14.02 (zoom 1.06× dari 12.40) | "Yang ni 60cm, yang ni 80cm." | tag `📏 60cm · 80cm` |
| 12.3 | 14.05–17.16 | "Gebu macam ni, lembut, sedap sangat peluk." | tag `☁️ Gebu & lembut` |
| 15.4 | 21.30–23.30 | bat turn + "Memang best sangat peluk." | kad `🤗 Best peluk!` (kicker *teman tidur*) |
| 17.4 | 23.94–25.48 | "Buatlah anak korang happy!" | tag `🎁 Anak happy!` |
| 18.9 | 25.48–26.40 (slow-mo 0.6×, senyap) | dua-dua bolster depan, dia pegang | end card |

Dibuang: "kata-kata ni" (6.45–7.64, tak jelas), jeda 10.82–11.12, ayat harga "ok korang cepat-cepat tengok harga
tengok promo ni" (17.16–21.30), "okey?" (23.30–23.94), hujung. Dia tak sebut "beg kuning", jadi CTA cuma di end
card.

## Belum pasti

- **"Birthday"**: transkripsi pertama dengar "Hari jadi" sekali, kali lain "birthday" (keyakinan rendah). Dua-dua
  maksud sama; caption tulis "Birthday".
- **"dah ada kan?"**: mungkin "dah dekat kan?". Caption tulis "dah ada".
- **"Memang best"**: dalam preview, Whisper dengar "Mereka"/"keren" (konteks pendek); transkripsi penuh dengar
  "memang best". Audio tak terpotong (mula 21.30, bunyi mula ~21.33).
- **"Buatlah"**: semakan preview dengar "Buat" sahaja ("lah" pendek, potongan di 23.94).
- **"kata-kata ni"**: bahagian yang dibuang; tak jelas apa yang dia sebut.
- **"ada banyak size tau"**: dia tunjuk dua saiz sahaja (60cm, 80cm); caption & label tak tambah saiz lain.

## Render (HyperFrames)

```
cd comp && npm install && cd ..                      # hyperframes@0.8.181 (dipin dalam comp/package.json)
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
export HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1

python3 sfx.py sfx/                                                  # semua SFX + music.wav (kotak muzik) + swing, flap, candy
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

**Masa render:** di container ni (4 CPU, tiada GPU, render lain berjalan serentak), HyperFrames capture 20.4s
(613 frame) ambil lebih kurang 1m 30s–2m; keseluruhan pipeline preview ~1.5–2.5 minit.
