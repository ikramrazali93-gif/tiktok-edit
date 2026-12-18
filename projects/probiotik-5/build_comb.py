import json, subprocess, sys
S, W = sys.argv[1], sys.argv[2]
SEGS = [("work126", 4.44, 7.21), ("work127", 12.58, 15.02), ("work127", 32.90, 36.60), ("work126", 0.00, 2.26), ("work131", 2.20, 5.33), ("work131", 19.82, 21.66), ("work126", 13.45, 16.05)]
fc, ins, t = [], [], 0.0
words = []
for i, (w, a, b) in enumerate(SEGS):
    ins += ["-i", f"{S}/{w}/master1080.mp4"]
    fc.append(f"[{i}:v]trim=start={a}:end={b},setpts=PTS-STARTPTS[v{i}];[{i}:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS[a{i}]")
    for seg in json.load(open(f"{S}/{w}/transcript.json")):
        for x in seg["words"]:
            if a - 0.05 <= x["s"] and x["e"] <= b + 0.05:
                words.append(dict(s=round(x["s"] - a + t, 3), e=round(x["e"] - a + t, 3), w=x["w"], p=x["p"], src=f"{w}@{x['s']:.2f}"))
    print(f"{w} {a}-{b} -> comb {t:.2f}-{t + b - a:.2f} (offset {t - a:+.2f})")
    t += b - a
fc.append("".join(f"[v{i}][a{i}]" for i in range(len(SEGS))) + f"concat=n={len(SEGS)}:v=1:a=1[v][a]")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
                f"{W}/master1080.mp4"], check=True)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"{W}/master1080.mp4", "-vf", "scale=720:1280", "-c:v", "libx264",
                "-crf", "20", "-preset", "veryfast", "-c:a", "copy", f"{W}/proxy.mp4"], check=True)
# one segment per kept source line, like the prepared transcripts
segs, cur = [], []
for x in words:
    if cur and (x["s"] - cur[-1]["e"] > 0.6 or cur[-1]["w"].strip()[-1:] in ".?!"):
        segs.append(cur); cur = []
    cur.append(x)
if cur: segs.append(cur)
out = [dict(start=c[0]["s"], end=c[-1]["e"], text="".join(x["w"] for x in c), words=c) for c in segs]
json.dump(out, open(f"{W}/transcript.json", "w"), ensure_ascii=False, indent=1)
with open(f"{W}/words.txt", "w") as f:
    for c in out: f.write(" ".join(f"{x['s']:.2f}|{x['w'].strip()}" for x in c["words"]) + "\n")
print(f"total {t:.2f}s, {len(words)} words")
