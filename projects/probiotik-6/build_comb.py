import json, subprocess, sys
S, W = sys.argv[1], sys.argv[2]
SEGS = [("work129", 0.00, 7.50), ("work125", 19.50, 21.7667), ("work125", 8.6333, 10.5667), ("work127", 26.80, 28.6333),
        ("work129", 12.90, 16.40)]
# hand-checked words in combined time (energy envelope + medium + large-v3 cut tests)
WORDS = [("Saya", 0.00, 0.14), ("ada", 0.16, 0.30), ("pesanan", 0.32, 0.68), ("mesra", 0.70, 1.14), ("sikit", 1.16, 1.44),
 ("untuk", 1.46, 1.78), ("siapa-siapa", 1.80, 2.44), ("yang", 2.46, 2.68), ("rajin", 2.70, 3.02), ("add", 3.04, 3.18),
 ("to", 3.28, 3.42), ("cart", 3.48, 3.74), ("tu", 3.80, 4.02), ("kan?", 4.08, 4.62),
 ("Jangan", 5.22, 5.58), ("simpan", 5.60, 5.90), ("kat", 5.92, 6.06), ("troli,", 6.08, 6.54), ("terus", 6.60, 6.94),
 ("check", 6.96, 7.16), ("out.", 7.18, 7.48),
 ("Probiotik", 9.89, 10.39), ("ni", 10.51, 10.63), ("sangat-sangat", 10.65, 11.37), ("bagus.", 11.40, 11.69),
 ("Dia", 11.72, 12.00), ("ada", 12.02, 12.30), ("halal.", 12.32, 13.10)]
fc, ins, t = [], [], 0.0
for i, (w, a, b) in enumerate(SEGS):
    ins += ["-i", f"{S}/{w}/master1080.mp4"]
    fa, fb = round(a * 30), round(b * 30)          # frame-exact cuts (30 fps sources) so audio and video stay locked
    fc.append(f"[{i}:v]trim=start_frame={fa}:end_frame={fb},setpts=PTS-STARTPTS[v{i}];"
              f"[{i}:a]aresample=48000,atrim=start_sample={fa * 1600}:end_sample={fb * 1600},asetpts=PTS-STARTPTS[a{i}]")
    print(f"{w} {a}-{b} -> comb {t:.4f}-{t + b - a:.4f} (offset {t - a:+.4f})")
    t += b - a
fc.append("".join(f"[v{i}][a{i}]" for i in range(len(SEGS))) + f"concat=n={len(SEGS)}:v=1:a=1[v][a]")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
                f"{W}/master1080.mp4"], check=True)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"{W}/master1080.mp4", "-vf", "scale=720:1280", "-c:v", "libx264",
                "-crf", "20", "-preset", "veryfast", "-c:a", "copy", f"{W}/proxy.mp4"], check=True)
segs, cur = [], []
for w, s, e in WORDS:
    x = dict(w=" " + w, s=s, e=e, p=1.0)
    if cur and (s - cur[-1]["e"] > 0.6 or cur[-1]["w"].strip()[-1:] in ".?!"):
        segs.append(cur); cur = []
    cur.append(x)
segs.append(cur)
out = [dict(start=c[0]["s"], end=c[-1]["e"], text="".join(x["w"] for x in c), words=c) for c in segs]
json.dump(out, open(f"{W}/transcript.json", "w"), ensure_ascii=False, indent=1)
with open(f"{W}/words.txt", "w") as f:
    for c in out: f.write(" ".join(f"{x['s']:.2f}|{x['w'].strip()}" for x in c["words"]) + "\n")
print(f"total {t:.4f}s")
