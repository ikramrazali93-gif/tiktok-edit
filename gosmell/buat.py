"""Buat video siri GoSmell.

  python3 buat.py v01 --suara       # jana suara latar lelaki (lambat, ~10-20 minit di CPU)
  python3 buat.py v01 --sheet       # satu bingkai bagi setiap babak -> v01/build/sheet.png
  python3 buat.py v01 --pratonton   # 540x960 + audio -> v01/build/pratonton.mp4
  python3 buat.py v01 --akhir       # 1080x1920 -> v01/output/<folder>.mp4
"""
import argparse
from pathlib import Path

import enjin

ap = argparse.ArgumentParser()
ap.add_argument("video")
g = ap.add_mutually_exclusive_group(required=True)
for f in ("--suara", "--sheet", "--pratonton", "--akhir"):
    g.add_argument(f, action="store_true")
a = ap.parse_args()
folder = Path(__file__).parent / a.video
if a.suara:
    enjin.gen_suara(enjin.Video(folder))
v = enjin.Video(folder)
v.build.mkdir(exist_ok=True)
if a.sheet:
    from PIL import Image
    times = [s + (e - s) * 0.8 for s, e in zip(v.starts, v.ends)]
    sheet = Image.new("RGB", (270 * len(times), 480))
    for i, t in enumerate(times):
        sheet.paste(Image.fromarray(v.render(t, 0.25)[:, :, :3]), (i * 270, 0))
    sheet.save(v.build / "sheet.png")
    print(v.build / "sheet.png")
if a.pratonton or a.akhir:
    enjin.gen_audio(v, v.collect_pops())
    if a.pratonton:
        out = v.build / "pratonton.mp4"
        v.encode(out, 0.5, v.build / "audio.wav", "23")
    else:
        (folder / "output").mkdir(exist_ok=True)
        out = folder / "output" / f"gosmell-{a.video}.mp4"
        v.encode(out, 1.0, v.build / "audio.wav", "18")
    print(out)
