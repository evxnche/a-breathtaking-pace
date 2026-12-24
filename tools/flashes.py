"""Which seconds of the film flash more than three times over more than a quarter of the picture (the broadcast safety rule)?"""
import subprocess, sys
import numpy as np
p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", sys.argv[1], "-vf", "scale=160:90:flags=area,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE); a = np.frombuffer(p.stdout.read(), "u1").reshape(-1, 90, 160); L = (a / 255.) ** 2.2; n = len(a); fps = 30
B = L.reshape(n, 9, 10, 16, 10).mean((2, 4)); state = np.zeros(B.shape[1:]); ext = B[0].copy(); hits = np.zeros((n,) + B.shape[1:], bool)
for i in range(1, n):
    f = (state <= 0) & (B[i] - ext >= .1) & (ext < .8); g = (state >= 0) & (ext - B[i] >= .1) & (B[i] < .8); hits[i] = f | g; ext = np.where(f | g, B[i], np.where(state > 0, np.maximum(ext, B[i]), np.where(state < 0, np.minimum(ext, B[i]), ext))); state = np.where(f, 1, np.where(g, -1, state))
c = np.cumsum(hits.astype(int), 0); s = np.array([(((c[min(n - 1, i + fps)] - c[i]) / 2.) > 3).mean() for i in range(0, n, fps)]); over = np.flatnonzero(s > .25); runs = []
for k in over: runs[-1].append(int(k)) if runs and k == runs[-1][-1] + 1 else runs.append([int(k)])
print("seconds over the limit:", len(over), "of", n // fps, " ", ", ".join(f"{r[0]}-{r[-1] + 1}s" for r in runs))
