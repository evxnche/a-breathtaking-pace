"""The score: every sound here is made from scratch except the voices, the engines and the crowd.
python music.py audio_folder out.wav [stems_folder]"""
import json, os, sys
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import *
import timeline as TL
A, OUT = sys.argv[1:3]; STEMS = sys.argv[3] if len(sys.argv) > 3 else None
L = 120 * SR; E8 = BEAT // 2
P = lambda b, q=0.: int(round((b * 4 + q) * BEAT))                  # bar, beat -> sample
Z = lambda n=L: np.zeros((int(n), 2))
db = lambda d: 10 ** (d / 20)
st = lambda x: x if x.ndim > 1 else np.stack([x, x], 1)
def pan(x, p): return np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1) * 1.414
def level(x, lufs):
    """bring a part to a chosen loudness, measured only where it plays"""
    return x * db(lufs - loud(x)) if np.abs(x).max() > 1e-7 else x

# ---- harmony, one name per bar
V = dict(Dm=[50, 57, 62, 65, 69, 74], Bb=[46, 53, 62, 65, 70, 74], F=[53, 60, 65, 69, 72, 77], C=[48, 55, 64, 67, 72, 76], D=[50, 57, 62, 66, 69, 74], Gm=[43, 55, 62, 67, 70, 74])
R = dict(Dm=26, Bb=34, F=29, C=36, D=26, Gm=31)
SEQ = "Dm Dm Dm Dm Dm Dm Dm Bb C | Dm Bb F C Bb C | Dm Dm Bb Bb F F C C Dm Dm Bb Bb F F C C Bb C | Dm | Dm Bb F C Dm Bb F C Bb F C Dm Bb F C | Dm Dm Bb Bb C C D D | Dm Bb F C Dm Bb Gm Bb C Dm Bb F C C | Dm Dm Dm Dm".replace("|", "").split()
assert len(SEQ) == 75
sh = lambda b: 2 if b >= TL.DROPC else 0                            # the last drop sits a whole tone higher
ch = lambda b: [m + sh(b) for m in V[SEQ[b]]]
rt = lambda b: R[SEQ[b]] + sh(b)

# ---- helpers that play whole passages
def seq(notes, s=S16, gate=.75, acc=None, glide=0.):
    n = len(notes) * s; f = np.empty(n); a = np.zeros(n); age = np.ones(n); ac = np.ones(n); last = next((m for m in notes if m is not None), 45); t = np.arange(s)
    for i, m in enumerate(notes):
        j = slice(i * s, i * s + s)
        if m is None: f[j] = hz(last); age[j] = 1; continue
        f[j] = hz(last + (m - last) * np.minimum(1, t / max(1, glide * SR))) if glide else hz(m)
        g = int(s * gate); a[j] = np.minimum(1, t / 90.) * np.where(t < g, 1, np.maximum(0, 1 - (t - g) / 260.)); age[j] = t / SR; ac[j] = acc[i % len(acc)] if acc else 1; last = m
    return f, a, age, ac
def curve(b0, b1, *v):
    """a value that moves smoothly through the given points between two bars"""
    n = P(b1) - P(b0); return np.interp(np.linspace(0, len(v) - 1, n), range(len(v)), v)
def gcurve(b0, b1, *v): return np.exp(curve(b0, b1, *np.log(v)))

PAT = [0, 0, 12, 0, 0, 12, 0, 0, 12, 0, 0, 12, 0, 12, 0, 12]
def bass(b0, b1, fc, env=900, k=1.7, pat=PAT, gate=.7, up=12):
    """the running sixteenth-note bass"""
    notes = [rt(b) + up + q if q is not None else None for b in range(b0, b1) for q in pat]; f, a, age, ac = seq(notes, gate=gate, acc=[1, .72, .9, .7]); n = len(f); x = .7 * saw(f, .1) + .5 * pulse(f * .5, .3, .5) + .3 * pulse(f * 1.003, .6, .3); cut = np.broadcast_to(fc, n) + env * ac * np.exp(-age / .045); y = ladder(x * a * ac, cut, np.full(n, k), 1.5); return y
def sub(b0, b1, pulse_=True):
    n = P(b1) - P(b0); f = np.concatenate([np.full(BAR, hz(rt(b) if rt(b) > 27 else rt(b) + 0)) for b in range(b0, b1)]); p = np.sin(2 * np.pi * np.cumsum(f) / SR); t = np.arange(n) % E8 / E8; a = np.minimum(1, t * 40) * np.where(t > .9, (1 - t) / .1, 1) if pulse_ else 1; return np.tanh(1.5 * p) * a
def pump(b0, b1, hi, rate=2, lo=230, k=1.15, shape=1.5, det=.16, up=0):
    """chords that open and are snatched away again, over and over: the engine of the drops"""
    x = np.concatenate([supersaw([m + up for m in ch(b)], BAR, det) for b in range(b0, b1)]); n = len(x); s = BEAT // rate; t = np.arange(n) % s / s; hi = np.broadcast_to(hi, n); fc = lo * (hi / lo) ** (t ** shape); a = (.12 + .88 * t ** .7) * np.minimum(1, (1 - t) * s / 200.); y = ladder2(x, fc, k, 1.1) * a[:, None]; return y + .22 * hp(x, 2500) * (a * t ** 2)[:, None]
def pad(b0, b1, fc, k=.5, up=0, det=.22, voices=5):
    n = P(b1) - P(b0); x = Z(n)
    for b in range(b0, b1):
        c = supersaw([m + up for m in ch(b)], BAR + 9600, det, voices); e = np.minimum(1, np.arange(len(c)) / 9600.); e = e * np.minimum(1, (len(c) - np.arange(len(c))) / 9600.); put(x, c * e[:, None], (b - b0) * BAR)
    return ladder2(x, np.broadcast_to(fc, n), k)
def choir(b0, b1, up=12, vow=(620, 1150, 2850)):
    """a wordless choir: detuned voices sung through mouth-shaped filters"""
    n = P(b1) - P(b0); x = Z(n); vib = 1 + .0045 * np.sin(2 * np.pi * 5.1 * np.arange(n + 9600) / SR)
    for b in range(b0, b1):
        for m in ch(b)[1:5]:
            c = supersaw([m + up], BAR + 9600, .13, 6, f=hz(m + up) * vib[:BAR + 9600]); e = np.minimum(1, np.arange(len(c)) / 11000.) * np.minimum(1, (len(c) - np.arange(len(c))) / 9600.); put(x, c * e[:, None], (b - b0) * BAR)
    return sum(g * bp(x, f / 1.13, f * 1.13, 1) for g, f in zip((1, .55, .3), vow)) + .05 * hp(x, 3500)
UP = [0, 2, 3, 5, 4, 3, 2, 5, 3, 4, 5, 2, 3, 5, 4, 2]
def arp(b0, b1, fc=2600, up=12, pat=UP, dec=.09, w=.35, s=S16):
    """quick plucked notes running through the chord"""
    notes = [ch(b)[pat[i % len(pat)]] + up for b in range(b0, b1) for i in range(BAR // s)]; f, a, age, ac = seq(notes, s, .92, acc=[1, .6, .8, .6]); n = len(f); x = pulse(f, .2, w) + .5 * saw(f * 1.004, .5); y = ladder(x * a * np.exp(-age / dec) * ac, np.broadcast_to(fc, n) * (.35 + .65 * np.exp(-age / .06)), np.full(n, 1.2), 1.); return y
def lead(b0, tunes, fc=3400, up=0, octave=.35):
    """the tune.  a dot holds nothing, a dash holds the note"""
    names = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11); notes, hold = [], []
    for w in " ".join(tunes).split():
        if w == ".": notes.append(None); hold.append(0)
        elif w == "-": notes.append(notes[-1]); hold.append(1)
        else: notes.append(names[w[0]] + (1 if "#" in w else -1 if w[1] == "b" else 0) + 12 * (int(w[-1]) + 1) + sh(b0) + up); hold.append(0)
    s = E8; n = len(notes) * s; f, a, age, _ = seq(notes, s, .93, glide=.028)
    for i, h in enumerate(hold):
        if h: j = i * s; a[j - 700:j + 200] = 1; age[j:j + s] = age[j - 1] + np.arange(s) / SR; f[j:j + s] = hz(notes[i])
    vib = 1 + .006 * np.sin(2 * np.pi * 5.6 * np.arange(n) / SR) * np.clip((age - .12) / .2, 0, 1); f = f * vib; o = []
    for d in (-.09, .09): x = .55 * saw(f * 2 ** (d / 12), .3) + .4 * pulse(f * 2 ** (-d / 12), .1, .42) + octave * saw(f * 2 * 2 ** (d / 24), .7); o.append(ladder(x * a, fc * (.75 + .9 * np.exp(-age / .12)), np.full(n, .9), 1.2))
    return np.stack([.75 * o[0] + .35 * o[1], .35 * o[0] + .75 * o[1]], 1)
def acid(b0, b1, fc, k=3.35, up=24):
    """a squelching line for the machines"""
    pt = [0, 0, 12, 0, 15, 0, 12, 10, 0, 7, 12, 0, 3, 12, 0, 10]; notes = [rt(b) + up + q for b in range(b0, b1) for q in pt]; f, a, age, ac = seq(notes, gate=.6, acc=[1, .55, .8, .6, 1.1, .6, .7, .9], glide=.012); n = len(f); return ladder(saw(f, .1) * a * ac, np.broadcast_to(fc, n) * (.5 + 2.2 * ac * np.exp(-age / .06)), np.full(n, k), 2.2)

# ---- small real-world noises, also made here
def ping(fs, l, dec, g=None): t = T(l); return sum((g[i] if g else 1) * np.sin(2 * np.pi * f * t + i) * np.exp(-t * dec * (1 + .25 * i)) for i, f in enumerate(fs)) / len(fs)
def tick(hi=True): t = T(.06); return ping([1850, 2790, 5200] if hi else [1290, 2060, 4100], .06, 95, [1, .6, .3]) + .25 * hp(noise(len(t)), 5000) * np.exp(-t * 700)
def flint():
    t = T(.7); x = bp(noise(len(t)), 1800, 9000) * (np.exp(-t * 75) + .5 * np.where(t > .028, np.exp(-(t - .028) * 60), 0)) * 1.2 + ping([2130, 3390, 5180, 7420], .7, 42) * .9; c = np.zeros(len(t)); k = (rng.random(70) ** 1.8 * .55 * SR).astype(int); c[k] = rng.random(70) * np.exp(-k / SR * 5); return x + hp(c, 3000) * 1.6 + ping([92], .7, 26) * .8
def chuff(l=.2): t = T(l); return bp(noise(len(t)), 260, 2600) * np.minimum(1, t / .012) * np.exp(-t * 15) + .5 * ping([74], l, 18)
def ring(l=.75): t = T(l); k = (np.arange(0, l, 1 / 23.) * SR).astype(int); x = np.zeros(len(t)); a = ping([1040, 2650, 4210], .09, 28); b = ping([1310, 3290, 5010], .09, 28); [put_mono(x, a if i % 2 else b, j) for i, j in enumerate(k)]; return x
def put_mono(x, y, i): m = min(len(y), len(x) - i); x[i:i + m] += y[:m] if m > 0 else 0
def motor(l, f0, f1): n = int(l * SR); f = np.geomspace(f0, f1, n); x = pulse(f, .1, .22) + .6 * saw(f * .5, .3); return ladder(x, np.linspace(500, 1500, n), np.full(n, 1.), 2.) * np.minimum(1, np.arange(n) / 2400) * np.minimum(1, (n - np.arange(n)) / 2400)
def fuzz(l): n = int(l * SR); return hp(noise(n), 1500) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 60 * np.arange(n) / SR))) * np.minimum(1, (n - np.arange(n)) / 1200)
def zap(l): n = int(l * SR); g = np.repeat(rng.random(n // 480 + 1) > .45, 480)[:n]; x = saw(np.full(n, 119.), .2); return hp(np.tanh(3 * x) + .7 * noise(n) * g, 1200) * (.3 + .7 * g)
def geiger(l, r0, r1): n = int(l * SR); x = np.zeros(n); u = rng.random(n); x[u < np.linspace(r0, r1, n) / SR] = 1; return hp(np.convolve(x, ping([3100, 5200], .006, 900), "same"), 1500)
def press(): t = T(.4); return ping([417, 1132, 1893, 3127, 4710], .4, 24) + .9 * ping([68], .4, 14) + .4 * bp(noise(len(t)), 700, 6000) * np.exp(-t * 50)
def key(): t = T(.045); return bp(noise(len(t)), 1500, 8000) * np.exp(-t * 190) + ping([2480, 3900], .045, 130) * .6
def beep(l, f=1174.7): n = int(l * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * f * t) * np.minimum(1, np.minimum(t / .003, (l - t) / .003))
def modem(b): n = P(1); x = np.zeros(n); q = rng.integers(0, 4, 32); f = np.repeat(np.array([1200, 1800, 2400, 3000])[q], n // 32); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def whoosh(l=.7, lo=500, hi=5000, d=1): n = int(l * SR); u = np.linspace(0, 1, n); x = svf(noise(n), lo * (hi / lo) ** np.sin(np.pi * u), 1.4, 1) * np.sin(np.pi * u) ** 2; p = d * (2 * u - 1); return np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1)
def bell(m, l=1.6): t = T(l); f = float(hz(m)); return np.sin(2 * np.pi * f * t + 2.2 * np.exp(-t * 5) * np.sin(2 * np.pi * 3.5 * f * t)) * np.exp(-t * 3.2) + .3 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 5)

CAVE, HALL, PLATE = room(4.6, .03, bright=.2), room(2.7, .02, bright=.6), room(1.3, .008, bright=.9)
K, K2, CL, SN, HC, HO, CR = kick(), kick(3.2, .2, 52), clap(), snare(), [hat(.028) for _ in range(6)], [hat(.13) for _ in range(4)], crash()
B = {k: Z() for k in "kick sub bass chords arp lead pad choir drums hats fx foley bells".split()}
HITS = []                                                         # every kick, for the push and pull and for the picture
def kicks(b, qs, g=1., snd=None):
    for q in qs: put(B["kick"], K if snd is None else snd, P(b, q), g); HITS.append(P(b, q))
def claps(b, qs=(1, 3), g=1.):
    for q in qs: put(B["drums"], CL, P(b, q), g); put(B["drums"], SN, P(b, q), g * .5)
def hats(b, closed=True, opened=True, g=1.):
    for i in range(16):
        if i % 4 == 2 and opened: put(B["hats"], HO[i // 4], P(b, i / 4), .9 * g, .15)
        elif closed: put(B["hats"], HC[i % 6], P(b, i / 4), (.75 if i % 2 == 0 else .45) * g, -.25 if i % 2 else .25)
def roll(b0, q0, b1, q1, steps=(4, 8), g0=.25, g1=1.):
    """a snare roll that doubles its speed as it goes"""
    a, z = P(b0, q0), P(b1, q1); seg = np.linspace(a, z, len(steps) + 1)
    for s, x, y in zip(steps, seg[:-1], seg[1:]):
        d = BEAT / s * 1.
        for i in np.arange(x, y - 1, d): u = (i - a) / (z - a); put(B["drums"], SN, i, (g0 + (g1 - g0) * u) * (.8 + .2 * (int((i - a) / d) % 2 == 0)), .3 * np.sin(i / 9000.))
def go(b, x, bus, g=1., q=0.): put(B[bus], st(x), P(b, q), g)

def groove(b, first=False, openhat=True, clapg=1.): kicks(b, range(4)); claps(b, g=clapg); hats(b, True, openhat)
TUNE = ["A5 - A5 G5 - F5 . E5", "F5 - - D5 - F5 . G5", "A5 - - C6 - A5 . G5", "G5 - E5 - G5 - A5 -"]

def s_open():
    """opening: a stone, a spark, a cave"""
    for t, g in ((0.0, .8), (.4, 1.)): put(B["foley"], flint(), t * SR, g, -.2 if t else .2)
    go(0, pad(0, 9, gcurve(0, 9, 110, 130, 190, 420, 1500)[:P(9)], .7, 0, .1, 5) * curve(0, 9, .25, .5, .6, .8, 1.)[:, None], "pad"); go(0, pad(0, 9, gcurve(0, 9, 90, 120, 200, 380), .3, -12, .06, 3) * curve(0, 9, .3, .7, 1, 1.)[:, None], "pad", .9)
    for b, q, g in ((0, 1, .5), (2, 2, .55), (4, 0, .7), (5, 0, .6), (6, 0, .75), (7, 0, .8), (7, 2, .7), (8, 0, .85), (8, 1, .75), (8, 2, .85)): go(b, boom(1.8, 48), "fx", g * .55, q)
    for i in range(P(3, 3), P(8, 3), BEAT): put(B["foley"], tick(((i - P(3, 3)) // BEAT) % 2 == 0), i, .5, .1)
    for i in range(P(6), P(8, 3), E8): put(B["foley"], tick(False), i + E8 // 2 * 0, .22, -.3)
    for i in range(P(8), P(8, 3), S16): put(B["foley"], tick(True), i, .25, .3)
    for i in range(16): put(B["foley"], key(), P(2, 2) + i * BEAT // 5, .2 + .02 * i, np.sin(i))     # "and how fast we have come": a flicker of everything to come
    go(2, swell(.9), "fx", .4, 2.); go(3, boom(2.2, 50), "fx", .5, 2.6)
    y = bass(4, 9, gcurve(4, 9, 130, 170, 260, 520, 1500), curve(4, 9, 30, 200, 700), 1.5); go(4, y * curve(4, 9, .1, .45, .7, 1), "bass"); y = arp(5, 9, gcurve(5, 9, 500, 900, 2400)); go(5, y * curve(5, 9, .0, .5, 1), "arp", .8)
    go(4, choir(4, 9) * curve(4, 9, .1, .6, 1.)[:, None], "choir", .8)
    go(7, riser(2.8), "fx", .55, 0); roll(7, 2, 8, 3, (2, 4, 8), .1, .6); go(8, swell(1.1), "fx", .6, .25)

def s_dropa():
    """first drop: circles"""
    for b in range(9, 15): groove(b)
    go(9, CR, "drums", 1.); go(9, boom(2.6), "fx", 1.); go(13, CR, "drums", .6)
    go(9, sub(9, 15), "sub"); go(9, bass(9, 15, gcurve(9, 15, 480, 700, 1100)), "bass"); go(9, pump(9, 15, gcurve(9, 15, 3000, 5000, 9000)), "chords"); go(9, arp(9, 15, gcurve(9, 15, 1800, 4200)), "arp")
    go(11, lead(11, ["A5 - . C6 - A5 . G5", "G5 - . E5 - G5 . A5", "D6 - . C6 . Bb5 . A5", "G5 . A5 . Bb5 . C6 -"]), "lead")
    go(12, riser(1.6, tone=False), "fx", .3, 0); roll(14, 2, 14, 3.5, (4, 8), .5, 1.)
    for i, f in enumerate((210, 170, 130, 95)): put(B["drums"], tom(f), P(14, 3) + i * S16, .8, -.5 + .33 * i)

def s_clock():
    """the clock: his fifty years, with bursts between the lines"""
    go(15, CR, "drums", .5); go(15, boom(3., 46), "fx", .9)
    go(15, sub(15, 33, True) * np.concatenate([curve(15, 25, .0, .75), curve(25, 33, .9, 1.)]), "sub", .8)
    go(15, bass(15, 33, gcurve(15, 33, 230, 300, 360, 420, 560, 800, 1300), curve(15, 33, 160, 420, 900), 1.7) * curve(15, 33, .7, .8, .9, 1, 1.), "bass"); go(15, pad(15, 33, gcurve(15, 33, 260, 420, 700, 1500), .4, 0, .16) * curve(15, 33, .7, .8, 1)[:, None], "pad"); go(23, arp(23, 33, gcurve(23, 33, 700, 1400, 3400)) * curve(23, 33, .3, .7, 1), "arp")
    for i in range(P(15), P(33), BEAT): put(B["foley"], tick((i // BEAT) % 2 == 0), i, .5, .12)
    for i in range(P(23), P(33), E8): put(B["foley"], tick(False), i, .25, -.3)
    for i in range(P(29), P(33), S16): put(B["foley"], tick(True), i, .2, .35)
    for b in range(15, 17): kicks(b, (0,), .9)
    for b in range(17, 22): kicks(b, (0, 2), .9)
    for b in range(22, 25): kicks(b, (0, 1, 2, 3), .9); hats(b, False, True, .6)
    for b in range(25, 33): kicks(b, range(4)); hats(b, True, True, .7 + .04 * (b - 25)); claps(b, g=.45 + .06 * (b - 25))
    def burst(b, q, beats, hi=(2500, 7000), rate=2):
        """a flash of full music between two lines"""
        i, n = P(b, q), int(beats * BEAT); b0, b1 = b, b + int(np.ceil((q + beats) / 4)); x = pump(b0, b1, np.geomspace(hi[0], hi[1], P(b1) - P(b0)), rate)[int(q * BEAT):][:n]; x *= np.minimum(1, (n - np.arange(n)) / 600.)[:, None]; put(B["chords"], x, i, .9); put(B["drums"], CR, i, .45); put(B["fx"], boom(1.6, 50), i, .5)
    burst(17, 0, 4); claps(17); kicks(17, (1, 3)); hats(17)
    burst(19, 2, 2); [put(B["foley"], key(), P(19, 2) + i * S16 // 2, .5, .6 * np.sin(i * 1.7)) for i in range(16)]
    burst(21, 0, 4, (3000, 8000)); claps(21); kicks(21, (1, 3)); hats(21); [put(B["foley"], press(), P(21, q), .9, -.3 + .2 * q) for q in range(4)]
    burst(23, 3, 5, (2000, 9000)); claps(24)
    t_ = P(23, 0.6); gap = .34
    while t_ < P(25): put(B["foley"], chuff(min(.2, gap)), t_, .9, .25 * np.sin(t_ / 7000)); t_ += int(gap * SR); gap = max(.085, gap * .86)
    put(B["foley"], zap(.7), 41.05 * SR, .35, -.3); put(B["foley"], ping([2093, 3136, 5274], .8, 6), 41.05 * SR, .6, .2); put(B["foley"], ring(.7), 41.95 * SR, .5, .35); put(B["foley"], motor(.9, 46, 130), 42.75 * SR, .4, -.35); put(B["foley"], motor(1.15, 95, 78), 43.7 * SR, .45, .3)
    burst(27, 2.5, 1.5, (3000, 9000), 4)
    put(B["foley"], fuzz(.62), 47.5 * SR, .3, -.2); put(B["foley"], geiger(1.1, 12, 160), 48.2 * SR, .8, .3); put(B["fx"], boom(3.4, 44), P(30, 3), 1.15); put(B["drums"], CR, P(30, 3), .9)
    go(29, choir(29, 33) * curve(29, 33, .2, .7, 1.1)[:, None], "choir"); go(31, riser(3.2), "fx", .7); roll(31, 0, 32, 4, (2, 4, 4, 8), .15, .95)

def s_hush():
    """the breath before the biggest one"""
    go(33, boom(3.6, 40), "fx", .8); go(33, choir(33, 34) * .22, "choir"); put(B["foley"], tick(True), P(33, 0), .6); put(B["foley"], tick(False), P(33, 2), .5); go(33, swell(.75), "fx", 1.1, 2.12)

def s_dropb():
    """second drop: towers, wings, light, code"""
    go(34, CR, "drums", 1.2); go(34, boom(3.4, 50), "fx", 1.25)
    for b in range(34, 42): groove(b, clapg=1.1)
    for b in (42, 43, 44): kicks(b, (0, 2.5) if b < 44 else (0, 1, 2, 3)); claps(b, (2,) if b < 44 else (1, 3), 1.1); hats(b, False, True, .6)
    for b in range(45, 49): groove(b)
    for b in (38, 42, 45): go(b, CR, "drums", .9); go(b, boom(2.4), "fx", .8)
    go(34, sub(34, 49), "sub"); go(34, bass(34, 42, gcurve(34, 42, 700, 950, 1500), 1300, 1.9), "bass"); go(42, bass(42, 45, 420, 500, 1.6), "bass", .8); go(45, bass(45, 49, gcurve(45, 49, 700, 1500), 1200, 2.2), "bass", .85)
    go(34, pump(34, 42, gcurve(34, 42, 5500, 8000, 11000)), "chords"); go(42, pump(42, 45, gcurve(42, 45, 2200, 9000), 1, shape=1.8), "chords", .85); go(45, pump(45, 49, gcurve(45, 49, 4500, 12000), 4), "chords")
    go(34, arp(34, 42, gcurve(34, 42, 2600, 5000)), "arp"); go(42, arp(42, 45, 5200, 24, dec=.16), "arp", 1.1)
    go(34, lead(34, ["D5 - - - A5 - - -", "Bb5 - - - A5 - F5 -", "A5 - - - C6 - - -", "D6 - C6 - G5 - A5 -"], 2600), "lead", .85); go(38, lead(38, TUNE[:3] + ["C6 - D6 - E6 - C6 -"], 4200), "lead", 1.05)
    go(42, choir(42, 45, 12), "choir", 1.1)
    for b in (42, 43, 44):
        for i, q in enumerate((0, .75, 1.5, 2.25, 3, 3.5)): put(B["bells"], bell(ch(b)[(i * 2 + b) % 6] + 24), P(b, q), .5, .6 * np.sin(i * 2.1))
    for b in range(38, 42):
        for q, d in ((0, 1), (2, -1)): put(B["fx"], whoosh(.75, 500, 6000, d), P(b, q) - 4000, .7)
    for b in range(34, 38): put(B["fx"], riser(1.55, 400 * 1.25 ** (b - 34), 5000 * 1.2 ** (b - 34), False), P(b), .22)
    go(45, acid(45, 49, gcurve(45, 49, 380, 700, 1900)), "lead", .8)
    u = 0
    for c in ("....", "..-", "--", ".-", "-."):                       # the machines spell H U M A N in Morse
        for s in c: d = 1 if s == "." else 3; put(B["foley"], beep(d * .1 - .012, 1174.7), P(45, 0) + u * S16, .33, .45); u += d + 1
        u += 2
    for b in (46, 48): put(B["foley"], modem(b), P(b), .1, -.5)
    for b in range(45, 49): [put(B["foley"], key(), P(b, i / 4), .25, .7 * (-1) ** i) for i in range(16)]
    roll(41, 2, 41, 4, (4, 8), .5, 1); roll(44, 3, 44, 4, (8,), .5, 1); roll(48, 0, 48, 3.5, (4, 8), .3, 1.)
    for i, f in enumerate((240, 200, 160, 120, 90, 90)): put(B["drums"], tom(f), P(37, 2.5) + i * S16, .8, -.5 + .2 * i)
    go(47, riser(3.0), "fx", .6)

def s_build():
    """the giant rocket: the floor drops away and everything climbs"""
    go(49, CR, "drums", .8); go(49, boom(4.2, 42), "fx", 1.3)
    go(49, sub(49, 57) * np.concatenate([curve(49, 53, .55, .7), curve(53, 57, .7, 1)]), "sub", .8); go(49, bass(49, 57, gcurve(49, 57, 170, 230, 420, 1100, 2600), curve(49, 57, 60, 300, 1300), 1.6) * curve(49, 57, .7, .8, 1.), "bass"); go(49, pad(49, 57, gcurve(49, 57, 300, 600, 1500, 4500), .5) * curve(49, 57, .7, .9, 1.2)[:, None], "pad"); go(51, choir(51, 57) * curve(51, 57, .15, .6, 1.2)[:, None], "choir"); go(53, arp(53, 57, gcurve(53, 57, 800, 5000)) * curve(53, 57, .3, 1), "arp")
    for b in range(49, 53): kicks(b, (0, 2), .8, None)
    for b in range(53, 56): kicks(b, range(4), .85)
    kicks(56, [q / 2 for q in range(6)], .8)
    for b in range(49, 57): [put(B["foley"], tick(q % 2 == 0), P(b, q), .4, .1) for q in range(4) if (b, q) != (56, 3)]
    roll(53, 0, 56, 3, (1, 2, 4, 8), .12, 1.); go(51, riser(8.4), "fx", .9, 1.); go(56, swell(.62), "fx", 1.2, 1.4)
    for q in range(4): put(B["fx"], boom(.9, 46), P(55, 2 * q), .55 + .1 * q)                                   # four, three, two, one

def s_dropc():
    """last drop"""
    go(57, CR, "drums", 1.3); go(57, boom(4.4, 48), "fx", 1.5)
    for b in range(57, 63): groove(b, clapg=1.15)
    for b in (61, 66, 68): go(b, CR, "drums", .9); go(b, boom(2.4), "fx", .8)
    kicks(63, (0,)); kicks(64, (0,)); kicks(65, (0, 2, 3, 3.5)); claps(63, (2,), .9); claps(64, (2,), .9); claps(65, (2,), .9)
    for b in range(66, 68): kicks(b, range(4)); claps(b, g=1.15); hats(b)
    for b in (68, 69): kicks(b, [q / 2 for q in range(8)], .95, K2); claps(b, (.5, 1.5, 2.5, 3.5), .8); hats(b, True, True, 1.1)
    kicks(70, [q / 4 for q in range(16)], .85, K2)
    go(57, sub(57, 71), "sub"); go(57, bass(57, 63, gcurve(57, 63, 900, 1600), 1500, 1.9), "bass"); go(63, bass(63, 66, gcurve(63, 66, 260, 700), 400, 1.6), "bass", .8); go(66, bass(66, 71, gcurve(66, 71, 1000, 3800), 1600, 2., [0, 12, 0, 12] * 4), "bass")
    go(57, pump(57, 63, gcurve(57, 63, 7000, 12000)), "chords", 1.05); go(63, pump(63, 66, gcurve(63, 66, 900, 5000), 1, shape=1.8), "chords", .7); go(66, pump(66, 68, gcurve(66, 68, 6000, 12000), 2), "chords", 1.05); go(68, pump(68, 71, gcurve(68, 71, 7000, 15000), 4, up=0), "chords", 1.1)
    go(57, arp(57, 63, 5200), "arp"); go(66, arp(66, 71, gcurve(66, 71, 4000, 9000), 24), "arp", 1.1)
    go(59, lead(59, ["A5 - - C6 - A5 . G5", "G5 - E5 - G5 - C6 -", "D6 - - C6 - A5 . F5"], 4600), "lead", 1.); go(66, lead(66, TUNE[:2] + ["C6 - C6 A5 - G5 . F5", "G5 G5 A5 A5 C6 C6 D6 D6", "E6 E6 E6 E6 G6 G6 G6 G6"], 5200), "lead", 1.1)
    go(57, choir(57, 71) * np.concatenate([np.full(P(6), .75), np.full(P(3), 1.25), curve(66, 71, .8, 1.3)])[:, None], "choir")
    roll(62, 2, 62, 4, (4, 8), .5, .9); roll(65, 0, 65, 4, (4, 8), .2, .9); roll(68, 0, 70, 4, (2, 4, 8), .2, 1.1); go(66, riser(8.), "fx", 1.); go(69, riser(3.2, 900, 15000, False), "fx", .7)

def _part(f):
    """one section on its own processor; hands back only the stretch that has sound in it"""
    for k in B: B[k] = Z()
    HITS.clear(); f(); o = {}
    for k, v in B.items():
        w = np.flatnonzero(np.abs(v).max(1) > 1e-7)
        if len(w): o[k] = (int(w[0]), v[w[0]:w[-1] + 1].astype(np.float32))
    return o, list(HITS)
def _finish(k): return k, FIN[k](B[k]).astype(np.float32)
# ---- put it together
import multiprocessing as mp
if __name__ == "__main__":
    ctx = mp.get_context("fork")
    with ctx.Pool(7) as pool: got = pool.map(_part, [s_open, s_dropa, s_clock, s_hush, s_dropb, s_build, s_dropc], 1)
    for o, h in got:
        HITS += h
        for k, (i, v) in o.items(): B[k][i:i + len(v)] += v
n = L; push = duck(n, HITS, .82, .2); push2 = duck(n, HITS, .55, .17); wetmix = lambda x, h, g: x + g * wet(x, h); D = int(BEAT * .75)
early = np.zeros((n, 1)); early[:P(3, 2)] = 1
FIN = dict(bass=lambda x: level(st(x), -19) * push2, sub=lambda x: level(lp(x, 110, 2), -18.5) * push, kick=lambda x: level(x, -14.2), chords=lambda x: level(x + .28 * wet(x, PLATE), -16.2) * push2,
    arp=lambda x: level(wetmix(x + echo(x, D, .5, 6, 4200), HALL, .25), -24.5) * push2, lead=lambda x: level(wetmix(x + echo(x, D, .42, 5, 3600), HALL, .3), -19) * push2, pad=lambda x: level(wetmix(x, HALL, .5), -24) * push2,
    choir=lambda x: level(wetmix(x, HALL, 1.1), -22) * push2, drums=lambda x: level(x + .16 * wet(x, PLATE), -20), hats=lambda x: level(x, -28.5), fx=lambda x: level(x + .35 * wet(x, HALL), -20),
    bells=lambda x: level(wetmix(x + echo(x, D, .5, 6), HALL, .5), -23) * push2, foley=lambda x: level(x + .9 * wet(x * early, CAVE) + .18 * wet(x * (1 - early), HALL), -26))
with mp.get_context("fork").Pool(7) as pool: B = dict(pool.map(_finish, list(FIN), 1))
# real sounds: the rocket and the people watching it
g = Z(); r = sf.read(A + "/roar.wav")[0]; c = sf.read(A + "/crowd.wav")[0]
def env(b, x): return np.interp(np.arange(len(x)) / SR, [p[0] for p in b], [p[1] for p in b])[:, None]
rr = lp(hp(r, 45), 9000)[int(2.6 * SR):int(28 * SR)]; rr = rr * env([(0, 0), (2.4, .5), (3.2, .35), (3.6, 1.2), (6, 1.), (9.5, .45), (13, .2), (17, .35), (24.6, .9)], rr); put(g, rr, P(57) - 3.4 * SR, 1.)
cc = hp(c, 250)[int(2. * SR):int(18 * SR)]; put(g, cc * env([(0, 0), (.4, .9), (6, .7), (7, .9), (10, .5), (14, 0)], cc), P(57) + .3 * SR, 1.1); cd = hp(c, 250)[int(3 * SR):int(20 * SR)]; put(g, cd * env([(0, 0), (1, .5), (8, 1.4)], cd), P(66), 1.)
B["real"] = level(g, -21)
# how loud each stretch is allowed to be: the talking parts sit back so the drops can jump out
sec_t = np.arange(n) / SR; at = lambda *kv: db(np.interp(sec_t, [k for k, _ in kv], [v for _, v in kv]))[:, None]
music = sum(B.values()) * at((0, -5), (6, -4), (13.9, -1), (14.38, 0), (24, 0), (24.1, -4), (27, -4), (27.2, -1.5), (28.7, -1.5), (28.8, -4), (31.1, -4), (31.2, -1.5), (32, -3.5), (33.5, -3.5), (33.6, -1), (35.2, -3.5), (37.9, -3), (38, -1), (40, -2.5), (49.2, -1.5), (52.7, -.5), (52.8, -9), (54.3, -5), (54.4, 0), (78.4, 0), (78.5, -6), (84, -5), (88, -3), (91.1, -1), (91.2, .4), (100.7, .4), (100.9, -2.5), (105, -2), (105.6, 0), (113.6, .6))
voice = sf.read(A + "/voice.wav")[0]; call = sf.read(A + "/call.wav")[0]
def bell_eq(x, f, gain, q): a_ = 10 ** (gain / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q); b = np.array([1 + al * a_, -2 * np.cos(w), 1 - al * a_]); a0 = np.array([1 + al / a_, -2 * np.cos(w), 1 - al / a_]); return sosfilt(np.concatenate([b, a0])[None] / a0[0], x)
def radio(x): x = bell_eq(bell_eq(x, 620, -5.5, 1.1), 180, 3, .8); return x + .16 * np.tanh(3 * bp(x, 1100, 3400))
vv = st(radio(voice) + 1.05 * radio(call)); vv = vv + .10 * wet(vv, HALL) + .22 * wet(vv * early, CAVE); vv = level(vv, -15.6) * at((0, -2.5), (13, -1.5), (24, -.5), (49, 0), (52.8, 0), (52.9, -2.5), (54.4, -2.5), (79, -1), (88, .5), (91.2, 1.2), (106, 1.2))
e = np.sqrt(np.convolve((voice + call) ** 2, np.ones(4800) / 4800, "same")); e = np.clip(e / .035, 0, 1); from scipy.ndimage import maximum_filter1d; e = maximum_filter1d(e, 14400); e = np.convolve(e, np.hanning(7201) / np.hanning(7201).sum(), "same")[:, None]
mid = bp(music, 350, 4200, 1); music = music * (1 - .34 * e) - mid * .28 * e
mix = music + vv
end = P(71); mix[end - 60:end] *= np.linspace(1, 0, 60)[:, None]; mix[end:] = 0                             # and then, silence
hold = Z(); put(hold, flint(), 116.0 * SR, 1., 0); hold = hold + .9 * wet(hold, CAVE); hold *= np.interp(sec_t, [0, 117.2, 118.8], [1, 1, 0])[:, None]; tail = level(hold, -27); tail[:int(115.9 * SR)] = 0
x = hp(mix, 27); x = x * db(-10.6 - loud(x)); x = np.where(np.abs(x) > .7, np.sign(x) * (.7 + .38 * np.tanh((np.abs(x) - .7) / .38)), x); x = limiter(x, .885); x = x * db(-10.8 - loud(x[:end])); x = limiter(x, .885) + tail; x[end:int(115.9 * SR)] = 0; x[int(118.9 * SR):] = 0
sf.write(OUT, x, SR, "PCM_24"); json.dump(dict(kicks=sorted({round(h / SR, 4) for h in HITS})), open(OUT.rsplit(".", 1)[0] + ".json", "w"))
print("length", len(x) / SR, "loudness", round(loud(x[:end]), 2), "peak dB", round(20 * np.log10(np.abs(x).max()), 2)); S_ = [("open", 0, 9), ("drop A", 9, 15), ("clock", 15, 33), ("hush", 33, 34), ("drop B", 34, 49), ("build", 49, 57), ("drop C", 57, 71)]
def L_(v, a, b): v = v[P(a):P(b)]; return loud(v) if np.abs(v).max() > 1e-3 else -99
print("whole   ", "  ".join(f"{nm} {L_(x, a, b):.1f}" for nm, a, b in S_))
for k in B: print(k.ljust(7), "  ".join(f"{L_(B[k], a, b):6.1f}" for nm, a, b in S_))
print("voice  ", "  ".join(f"{L_(vv, a, b):6.1f}" for nm, a, b in S_))
if STEMS:
    os.makedirs(STEMS, exist_ok=True); [sf.write(f"{STEMS}/{k}.wav", v, SR, "FLOAT") for k, v in {**B, "voice": vv}.items()]
