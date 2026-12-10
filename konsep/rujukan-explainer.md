# Konsep rujukan: video explainer pendek (9:16)

Dianalisis daripada 4 video Facebook yang dikongsi pengguna (Dis 2026). Semuanya 1080×1920, 30fps.

| # | Video | Tempoh | Gaya visual | Bahasa / rentak |
|---|---|---|---|---|
| 1 | Tinfoil Goy: "13 years to undo 1 midnight flight" | 1:58 | Kartun lukisan tangan, latar warna rata yang bertukar setiap shot, watak narator berulang (topi aluminium), tangkapan skrin tajuk berita sebagai bukti | EN, ~194 perkataan/min, 48 potongan (purata 2.4s/shot) |
| 2 | ByteOn: kayu rambutan untuk BBQ | 2:09 | Infografik 2D rata (biru langit + hijau limau), satu latar berterusan, ikon muncul/hilang, **senarai semak di atas** (AROMA ✓ PADAT ✓ KERING ✓ …) | BM santai ("kau"), ~150 perkataan/min |
| 3 | SATV: "Free aircon from a pipe in the ground" | 0:55 | 3D realistik, keratan rentas tanah, label data bercahaya (28°C, 35°C), zarah panas/sejuk mengalir dalam paip | EN, ~195 perkataan/min, padat |
| 4 | Naratif Dunia: panel solar | 3:43 | 3D low-poly kampung, **cip garis masa** (MALAM 1, HARI 2, MINGGU 3), **kad "X-RAY"** dengan kiraan, **cop "ITULAH …"** untuk istilah | BM santai ("korang", "ha", "so"), ~116 perkataan/min dengan jeda dramatik |

## Corak yang sama dalam semua video
1. **Hook 2–3 saat pertama**: situasi konkrit atau kenyataan mengejutkan, bukan pengenalan.
   - "Free aircon from a pipe in your yard."
   - "Bila pokok rambutan ditebang, ramai buang kayunya. Tapi ada orang jual…"
   - "Pasang 8 panel… tak ada bil langsung. Tapi malam pertama, pukul 3 pagi, inverter mati."
2. **Satu ayat = satu visual.** Visual bertukar atau beranimasi setiap 2–3 saat mengikut narasi, jadi
   tiada saat yang "kosong".
3. **Sari kata besar, 1–3 perkataan**, dengan kata kunci diserlahkan (warna atau kotak).
4. **Struktur**: hook → masalah/kejutan → penerangan berperingkat → kesilapan biasa / mitos →
   langkah praktikal → **penutup yang memanggil semula hook** ("13 years… to undo one midnight flight",
   "Free shade, straight from the ground").
5. **Peranti ulangan** supaya penonton rasa ada kemajuan:
   - senarai semak yang bertanda ✓ (video 2)
   - "Itulah <istilah>" selepas setiap pelajaran (video 4)
   - cip masa yang bergerak: Malam 1 → Hari 2 → Minggu 3 → Bulan 3 (video 4)
6. **Data dipaparkan, bukan sekadar disebut**: label suhu, kiraan kWh, angka harga.
7. **Nada santai dan yakin**, ayat pendek, sedikit sinis/lucu ("For a woman too sick to stand trial,
   she was remarkably good at errands").
8. **Bukti/kredibiliti**: tangkapan skrin berita, "Scientists in Cebu actually tested this", lokasi sebenar.

## Corak formula video 4 (sesuai untuk topik "cara buat / tips")
Untuk setiap pelajaran: **tindakan/kesilapan → akibat → sebab (kad data) → cara betul → "Itulah <istilah>."**
Kemudian cip masa bergerak ke peringkat seterusnya. Penutupnya menunjukkan hasil akhir yang berjaya.

## Apa yang boleh dihasilkan dalam projek ini
- **Boleh dibuat dengan baik (Skia 2D):** gaya infografik rata (video 2), kartun/garis (video 1, lihat
  `karung-beras/`, `bersedia/`), isometrik 2.5D ringkas, kad data, cip garis masa, senarai semak,
  cop istilah, sari kata kinetik.
- **Tidak realistik di sini:** 3D penuh seperti video 3 & 4 (perlukan enjin 3D/GPU). Alternatifnya ialah
  ilustrasi isometrik 2.5D yang meniru rasa low-poly.
- Suara: suara lelaki Malaysia (`bersedia/suara_lelaki.py`), Google TTS, atau suara latar pengguna sendiri.
