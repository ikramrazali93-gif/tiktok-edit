# Siri GoSmell: video infografik TikTok (01–14)

Video infografik 9:16 dengan suara lelaki BM Malaysia, dalam gaya infografik rata (lihat
`../konsep/rujukan-explainer.md`), menggunakan botol GoSmell sebenar (`aset/`).
Video 15 ada dalam `../ketiak-pedih/`.

| Fail | Fungsi |
|---|---|
| `SKRIP-POLITE-GoSmell-01-14.md` | Skrip pengguna (versi sopan); v05 guna 0.00052% |
| `vNN/babak.json` | Babak, teks skrin, suara/sebutan, elemen visual |
| `enjin.py` | Enjin video (gaya, senarai semak, CTA, suara, audio) |
| `ikon.py` | 67 jenis ikon dan pemapar elemen deklaratif |
| `susun_elemen.py` | Visual setiap babak bagi v02–v14 |
| `thumbnail.py`, `jenama.py` | Thumbnail #01–#15, gambar profil, wallpaper |
| `jenama/deskripsi*.md` | Caption + description TikTok |

## Cara jana
```bash
python3 buat.py v02 --suara       # suara latar (CPU, ~5-20 min); semakan perkataan wajib dengan Whisper
python3 buat.py v02 --pratonton   # 540x960 -> v02/build/pratonton.mp4 (~16 s)
python3 buat.py v02 --akhir       # 1080x1920 -> v02/output/gosmell-v02.mp4
./akhir_semua.sh                  # suara + render akhir untuk semua 02-14
```

## Nota sebutan
Perkataan penting (GoSmell, kanser, propylene glycol, deodoran, antiperspiran, 0.00052%) mesti
didengar dengan betul sebelum cubaan suara diterima (`WAJIB` dalam `enjin.py`). Atas permintaan
pengguna, v04 menyebut "deodorant" dan "antiperspirant" dalam bahasa Inggeris, dan v02/v06 juga
"antiperspirant". Teks skrin kekal BM.
