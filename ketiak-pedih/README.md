# Video 15: Ketiak Pedih Lepas Deodoran? (infografik)

Video infografik 35.5 saat (klip IMG_6970) dalam gaya infografik rata (rujukan ByteOn, lihat
`../konsep/rujukan-explainer.md`): latar biru langit, aksen hijau limau, senarai semak kemajuan
di atas (??? → ✓), ikon rata yang "pop", teks utama dengan kata kunci dalam kotak hijau, dan
peralihan sapuan diagonal.

| # | Masa | Babak | Teks utama |
|---|---|---|---|
| 1 | 0–4s | Hook | KETIAK PEDIH LEPAS DEODORAN? |
| 2 | 4–7s | Punca | MUNGKIN SEBAB ALKOHOL |
| 3 | 7–12s | Kesan pada kulit | BOLEH SERAP KELEMBAPAN KULIT (pedih · kering · ruam) |
| 4 | 12–16s | Ada di mana? | ALKOHOL BIASA ADA DALAM 4 PRODUK |
| 5 | 16–22s | Kulit sensitif? | SEMAK SENARAI BAHAN (kesan berbeza ikut individu) |
| 6 | 22–29s | Tips utama | BACA LABEL DULU |
| 7 | 29–35.5s | CTA | BAHAN RINGKAS, TAK MENGELIRUKAN · GoSmell · Klik link di bawah |

Teks dan masa babak ada dalam `babak.json`. Ayat ditulis "boleh menyebabkan", bukan "pasti",
selari dengan skrip.

```bash
python3 audio.py               # muzik sementara + bunyi pop -> build/audio.wav
python3 video.py --pratonton   # 540x960 -> build/pratonton-ketiak-pedih.mp4
python3 video.py --akhir --audio <audio IMG_6970>   # 1080x1920 -> output/ketiak-pedih.mp4
```
