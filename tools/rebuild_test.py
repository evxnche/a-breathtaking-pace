"""Draws chosen moments with the packed materials only and compares them with the finished film.   rebuild_test.py film first last step"""
import os, subprocess, sys, numpy as np
sys.path.insert(0, os.environ["FILM"] + "/src"); from film import *
f0, a, b, st = sys.argv[1], *map(int, sys.argv[2:5]); fs = list(range(a, b, st)); w, h = 480, 270
p = subprocess.run(["ffmpeg", "-v", "error", "-i", f0, "-vf", "select='" + "+".join(f"eq(n,{f})" for f in fs) + f"',scale={w}:{h}:flags=area", "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout; T = np.frombuffer(p, np.uint8).reshape(-1, h, w, 3).astype(float); D = []
with torch.no_grad():
    for k, f in enumerate(fs):
        x = F.interpolate(shoot(f)[None].float(), (h, w), mode="area")[0].permute(1, 2, 0).cpu().numpy(); D.append((round(float(np.abs(x - T[k]).mean()), 2), f))
print(ROOT, len(D), "moments; average difference", round(sum(d for d, _ in D) / len(D), 2), "of 255; furthest", sorted(D)[-6:])
