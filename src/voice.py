"""Cuts Kennedy's 1962 Rice University speech to the beat.  python voice.py rice.wav out_folder"""
import json, subprocess, sys, os, tempfile
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, stft, istft
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from timeline import SAY, SR, FAST, N, FPS
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); L = SR * N // FPS; voice = np.zeros(L); info = []
def grab(a, b): x, sr = sf.read(src, start=int(a * 48000), stop=int(b * 48000)); return x.mean(1) if x.ndim > 1 else x
def spec(x): return stft(x, SR, nperseg=2048, noverlap=1536)[2]
quiet = np.concatenate([grab(a, b) for a, b in [(120.75, 121.1), (127.15, 127.7), (129.95, 130.25), (152.4, 152.85), (154.8, 155.35), (159.8, 160.3), (195.65, 196.2), (209.75, 210.2), (941.95, 942.5), (965.8, 966.3)]]); noise = np.sqrt((np.abs(spec(quiet)) ** 2).mean(1))[:, None]
def clean(x):
    S = spec(x); P = np.abs(S) ** 2; k = np.ones(5) / 5; P2 = np.apply_along_axis(lambda r: np.convolve(r, k, "same"), 1, P); G = np.sqrt(np.clip(1 - 2.2 * noise ** 2 / (P2 + 1e-12), .06, 1)); G = np.apply_along_axis(lambda r: np.convolve(r, np.ones(3) / 3, "same"), 0, G); return istft(S * G, SR, nperseg=2048, noverlap=1536)[1]
def quicker(x, r):
    with tempfile.TemporaryDirectory() as d:
        sf.write(d + "/a.wav", x, SR, "FLOAT"); subprocess.run(["rubberband", "-q", "-3", "-T", str(r), d + "/a.wav", d + "/b.wav"], check=True); return sf.read(d + "/b.wav")[0]
for k, (t, a, b, words) in enumerate(SAY):
    pre, post = .25, .3; x = clean(grab(a - pre, b + post)); x = x[int((pre - .035) * SR):int((pre + b - a + .13) * SR)]; r = FAST if a > 320 or t < 90 else 1.02; x = quicker(x, r); f0, f1 = int(.02 * SR), int(.1 * SR); x[:f0] *= np.linspace(0, 1, f0); x[-f1:] *= np.linspace(1, 0, f1) ** 1.5
    act = np.sqrt(np.mean(np.sort(x ** 2)[-int(.6 * len(x)):])); x = x * (.11 / act); i = int((t - .035 / r) * SR); voice[i:i + len(x)] += x[:max(0, L - i)]; info.append(dict(t=t, d=round((b - a) / r, 3), words=words))
    if k and info[-2]["t"] + info[-2]["d"] > t + .02: print("overlap", info[-2]["words"], round(info[-2]["t"] + info[-2]["d"] - t, 2), "s into", words)
y = sosfiltfilt(butter(3, 95, "highpass", fs=SR, output="sos"), voice); hi = sosfiltfilt(butter(2, 2600, "highpass", fs=SR, output="sos"), y); y = y + .55 * hi
e = np.sqrt(np.convolve(y ** 2, np.ones(480) / 480, "same") + 1e-9); g = np.minimum(1, (.16 / e) ** .55); g = np.convolve(g, np.hanning(961) / np.hanning(961).sum(), "same"); y = np.tanh(y * g * 1.5) / 1.5; y *= .7 / np.abs(y).max()
sf.write(out + "/voice.wav", y, SR, "FLOAT"); json.dump(info, open(out + "/say.json", "w"), indent=0); print("voice", len(y) / SR, "s,", len(info), "phrases; last word ends", round(info[-1]["t"] + info[-1]["d"], 2))
