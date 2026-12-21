# Perangkap cicak & lipas, video 3 ("Packing list / isi kotak"): edit plan, preview v1 (HyperFrames)

Source: IMG_4868 (36.1s), iPhone, 1080×1920 portrait, HEVC HDR (HLG), satu take, duduk atas kerusi di padang rumput
Preview v1: **18.67s** (daripada 36.1s), 720×1280, 30fps, SDR, −11.5 LUFS (suara asal −24.9 → +13.4 dB)
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 3 daripada 9 (siri perangkap cicak, satu klip = satu video). Dia (tudung putih, purdah, cermin mata, batik
coklat) tunjuk kotak hijau + perangkap merah: "Apa dia tu?" → "Ni perangkap lipas dengan cicak" → "dapat satu kotak
ni ada sepuluh pieces" → umpan sekali → gam kat tengah, buka, umpan → "dia terperangkap dekat sini" → "sangat sesuai
lah" → ekor harga/stok (dibuang). **Sudut: APA DALAM KOTAK** (10 keping, umpan sekali, gam di tengah). Hook = ayat
produk "Ni, dapat satu kotak ni ada sepuluh pieces ni" (bukan hook misteri video 1).

Master = IMG_4868, tone-map HLG → SDR:
`zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30`
(master crf 12, proxy 720×1280).

## Peraturan user yang dipatuhi

- **Lebih 15s:** 18.67s.
- **Tiada harga / promo:** ekor 28.96–36.1 ("Grab cepat daripada… harga dia kalau kembali ke asal… jangan murah ni,
  beli laju-laju") dibuang; end card atas gambar senyap (muzik sahaja).
- **Tiada label penghantaran / barcode:** tiada dalam shot (sachet umpan kecil bukan barcode).
- **Tiada jenama:** label, cover, caption dan hashtag guna "perangkap cicak & lipas" sahaja.
- **Tiada dakwaan berlebihan / kesihatan:** label hanya "1 kotak / 10 keping", "Isi kotak: Perangkap / Umpan / Gam",
  "Terperangkap! / dekat gam", end card "10 keping · umpan sekali". Semua daripada apa dia sebut.
- **Tengah bersih:** kotak `KEEP_OUT` (x 160–920, y 480–1340) tiada grafik. Stamp di bucu kiri atas / jalur atas,
  slip di jalur rendah (y≈1347) atas caption (y≈1415).
- **Muka (purdah = muka) tak ditutup:** kotak kepala setiap 0.5s (0.25s masa kamera pusing 27.0–27.75); setiap
  grafik cari tempat terdekat 44px dari semua kotak kepala dalam tempoh dia (`window.__placement` semua `clear`).
- **5–8 label ringkas:** 6 detik label (stamp 10 keping, slip Perangkap ✓, Umpan ✓, Gam ✓, stamp Terperangkap!,
  end card).
- **Muzik dijana sendiri** (`sfx.py`): petik Karplus-Strong F–Dm–B♭–C 96bpm + snare berus + shaker; bukan lagu berlesen.

## Gaya: "Packing list / inventori"

| Warna / font | Nilai | Guna |
|---|---|---|
| Kraft | `#C49A6C` / cerah `#E2C79F` | slip, header cover, tag end card, progress |
| Pita | `#F1E4C3` | caption (pita pelekat), cebisan pita |
| Merah dakwat | `#C8312B` | stamp getah, tick pen, highlight perkataan |
| Arang | `#2B2926` | teks |
| Kertas | `#FBF7EE` | kad stamp, kotak tick |
| Kuning | `#FFD43B` | butang CTA |
| Font | **Saira Stencil One** 400 + **Courier Prime** 400/700 (OFL, `fonts/SAIRASTENCIL-OFL.txt`, `fonts/COURIERPRIME-OFL.txt`) | stencil / mesin taip |

- **Stamp getah (2):** dakwat merah 2 garis + bintik kertas atas kad kertas berpita; hentak masuk (skala 1.45→1) + gegar.
- **Slip "ISI KOTAK":** jalur kraft, kotak tick; tick merah dilukis bila dia tunjuk Perangkap / Umpan / Gam.
- **Caption:** pita pelekat bergerigi, Courier Prime 700 48px, blok dakwat merah di bawah perkataan yang disebut,
  kata kunci merah.
- **Progress:** pita kraft dengan kotak kecil bergerak.
- **End card:** tag kraft berlubang + stamp "ISI KOTAK ✓", "Perangkap cicak & lipas / 10 keping · umpan sekali",
  butang kuning "Tekan beg kuning 🛒" di jalur atas (kepala rendah dalam shot lebar).
- **SFX:** `stamp`, `tape`, `tick` ×3, `slide`, `bell`.
- **Cover:** header kraft koyak + stamp "ISI KOTAK" + "Perangkap cicak & lipas", kad stamp "1 KOTAK / 10 / KEPING"
  kanan kepala, slip bawah ☑ Perangkap ☑ Umpan ☑ Gam; frame master 12.7s (mata ke kamera, kotak hijau + perangkap
  merah). Muka & produk tak ditutup, teks dalam 3:4 (y 48–1488).

## Susunan

| TL | Masa sumber (audio / visual) | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 11.14–13.65 + 14.24–14.89 / 11.14–14.30 | ⭐ **HOOK** "Ni, dapat satu kotak ni ada sepuluh pieces ni." | stamp `1 KOTAK / 10 / KEPING` |
| 3.16 | 7.28–7.90 | "Apa dia tu?" | — |
| 3.78 | 8.52–11.13 | "Ni perangkap lipas dengan cicak." | slip `ISI KOTAK` masuk, ☑ Perangkap |
| 6.39 | 15.62–18.70 | "Lepas tu dia dapat sekali dengan makanan dia, umpan dia." | ☑ Umpan |
| 9.47 | 18.72–21.70 | "Jadi gam kat tengah ni kita buka, kita umpan." | ☑ Gam |
| 12.45 | 24.38–26.48 | "Dia terperangkap dekat sini." | stamp `DEKAT GAM / TERPERANGKAP!` |
| 14.55 | 27.02–28.74 | "Sangat sesuai lah." | — |
| 16.27 | — / 30.20–31.60 + frame akhir ditahan 1s | shot lebar, perangkap + umpan, kotak di riba | end card |

Dibuang: 0–6.5 pembuka tak jelas ("Dia keluar kan… bila buat live…"), "Apa dia tu?" pertama, "apa tu" dalam hook
(13.65–14.24), suku kata 14.9–15.6, ulangan "tabur umpan" + "nanti dia main/pemain" yang tak jelas (21.70–24.38),
"untuk" (28.74+), ekor harga / promo 28.96–36.1, tangan lalu depan lensa 29.35–30.15.

## Perkataan "belum pasti"

- "**Ni**," di awal hook (perlahan), dan hujung "pieces ni" (satu pass large-v3 dengar "rasanya").
- "**Jadi** gam kat tengah ni" (medium dengar "haa dia").
- "**kita** umpan" (medium dengar "tak umpan"; large-v3 dengar "Kita"; skor paksa large-v3 + medium pilih "kita").
- "terperangkap **dekat** sini" (medium dengar "le kat"; large-v3 + skor paksa pilih "dekat").
- "Sangat **sesuai** lah" (preview medium dengar "selalu").

## Semakan

- Preview ditranscribe semula (medium): semua ayat ada dan lengkap, tiada perkataan terpotong; sambungan
  "sepuluh|pieces" dan "umpan.|Dia" bersih. Medium masih dengar "pisau" (pieces), "haa dia", "tak umpan", "selalu".
- `check.py` + sheet: tiada label/caption atas muka/purdah, tiada grafik dalam kotak tengah, semua dalam safe zone.

## Render

```
cd comp && npm install && cd ..
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
export HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out                  # preview (720x1280)
python3 edit.py <work>/master1080.mp4 transcript.json <work>/sfx <work>/final --final  # final (1080x1920)
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out --graphics-only  # ubah grafik sahaja
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out --no-render --data  # data.js sahaja
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap      # cover.jpg (png → jpg)
```
Work dir: scratchpad `work116/` (master1080.mp4, proxy.mp4, sfx/, transcript.json, out/edl.json, out/preview.mp4).
`transcript.json` = IMG_4868, Whisper medium. Render preview ≈ 2–3 min (capture HyperFrames ≈ 1.5 min).

Final: **18.7s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -11.8 LUFS, sudah render (HyperFrames)
