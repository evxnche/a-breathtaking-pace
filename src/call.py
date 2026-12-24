"""NASA's launch call, the engines and the crowd, laid on the film's clock.  python call.py folder_with_recordings out_folder"""
import os, subprocess, sys, json
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from timeline import CALL, SR, N, FPS
src, out = sys.argv[1:3]; L = SR * N // FPS
def cut(f, a, d, pan="pan=mono|c0=c0"):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(d), "-i", os.path.join(src, f), "-af", pan, "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32).astype(float)
y = np.zeros(L); info = []
for t, a, b, w in CALL:
    x = cut("Program_LOS.m4a", a - .02, b - a + .06); n = len(x); f0, f1 = int(.008 * SR), int(.05 * SR); x[:f0] *= np.linspace(0, 1, f0); x[-f1:] *= np.linspace(1, 0, f1); x = sosfiltfilt(butter(2, 110, "highpass", fs=SR, output="sos"), x); act = np.sqrt(np.mean(np.sort(x ** 2)[-int(.6 * n):])); i = int((t - .02) * SR); y[i:i + n] += x * .12 / act; info.append(dict(t=t, d=round(b - a, 3), words=w))
sf.write(out + "/call.wav", np.tanh(y * 1.4) / 1.4, SR, "FLOAT"); json.dump(info, open(out + "/call.json", "w"), indent=0)
# engines: one microphone beside the pad, one far away across the water, as the two sides of the picture
def lev(x): return x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * .1
a = cut("Pad_CS2.wav", 466, 30); b = cut("Causeway.wav", 508, 30); n = min(len(a), len(b)); sf.write(out + "/roar.wav", np.stack([lev(a[:n]), lev(b[:n])], 1), SR, "FLOAT")
c = cut("Jetty_Park_Banana_Creek.m4a", 20190, 60, "pan=mono|c0=c1"); d = cut("Jetty_Park_Banana_Creek.m4a", 20190.021, 60, "pan=mono|c0=c1"); n = min(len(c), len(d)); sf.write(out + "/crowd.wav", np.stack([lev(c[:n]), lev(d[:n])], 1), SR, "FLOAT")
h = SR
for nm in ("roar", "crowd"):
    x = sf.read(out + f"/{nm}.wav")[0][:, 0]; print(nm, [round(float(20 * np.log10(np.sqrt(np.mean(x[k:k + h] ** 2)) + 1e-9)), 0) for k in range(0, len(x) - h, h)])
