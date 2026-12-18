import json, subprocess, sys
S, W = sys.argv[1], sys.argv[2]
# IMG_6976 = work134, IMG_6977 = work135. Generous handles; edit.py BLOCKS pick the exact cuts (combined times).
SEGS = [("work134", 0.00, 7.20),    # comb  0.00- 7.20  (+0.0)  6976 hook
        ("work135", 0.00, 7.20),    # comb  7.20-14.40  (+7.2)  6977 kereta angkut sampah / bau masih melekat
        ("work135", 7.80, 13.80),   # comb 14.40-20.40  (+6.6)  6977 refresh bau dia / hilang dah
        ("work134", 20.00, 23.00),  # comb 20.40-23.40  (+0.4)  6976 bau-bau kasut
        ("work135", 23.60, 26.80),  # comb 23.40-26.60  (-0.2)  6977 dua botol / sangat berguna
        ("work135", 16.20, 17.60),  # comb 26.60-28.00  (+10.4) 6977 "Tekan beg kuning" (audio only)
        ("work135", 21.40, 24.00)]  # comb 28.00-30.60  (+6.6)  6977 her holding the bottle at the boot (end card, muted)
# hand-checked words in combined time (energy envelope + medium + large-v3)
WORDS = [("Lepas", 0.48, 0.80), ("buang", 0.82, 1.00), ("sampah,", 1.04, 1.50), ("bonet", 1.62, 2.04), ("jadi", 2.08, 2.30),
 ("busuk.", 2.30, 2.82), ("Korang", 3.04, 3.26), ("spray", 3.46, 3.68), ("je", 3.72, 3.86), ("ni.", 3.86, 4.02),
 ("Ya", 4.56, 4.70), ("Allah,", 4.70, 4.94), ("tu", 5.60, 5.72), ("dia", 5.72, 5.88), ("wangi!", 5.90, 6.56),
 ("Kita", 8.02, 8.22), ("ni", 8.28, 8.42), ("kan", 8.42, 8.54), ("guna", 8.58, 8.90), ("kereta", 9.00, 9.32),
 ("ni", 9.36, 9.52), ("untuk", 9.56, 9.70), ("angkut", 9.72, 9.92), ("sampah.", 10.00, 10.26), ("Lepas", 10.68, 10.88), ("tu", 10.88, 11.02), ("bila", 11.02, 11.16),
 ("dah", 11.16, 11.28), ("buang", 11.28, 11.56), ("sampah,", 11.64, 11.92), ("bau", 11.94, 12.10), ("tu", 12.10, 12.20),
 ("masih", 12.22, 12.40), ("melekat", 12.44, 12.70), ("lah,", 12.88, 13.04), ("hampa.", 13.06, 13.60),
 ("Refresh", 17.52, 17.86), ("bau", 17.88, 18.04), ("dia,", 18.08, 18.22), ("hampa.", 18.24, 18.54),
 ("Haa,", 18.76, 19.12), ("hilang", 19.18, 19.56), ("dah.", 19.58, 19.72),
 ("Bau-bau", 20.88, 21.72), ("kasut", 21.78, 22.06), ("semua", 22.24, 22.46), ("dah", 22.46, 22.66), ("hilang.", 22.68, 23.20),
 ("Dua", 23.94, 24.16), ("botol", 24.18, 24.34), ("pun", 24.38, 24.48), ("tak", 24.52, 24.72), ("puas-puas.", 24.76, 25.12),
 ("Sangat", 25.16, 25.48), ("berguna", 25.50, 25.94), ("tau.", 25.98, 26.16),
 ("Tekan", 26.98, 27.22), ("beg", 27.26, 27.34), ("kuning.", 27.38, 27.52)]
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
