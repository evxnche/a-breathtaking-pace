"""Checks the finished film's sound: offset against the pictures, clicks, clipping, silences, left/right balance, and whether the hits land on the cuts."""
import subprocess, sys, json, os
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.expanduser("~/f/src")); import timeline as TL
film = sys.argv[1]; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", film, "-ar", "48000", "/tmp/a.wav"], check=True); a, sr = sf.read("/tmp/a.wav"); m, _ = sf.read(os.path.expanduser("~/f/out/music.wav"))
n = min(len(a), len(m)); print("length", len(a) / sr, "s")
for t in (15, 40, 60, 95): i = int(t * sr); x = m[i:i + sr, 0]; y = a[i - 4800:i + sr + 4800, 0]; c = np.correlate(y, x, "valid"); print(f"  offset at {t} s: {(np.argmax(c) - 4800) / sr * 1000:+.2f} ms")
print("highest peak", round(20 * np.log10(np.abs(a).max()), 2), "dB; samples at full scale:", int((np.abs(a) >= .999).sum()))
s = lambda p, q: 20 * np.log10(np.abs(a[int(p * sr):int(q * sr)]).max() + 1e-9); print(f"silence: 113.62-115.88 s peak {s(113.62, 115.88):.0f} dB; 119.0-120 s peak {s(119.0, 119.98):.0f} dB")
l, r = a[:, 0], a[:, 1]; print("left/right loudness difference", round(20 * np.log10(np.sqrt((l ** 2).mean()) / np.sqrt((r ** 2).mean())), 2), "dB; likeness", round(float(np.corrcoef(l, r)[0, 1]), 2), "; steady offset", round(float(a.mean()), 5))
d = np.abs(np.diff(m, axis=0)).max(1); med = np.convolve(d, np.ones(480) / 480, "same"); j = np.flatnonzero((d > .45) & (d > 14 * med)); print("sudden sample jumps:", len(j), [round(k / sr, 3) for k in j[:12]])
v = subprocess.run(["ffmpeg", "-v", "error", "-i", film, "-vf", "scale=64:36:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout; v = np.frombuffer(v, np.uint8).reshape(-1, 36, 64).astype(float); dv = np.abs(np.diff(v, axis=0)).mean((1, 2)); k = [h * 30 for h in json.load(open(os.path.expanduser("~/f/out/music.json")))["kicks"]]
o = []
for name, p, q in (("first drop", 9, 15), ("second drop", 34, 49), ("last drop", 57, 71)):
    ks = [h for h in k if p * 48 <= h < q * 48]; hit = [h for h in ks if max(dv[max(0, int(round(h)) - 2):int(round(h)) + 1]) > 6]; print(f"{name}: {len(ks)} drum hits, {len(hit)} have a picture change within one frame ({100 * len(hit) / max(1, len(ks)):.0f}%)")
