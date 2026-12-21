# Perangkap cicak & lipas, video 6 ("Berita terkini / breaking news TV"): edit plan, preview v1 (HyperFrames)

Source: IMG_4872, iPhone HEVC HLG, 30fps, **30.7s** → Preview v1: **18.4s** (lebih 15s), 720×1280, voice −11.5 LUFS.
Cover `cover.jpg` (1080×1536) · caption `CAPTION.md` · engine copied from `perangkap-cicak-4` (data + theme changed only).
Sudut: **UNDIAN PENONTON → 3 LANGKAH** ("Banyak tak cicak?" → pasang, tarik gam, tabur umpan).

## Peraturan
| Peraturan | Cara |
|---|---|
| > 15s | 18.4s: ucapan dia + end card 2.2s (gambar asal, suara "ambil laju-laju" dibisukan) |
| Tiada harga/promo | buang "Nah ambiklah jual-jual (ambil laju-laju). Okey." 28.58–30.12 |
| Tiada dakwaan / jenama | buang "kurangkan hapuskan ... keturunan-keturunan dia pun" 18.0–27.42; nama umum sahaja |
| Tengah bersih | KEEP_OUT x160–920 y480–1340 kosong; bar di jalur atas kiri, ticker + caption di jalur bawah |
| Muka | HEADS 1 fps (hud+purdah+cermin mata), margin 44px; semua label di kiri kepala |
| Tiada wipe | bar slide dari tepi, glint pada ticker bila potong, punch-in kecil |

## Gaya
Merah `#D6111C`, navy `#0B1D45`, putih, emas `#FFC72C` (butang CTA). Font **Fira Sans Condensed** 600/800/900 + 800 italic
(OFL, lesen dalam `fonts/`, `comp/`, `cover/`). SFX + muzik dijana `sfx.py` (sting, swoosh, blip, ding; bed berita 116bpm).
Label (6 + end card): banner `AMARAN | ● LANGSUNG | Cicak banyak` · poll `UNDIAN | Rumah anda? [Ya, banyak ✓] [Tak]` ·
strap `JAWAPAN | Perangkap cicak & lipas` · strap putih `FAKTA | 1 kotak, banyak isi` · tracker `3 LANGKAH 1 Pasang
2 Tarik gam 3 Tabur umpan` · flash `TERKINI | Cicak & lipas main… → LEKAT!` · end `BELI YANG NI | Perangkap cicak & lipas`
+ `SEKARANG | Tekan beg kuning 🛒`. Ticker (dengan progress bar) atas caption sepanjang video.

## Susunan
| TL | Sumber | Ayat |
|---|---|---|
| 0.0 | 0.24–4.84 (punch 1.06 dari 2.27) | ⭐ HOOK "Banyak tak cicak? Tu dia, cicak banyak, lipas banyak ni dia." |
| 4.6 | 5.12–8.50 | "Perangkap cicak, perangkap lipas. Satu kotak ni ada banyak tau." |
| 8.0 | 8.86–9.70 + 10.53–14.80 | "Lepas tu kita [potong 'dia…'] pasang tu, dia ada gam kat dalam dia. Tarik gam dia tu, tabur dia punya umpan." |
| 13.1 | 15.22–17.66 | "Nanti cicak dengan lipas main, dia lekat kat sini lah." |
| 15.5 | 27.72–28.40 | "Beli yang ni." (CTA, end card mula) |
| 16.2 | 28.40–30.60 bisu | end card |

Belum pasti: "kat sini" = dialek "tang ni" (Whisper medium "tangan ni", large-v3 "tahun ni"/"kat ni"); "Eh" mungkin
melekat pada "Banyak" (tiada jeda untuk dipotong, tak ditulis dalam caption).
Semakan v1 → v1b: masa "Tu dia" & "lekat kat sini" dibetulkan (large-v3 + envelope), blok merah caption kini lompat
serentak dengan perkataan (tiada frame teks hilang), caption "Perangkap cicak, | perangkap lipas." dipecah betul,
"LEKAT!" muncul serta-merta, tag LANGSUNG/AMARAN dibesarkan.

## Render
```
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1
python3 sfx.py <work>/sfx
python3 edit.py <work>/proxy.mp4 transcript.json <work>/sfx <work>/out            # preview (76s)
python3 edit.py <work>/master1080.mp4 transcript.json <work>/sfx <work>/final --final
python3 check.py <work>/out <work>/check.jpg
cd cover && npx --prefix ../comp hyperframes snapshot . --at 0.5 --no-end -o snap   # -> ../cover.jpg (frame.jpg = 8.2s)
```
Work dir: scratchpad `work119/`. Render: penuh 76s + 170s, grafik sahaja 102s + 90s + 82s.

Final: **18.4s**, 1080×1920, 30fps, H.264 SDR (HLG → bt709), -11.5 LUFS, sudah render (HyperFrames)
