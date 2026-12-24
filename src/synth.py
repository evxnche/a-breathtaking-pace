"""The instruments, all made from scratch. Everything is 48 kHz; a beat is 19,200 samples."""
import numpy as np, numba as nb
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; BEAT = 19200; S16 = 4800; BAR = 76800
hz = lambda m: 440.0 * 2 ** ((np.asarray(m, float) - 69) / 12)
rng = np.random.default_rng(1962)
def bp(x, lo, hi, n=2): return sosfilt(butter(n, [lo, hi], "bandpass", fs=SR, output="sos"), x, axis=0)
def hp(x, f, n=2): return sosfilt(butter(n, f, "highpass", fs=SR, output="sos"), x, axis=0)
def lp(x, f, n=2): return sosfilt(butter(n, f, "lowpass", fs=SR, output="sos"), x, axis=0)
def T(s): return np.arange(int(s * SR)) / SR
def noise(n): return rng.standard_normal(int(n))

@nb.njit(fastmath=True, cache=True)
def saw(f, ph):
    """band-limited sawtooth; f is the pitch for every sample"""
    y = np.empty(len(f))
    for i in range(len(f)):
        d = f[i] / 48000.0; ph += d
        if ph >= 1: ph -= 1
        v = 2 * ph - 1
        if ph < d: t = ph / d; v -= t + t - t * t - 1
        elif ph > 1 - d: t = (ph - 1) / d; v -= t * t + t + t + 1
        y[i] = v
    return y
@nb.njit(fastmath=True, cache=True)
def pulse(f, ph, w):
    y = np.empty(len(f))
    for i in range(len(f)):
        d = f[i] / 48000.0; ph += d
        if ph >= 1: ph -= 1
        v = 1.0 if ph < w else -1.0
        if ph < d: t = ph / d; v += t + t - t * t - 1
        elif ph > 1 - d: t = (ph - 1) / d; v += t * t + t + t + 1
        q = ph - w
        if q < 0: q += 1
        if q < d: t = q / d; v -= t + t - t * t - 1
        elif q > 1 - d: t = (q - 1) / d; v -= t * t + t + t + 1
        y[i] = v
    return y
@nb.njit(fastmath=True, cache=True)
def ladder(x, fc, k, drive):
    """four-stage low-pass that can sing (k up to about 3.9), with a gentle overload on the way in"""
    s0 = s1 = s2 = s3 = 0.0; y = np.empty(len(x))
    for i in range(len(x)):
        g = np.tan(np.pi * min(fc[i], 21000.0) / 48000.0); a = 1 / (1 + g); G = g * a
        S = a * (G * G * G * s0 + G * G * s1 + G * s2 + s3); u = np.tanh(drive * x[i] - k[i] * S); u = u / (1 + k[i] * G * G * G * G) * (1 + .5 * k[i])
        v = (u - s0) * G; o = v + s0; s0 = o + v; v = (o - s1) * G; o = v + s1; s1 = o + v; v = (o - s2) * G; o = v + s2; s2 = o + v; v = (o - s3) * G; o = v + s3; s3 = o + v
        y[i] = o
    return y
@nb.njit(fastmath=True, cache=True)
def svf(x, fc, q, mode):
    """moving filter: mode 0 low, 1 band, 2 high"""
    a = b = 0.0; y = np.empty(len(x))
    for i in range(len(x)):
        g = np.tan(np.pi * min(fc[i], 21000.0) / 48000.0); k = 1 / q; h = (x[i] - (g + k) * a - b) / (1 + g * (g + k)); v = g * h; m = v + a; a = m + v; v = g * m; l = v + b; b = l + v
        y[i] = l if mode == 0 else (m if mode == 1 else h)
    return y
def supersaw(notes, n, det=.18, voices=7, spread=.9, f=None):
    """a stack of slightly out of tune saws, wide in stereo"""
    out = np.zeros((n, 2))
    for m in np.atleast_1d(notes):
        for v in range(voices):
            c = (v - (voices - 1) / 2) / ((voices - 1) / 2) if voices > 1 else 0; fr = np.full(n, float(hz(m + det * c * (1 + .15 * rng.standard_normal())))) if f is None else f * 2 ** (det * c / 12)
            s = saw(fr, rng.random()); p = np.clip(.5 + .5 * spread * (c if v % 2 else -c), 0, 1); g = 1 if v == voices // 2 else .72; out[:, 0] += s * g * np.cos(p * np.pi / 2); out[:, 1] += s * g * np.sin(p * np.pi / 2)
    return out / np.sqrt(voices * len(np.atleast_1d(notes)))
def ladder2(x, fc, k, d=1.): fc = np.broadcast_to(np.asarray(fc, float), len(x)).copy(); k = np.broadcast_to(np.asarray(k, float), len(x)).copy(); return np.stack([ladder(x[:, 0].copy(), fc, k, d), ladder(x[:, 1].copy(), fc, k, d)], 1)

# ---- drums
def kick(dirt=2.4, l=.34, f0=47.0):
    t = T(l); f = f0 + 150 * np.exp(-t * 38) + 1400 * np.exp(-t * 330); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, np.exp(-(t - .05) * 8.5)); x += .35 * bp(noise(len(t)), 1800, 7000) * np.exp(-t * 420); x = np.tanh(dirt * x) / np.tanh(dirt); x *= np.minimum(1, (l - t) / .03); return x
def clap(l=.32):
    t = T(l); e = sum(np.where(t >= d, np.exp(-(t - d) * 190), 0) for d in (0, .011, .021)) * .8 + np.where(t >= .03, np.exp(-(t - .03) * 17), 0); L = bp(noise(len(t)), 850, 5200) * e; R = bp(noise(len(t)), 900, 5600) * e; m = bp(noise(len(t)), 900, 2600) * e; return np.stack([m + .45 * L, m + .45 * R], 1) * .55
def snare(l=.24, tone=196.): t = T(l); return np.tanh(1.8 * (np.sin(2 * np.pi * np.cumsum(tone + 90 * np.exp(-t * 60)) / SR) * np.exp(-t * 24) * .8 + hp(noise(len(t)), 1700) * np.exp(-t * 19) * .55))
_M = np.array([205.3, 304.4, 369.6, 522.7, 540.0, 800.0]) * 1.52
def metal(n): return sum(np.sign(np.sin(2 * np.pi * f * np.arange(n) / SR + p)) for f, p in zip(_M, rng.random(6) * 6)) / 6
def hat(l=.05, bright=1.): n = int((l * 3 + .01) * SR); t = np.arange(n) / SR; return hp(.55 * metal(n) + .6 * noise(n), 7600 * bright, 4) * np.exp(-t / l * 1.6) * .5
def crash(l=2.6): n = int(l * SR); t = np.arange(n) / SR; e = np.exp(-t * 2.1) + .6 * np.exp(-t * 14); return np.stack([hp(.3 * metal(n) + .8 * noise(n), 3600, 2) * e, hp(.3 * metal(n) + .8 * noise(n), 3600, 2) * e], 1) * .32
def tom(f, l=.3): t = T(l); return np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(f * (1 + .8 * np.exp(-t * 26))) / SR) * np.exp(-t * 11))
def boom(l=3.2, f=52., g=1.):
    t = T(l); x = np.sin(2 * np.pi * np.cumsum(f * .62 + f * .9 * np.exp(-t * 5) + 260 * np.exp(-t * 60)) / SR) * np.exp(-t * 1.35); x = np.tanh(2.2 * x); n = lp(noise(len(t)), 900) * np.exp(-t * 5) * .5; s = np.stack([x + n, x + lp(noise(len(t)), 900) * np.exp(-t * 5) * .5], 1); return s * g * np.minimum(1, (l - t) / .3)[:, None]
def riser(l, lo=300., hi=11000., tone=True):
    n = int(l * SR); u = np.linspace(0, 1, n); f = lo * (hi / lo) ** (u ** 1.4); a = u ** 2.2; x = np.stack([svf(noise(n), f, 2.2, 1), svf(noise(n), f * 1.03, 2.2, 1)], 1) * a[:, None] * .5
    if tone: s = supersaw([50], n, .3, 5, f=hz(38 + 24 * u ** 1.6)); x += .35 * ladder2(s, 300 + 7000 * u ** 2, 1.2) * (u ** 1.8)[:, None]
    return x
def swell(l=1.6): n = int(l * SR); u = np.linspace(0, 1, n); return crash(l + .1)[:n][::-1] * (u ** 1.5)[:, None] * 1.3

# ---- room
def room(rt=2.4, pre=.018, size=1., bright=.55):
    n = int((rt * 1.15 + pre) * SR); t = np.arange(n) / SR; h = np.zeros((n, 2)); ed = [120, 300, 700, 1500, 3200, 6500, 14000]
    for i in range(6):
        d = rt * [1.1, 1.05, 1, .82, .58, .34][i] * (1 if i < 3 else .6 + bright); b = np.stack([bp(noise(n), ed[i], ed[i + 1]), bp(noise(n), ed[i], ed[i + 1])], 1); h += b * np.exp(-6.91 * t / d)[:, None] * [.8, 1, 1, .85, .6, .35][i]
    p = int(pre * SR); h = np.concatenate([np.zeros((p, 2)), h[:n - p] * np.minimum(1, t[:n - p] / .012)[:, None]]); return h / np.sqrt((h ** 2).sum(0)) * .5
def wet(x, h): x = x if x.ndim > 1 else np.stack([x, x], 1); return np.stack([fftconvolve(x[:, c], h[:, c])[:len(x)] for c in (0, 1)], 1)
def echo(x, d, fb=.45, n=7, tone=3800, cross=True):
    """repeats that bounce left and right and get duller"""
    x = x if x.ndim > 1 else np.stack([x, x], 1); out = np.zeros_like(x); y = x
    for k in range(1, n + 1):
        y = lp(y, tone, 1) * fb; y = y[:, ::-1] if cross else y; s = int(d * k)
        if s >= len(x): break
        out[s:] += y[:len(x) - s]
    return out
def put(bus, x, i, g=1., pan=None):
    i = int(i); x = x if x.ndim > 1 else np.stack([x, x], 1) * (1 if pan is None else np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 1.414)
    if i < 0: x = x[-i:]; i = 0
    m = min(len(x), len(bus) - i)
    if m > 0: bus[i:i + m] += x[:m] * g
def duck(n, hits, depth=.85, rel=.2, hold=.02):
    """the push and pull a kick gives to everything else"""
    g = np.ones(n); L = int((rel + hold) * SR); h = int(hold * SR); c = np.concatenate([np.zeros(h), np.linspace(0, 1, L - h) ** 1.6]); e = 1 - depth * (1 - c)
    for i in hits:
        i = int(i); m = min(L, n - i)
        if m > 0: g[i:i + m] = np.minimum(g[i:i + m], e[:m])
    return g[:, None]
def loud(x, target=None):
    """loudness the way broadcasters measure it (whole-piece, gated), in LUFS"""
    y = sosfilt(np.array([[1.53512485958697, -2.69169618940638, 1.19839281085285, 1, -1.69065929318241, .73248077421585], [1, -2, 1, 1, -1.99004745483398, .99007225036621]]), x, axis=0); b = int(.4 * SR); h = int(.1 * SR); c = np.concatenate([np.zeros((1, 2)), np.cumsum(y ** 2, 0)]); i = np.arange(0, len(x) - b, h); z = ((c[i + b] - c[i]) / b).sum(1); L = -.691 + 10 * np.log10(z + 1e-12); g = z[L > -70]; g = g[-.691 + 10 * np.log10(g) > -.691 + 10 * np.log10(g.mean()) - 10]; return -.691 + 10 * np.log10(g.mean())
def limiter(x, ceil=.89, look=.004, rel=.09):
    n = int(look * SR); p = np.abs(x).max(1); from_ = np.minimum(1, ceil / np.maximum(p, 1e-9)); from scipy.ndimage import minimum_filter1d; m = minimum_filter1d(from_, 2 * n + 1); g = _rel(m, np.exp(-1 / (rel * SR))); w = np.hanning(2 * n + 3)[1:-1]; g = np.convolve(np.pad(g, n, "edge"), w / w.sum(), "valid"); return x * np.minimum(g, m if False else 1)[:, None]
@nb.njit(cache=True)
def _rel(m, a):
    y = np.empty(len(m)); v = 1.0
    for i in range(len(m)):
        v = m[i] if m[i] < v else 1 - (1 - v) * a if 1 - (1 - v) * a < m[i] else m[i]
        y[i] = v
    return y
