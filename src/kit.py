"""Pieces every scene shares: the beat, the words on screen, the red pencil clock, the starry wall, the poster rays."""
import bisect, json, math, os
from engine import *
import engine
import timeline as TL
SHUT = .55                                                         # how long the shutter stays open, as a share of a picture
def _js(p, d): p = f"{ROOT}/{p}"; return json.load(open(p, encoding="utf8")) if os.path.exists(p) else d
KICKS = _js("out/music.json", dict(kicks=[i * .4 for i in range(300)]))["kicks"]
def kick(f, d=.11):
    """1 on the beat, gone a moment later"""
    t = (f + .02) / FPS; i = bisect.bisect_right(KICKS, t) - 1; return math.exp(-(t - KICKS[i]) / d) if i >= 0 else 0.
def cuts(*blocks):
    """(first picture, how many, how long each) -> list of (start, length)"""
    o = []
    for a, n, d in blocks: o += [(a + k * d, d) for k in range(n)]
    return o
def chain(a, *lens):
    """cuts one after another with their own lengths"""
    o = []
    for d in lens: o.append((a, d)); a += d
    return o
def at(cs, f): i = bisect.bisect_right([c[0] for c in cs], f + 1e-6) - 1; return max(0, min(i, len(cs) - 1))

# ---- the words he says, while he says them
SAID = sorted([(w["t"] * FPS, (w["t"] + w["d"]) * FPS, w["words"]) for p in ("audio/say.json", "audio/call.json") for w in _js(p, [])])
def speak(img, f, y=1010, size=46):
    for k, (a, b, s) in enumerate(SAID):
        end = min(b + 9, SAID[k + 1][0] - 1 if k + 1 < len(SAID) else 1e9)
        if a - 1 <= f < end: return caption(img, s, y, size, a=min(1., (f - a + 2) / 3, (end - f) / 3))
    return img
def talking(f): return any(a - 1 <= f < min(b + 9, SAID[k + 1][0] - 1 if k + 1 < len(SAID) else 1e9) for k, (a, b, _) in enumerate(SAID))
INK = hexc("#1b1009")
def year(img, s, y=1010, size=46, ink=False): return caption(img, s, y, size, c=INK, dark=0) if ink else caption(img, s, y, size)

# ---- placing a picture so that one chosen point of it sits at one chosen place on screen
def fit(t, u, v, X=W / 2, Y=H / 2, cap=None):
    """how wide the picture must be drawn to fill the frame when its point (u, v) sits at X, Y"""
    ar = t.w / t.h; S = max(X / max(u, .02), (W - X) / max(1 - u, .02), Y * ar / max(v, .02), (H - Y) * ar / max(1 - v, .02)) * 1.012; return min(S, cap) if cap else S
def shot(img, t, f, s, d, u=.5, v=.5, S=None, z0=1., z1=1.1, X=W / 2, Y=H / 2, th=0., spin=0., cap=None, a=1., sh=0., edge="zeros", X1=None, Y1=None, u1=None, v1=None, curve=None):
    """a picture on screen from s for d pictures, pushing in from z0 to z1"""
    S = S or fit(t, u, v, X, Y, cap); c = curve or (lambda q: q)
    def p(g):
        q = c(clamp((g - s) / d, 0., 1.25)); return mix(X, X if X1 is None else X1, q), mix(Y, Y if Y1 is None else Y1, q), mix(u, u if u1 is None else u1, q), mix(v, v if v1 is None else v1, q), S * z0 * (z1 / z0) ** q, th + spin * (g - s)
    l = draw(t, p(f), p(f + SHUT), edge=edge); img = shadow(img, l, k=sh) if sh else img; return over(img, l, a)
def flash(img, k, c=None): return img + (CREAM if c is None else c)[:, None, None] * k
def rush(img, k, n=10, cx=W / 2, cy=H / 2):
    """the whole frame rushes at you: a blur along lines from the middle"""
    if k <= .002: return img
    o = 0.
    for i in range(n): z = 1 + k * i / (n - 1); g = torch.stack([((GX - cx) / z + cx) / W * 2 - 1, ((GY - cy) / z + cy) / H * 2 - 1], -1); o = o + F.grid_sample(img[None], g[None], mode="bilinear", padding_mode="border", align_corners=False)[0]
    return o / n

# ---- the red pencil clock
def calm(fn):
    """draw without the camera's weave, so the drawing can be kept and reused"""
    s = dict(CAM); CAM.update(x=0., y=0., z=1., r=0.); m = fn(); CAM.update(s); return m
_ink = {}
def inked(key, fn):
    if key not in _ink:
        if len(_ink) > 60: _ink.pop(next(iter(_ink)))
        _ink[key] = calm(fn)
    return _ink[key]
def boil(f, n=3, d=4): return int(f // d) % n
def loop(img, f, R=422., cx=W / 2, cy=H / 2, w=11., sweep=6.75, seed=11, a=.96):
    b = boil(f); return paint(img, inked(("loop", b, round(R, 1), cx, cy, w, round(sweep, 2), seed), lambda: ring(cx, cy, R, w, -1.9 + .9 * b, sweep, seed + b)), None, a)
def marks(img, f, R=422., n=12, cx=W / 2, cy=H / 2, w=10., a=.96):
    b = boil(f)
    def go():
        m = torch.zeros_like(GX)
        for k in range(n): t = math.radians(k * 30 + (rnd("mk", b, k).random() - .5) * 1.6); r0 = R * .945; r1 = r0 - R * (.15 if k % 3 == 0 else .075); m = torch.maximum(m, line(cx + math.sin(t) * r0, cy - math.cos(t) * r0, cx + math.sin(t) * r1, cy - math.cos(t) * r1, w * (1.25 if k % 3 == 0 else .95), 60 + b * 12 + k, .5))
        return m
    return paint(img, inked(("marks", b, round(R, 1), n, cx, cy, w), go), None, a) if n > 0 else img
def hand(img, f, ang, R=422., cx=W / 2, cy=H / 2, w=15., a=.97, r0=-.10, r1=.80, u=1.):
    b = boil(f); t = math.radians(ang); m = calm(lambda: line(cx + math.sin(t) * R * r0, cy - math.cos(t) * R * r0, cx + math.sin(t) * R * r1, cy - math.cos(t) * R * r1, w, 90 + b, .6, u)); return paint(img, m, None, a)
def dot(img, x, y, r, c=None, a=.97, seed=5): d = torch.hypot(GX - x, GY - y); return paint(img, engine._wax(d, r * 2, seed), c, a)
def clock(img, f, ang, R=422., n=12, shake=0.):
    ang = ang + shake * kick(f, .09) * math.sin(f * 2.6) * 2.2; return hand(marks(loop(img, f, R), f, R, n), f, ang, R)

# ---- the wall: ultramarine plaster and gold stars, after the ceiling Giotto painted in Padua about 1305
_wall = {}
def wall():
    if "t" not in _wall:
        n = 1536; a = _load("x_scrovegni~2", (.18, .585, .8, .765), 640); c = lin(torch.from_numpy(a.copy()).to(DEV).permute(2, 0, 1).float() / 255); y = gauss(c[None], 13.)[0]; y = F.interpolate(y[None], (n, n), mode="bicubic", align_corners=False)[0].clamp(min=0); y = y / y.mean((1, 2), True); g = torch.Generator(device=DEV); g.manual_seed(5)
        nz = sum(F.interpolate(torch.randn(1, 1, k, k, device=DEV, generator=g), (n, n), mode="bicubic", align_corners=False)[0] * w for k, w in ((12, .10), (48, .09), (190, .07), (700, .06), (1536, .05))); base = hexc("#22418f")[:, None, None] * y ** .8 * (1 + nz * 1.5).clamp(.3, 2.); base = base + hexc("#c9b48f")[:, None, None] * ((nz - .27) * 1.1).clamp(0, .22)
        K = 2; im = Image.new("L", (n * K, n * K), 0); d = ImageDraw.Draw(im); r = np.random.default_rng(3); dx, dy = n / 8, n / 16
        for j in range(17):
            for i in range(-1, 10):
                if r.random() < .035: continue
                x = (i + .5 * (j % 2)) * dx + r.normal(0, 3.); yy = j * dy + r.normal(0, 3.); R0 = 31 * r.uniform(.86, 1.12); ro = r.normal(0, .07); p = []
                for q in range(32): e = q % 4; rr = R0 * (1. if q % 8 == 0 else .74 if e == 0 else .30 if e in (1, 3) else .115); an = q / 32 * 2 * math.pi + ro; p.append(((x + rr * math.cos(an)) * K, (yy + rr * math.sin(an)) * K))
                d.polygon(p, fill=int(r.uniform(205, 255)))
        m = torch.from_numpy(np.asarray(im.resize((n, n), Image.LANCZOS)).copy()).to(DEV).float()[None] / 255; m = m * (1 + nz * 1.5).clamp(.25, 1.); gold = hexc("#f0b845")[:, None, None] * (1.05 + nz * 2.2).clamp(.5, 1.9); _wall["t"] = Tex(torch.cat([base * (1 - m) + gold * m, torch.ones_like(m)]))
    return _wall["t"]
_load = engine._load
def rays(cx, cy, n, rot, c1, c2, glow=.5):
    """poster rays turning behind a flying thing"""
    dx, dy = GX - cx, GY - cy; r = torch.hypot(dx, dy); s = torch.sin(torch.atan2(dy, dx) * n + rot); m = (s * r / (n * 1.3) + .5).clamp(0, 1); x = c1[:, None, None] * (1 - m) + c2[:, None, None] * m; return x * (1 + glow * torch.exp(-(r / 420) ** 2) - .28 * (r / 1100) ** 2)
def sky(f, dx=0., dy=0., S=2200., lvl=.045, name="n116~0", th=0., dth=0., dz=1., taps=None):
    """real stars (the Webb telescope's first deep field), streaking when they move"""
    t = tex(name, lvl=lvl, power=1.); return draw(t, (W / 2, H / 2, .5 + dx / S, .5 + dy / S * t.w / t.h, S, th), (W / 2, H / 2, .5 + dx / S, .5 + dy / S * t.w / t.h, S * dz, th + dth), taps=taps, edge="reflection")[:3]
