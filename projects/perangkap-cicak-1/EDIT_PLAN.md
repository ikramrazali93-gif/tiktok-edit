# Perangkap cicak & lipas, video 1 ("Surprise gift box"): edit plan, preview v1 (HyperFrames)

Source: IMG_4866 (39.0s), iPhone, 1080×1920 portrait, HEVC HDR (HLG), satu take, duduk atas kerusi di padang rumput
Preview v1: **30.4s** (daripada 39.0s), 720×1280, 30fps, SDR, −11.5 LUFS (suara asal −24.1 → +12.6 dB)
Cover: `cover.jpg` (1080×1536) · Caption & hashtag: `CAPTION.md`
Safe zone TikTok: kanan 165px, bawah 435px, atas 165px (1080×1920).

Video 1 daripada 9 (siri perangkap cicak, satu klip = satu video). Lelaki di luar kamera: "Surprise! Cuba buka, bagi
tahu benda apa tu." Dia (tudung putih, purdah, cermin mata, batik coklat) buka bungkusan: "Apa dia ni? Aku tak tahu
pun. Bila masa yang beli ni?" → "Perangkap cicak." → "Ya Allah, sangat berguna ya." → lipas pun boleh, cara guna,
instruksi, "Dapatkan sekarang", "bagus bagus bagus", lipas banyak kat dapur. **Sudut: SURPRISE / misteri** (benda apa
ni? → rupanya perangkap cicak & lipas, cicak boleh lipas boleh).

Master = IMG_4866, tone-map HLG → SDR:
`zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30`
(master crf 12, proxy 720×1280).

## Peraturan user yang dipatuhi

- **Lebih 15s:** 30.4s.
- **Tiada harga / promo:** take ni tiada ayat harga, murah, promo atau stok. "Dapatkan sekarang" dikekalkan sebagai CTA
  biasa (berdiri sendiri, tiada kata promo).
- **Tiada label penghantaran / barcode:** sticker waybill + barcode bungkusan nampak pada 0–2.3s sumber, jadi gambar
  hook mula pada 2.40 (audio hook tetap dari 0.05; purdah, jadi tiada mulut tak sepadan).
- **Tiada jenama:** label, cover, caption dan hashtag guna "perangkap cicak & lipas" sahaja.
- **Tiada dakwaan berlebihan / kesihatan:** label hanya "Benda apa ni?", "Perangkap cicak", "Untuk Cicak / Lipas",
  "Ada kertas cara guna", "Untuk dapur & rumah". Tiada "hapus terus", tiada kebersihan / penyakit.
- **Tengah bersih:** kotak `KEEP_OUT` (x 160–920, y 480–1340) tiada label / sticker / confetti. Label di jalur atas
  (y≈180–330) atau jalur rendah (y≈1343) di atas caption (y≈1415), confetti hanya di dua bucu atas (x<250 / x>830,
  y<470) dan dilangkau kalau kepala dekat.
- **Muka (purdah = muka) tak ditutup:** kotak kepala setiap 1s, setiap 0.5s dari 32s (kamera dekat), lebih rapat dari
  37.5s (shot dari atas); pad 0.6 / 0.35 / 0.15s. Setiap grafik cari tempat terdekat yang jauh 44px dari semua kotak
  kepala dalam tempoh dia. Close-up 34.5–37.5 (muka penuh skrin): caption sahaja.
- **5–8 label ringkas:** 6 (hook tag, cip laju, tag reveal, cip Cicak/Lipas, tag instruksi, end card).
- **Muzik dijana sendiri** (`sfx.py`): marimba C–Am–F–G 112bpm + kick lembut + petik jari; bukan lagu berlesen.

## Gaya: "Surprise gift box"

| Warna / font | Nilai | Guna |
|---|---|---|
| Merah kotak | `#E2383F` | tag hook, kotak highlight caption, kertas hadiah cover |
| Mint pek | `#2FC08F` / gelap `#0E5A44` | tag reveal, cip, reben cover |
| Krim | `#FFF5E6` | tag instruksi, pil caption, end card |
| Emas | `#FFC93C` | tali tag, confetti, butang CTA |
| Font | **Lilita One** 400 + **Baloo 2** 600/700/800 (OFL, `fonts/LILITAONE-OFL.txt`, `fonts/BALOO2-OFL.txt`) | tajuk bulat tebal / teks |

- **Tag hadiah (3):** tag bertakuk dengan lubang, tali emas + reben 🎀, jatuh masuk + goyang; reben pindah ke bawah
  bila tag di jalur rendah.
- **Cip laju:** "Buka bungkusan ×3" atas buka kotak dipercepat.
- **Cip pasangan:** "Untuk" → 🦎 Cicak → 🪳 Lipas (keluar ikut dia sebut), denyut pada "Lipas boleh, cicak boleh".
- **Caption:** pil krim 52px, kotak merah meluncur ke perkataan yang disebut (putih), kata kunci merah.
- **Progress:** reben di atas dengan reben kecil bergerak.
- **Confetti (3 letupan):** "Surprise!", reveal "Perangkap cicak", end card; hanya bucu atas.
- **End card:** kotak krim + 🎀 "Perangkap cicak & lipas / Untuk dapur & rumah 🏠" + butang kuning "Tekan beg kuning 🛒"
  di jalur atas (pek di riba tak ditutup).
- **SFX:** `popper` + `confetti` (letupan), `pop` (tag), `whoosh` + `tick` (laju), `ding` (reveal), `chime` (end card).
- **Cover:** kertas hadiah merah dengan reben mint + 🎀 di atas, tag krim "SURPRISE! 🎁 / Benda apa ni?", tag mint
  "Perangkap cicak & lipas 🦎" di bawah; frame 32.0s (mata ke kamera, pek hijau + kotak merah). Muka & produk tak
  ditutup, teks dalam kawasan 3:4 (y 48–1488).

## Susunan

| TL | Masa sumber (audio / visual) | Ayat | Grafik |
|---|---|---|---|
| 0.0 | 0.05–4.18 + 4.66–7.52 / 2.40–9.39 | ⭐ **HOOK** (lelaki) "Surprise! Cuba buka, bagi tahu benda apa tu?" + (dia) "Apa dia ni? Aku tak tahu pun. Bila masa yang beli ni?" | confetti + tag `SURPRISE! 🎁 / Benda apa ni?` (0.1–4.3) |
| 7.0 | — / 9.39–15.80 ×3 | (senyap, muzik) buka kotak, pek hijau keluar | cip `Buka bungkusan ×3` |
| 9.1 | 15.82–17.27 | "Perangkap cicak." | confetti + ding + tag mint `Rupanya… Perangkap cicak 🦎` |
| 10.6 | 18.86–21.18 | "Ya Allah, sangat berguna ya." | (tag sama) |
| 12.9 | 21.62–27.92 | "Perangkap lipas pun boleh kan. Dia ada gambar lipas kan ni. Lipas boleh, cicak boleh. Macam mana cara guna dia ni?" | cip `Untuk 🦎 Cicak 🪳 Lipas` |
| 19.2 | 28.60–31.98 | "Boleh tengok instruksi, nanti kita beritahu macam mana." | tag krim `Ada kertas cara guna 📄` |
| 22.6 | 32.26–33.02 | "Dapatkan sekarang." | — |
| 23.3 | 33.52–37.85 | "Wah, bagus bagus bagus ni. Ish, lipas pun banyak tu kan kat dapur." (kamera dekat) | caption sahaja |
| 27.7 | — / 37.85–38.93 + frame akhir ditahan | shot dari atas pek di riba | confetti + end card |

Dibuang: 0–2.3s gambar (waybill + barcode), jeda 0.5s dalam hook, "Bismillahirrahmanirrahim" dalam buka kotak
dipercepat, perkataan tak jelas 17.3–18.8, "haa" lembut sebelum "Boleh tengok", jeda kecil antara ayat, suara orang
pada 38.6 (ekor dibisukan, muzik sahaja).

## Perkataan "belum pasti"

- "**Surprise!**" (suara lelaki jauh, keyakinan Whisper rendah).
- "**Apa dia ni? Aku** tak tahu pun" (ada pass dengar "Eh betul ni, tak tahu pun").
- "Dia ada **gambar** lipas" (Whisper dengar "gamak" / "kat mak").
- "boleh **kan**" (ada pass dengar "kau"), "nanti kita **beritahu**" (preview dengar "bagi tahu").
- "lipas pun banyak **tu kan** kat dapur" (preview dengar "banyak kan, tutup kat dapur").
- "**instruksi**", dan "**Pe**-" dalam "Perangkap cicak" sangat perlahan dalam sumber (preview dengar "Rangkap cicok").

## Semakan

- Preview ditranscribe semula (medium): semua ayat ada dan lengkap; "Ya" tak terpotong lagi selepas blok berguna
  mula 18.86. Satu halusinasi Whisper "Terima kasih kerana menonton" atas ekor muzik (30.0s), tiada suara di situ.
- `check.py` + sheet frame mentah: tiada label/caption atas muka/purdah, tiada grafik dalam kotak tengah, semua dalam
  safe zone.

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
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap      # cover.jpg
```
Work dir: scratchpad `work114/` (master1080.mp4, proxy.mp4, sfx/, transcript.json, out/edl.json, out/preview.mp4).
`transcript.json` = IMG_4866, Whisper medium. Render preview ≈ 2.5 min (capture HyperFrames ≈ 1.5 min).

Final: **30.4s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -11.6 LUFS, sudah render (HyperFrames)
