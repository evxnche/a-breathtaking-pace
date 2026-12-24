"""The picture machine: places real pictures and film on a 1920 x 1080 frame, in linear light, with true motion blur, on the graphics card."""
import collections, glob, json, math, os, subprocess, threading, queue
import numpy as np, torch, torch.nn.functional as F
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
W, H, FPS = 1920, 1080, 30; DEV = "cuda"; ROOT = os.environ.get("FILM", os.path.expanduser("~/f"))
torch.backends.cuda.matmul.allow_tf32 = True
GY, GX = torch.meshgrid(torch.arange(H, device=DEV, dtype=torch.float32) + .5, torch.arange(W, device=DEV, dtype=torch.float32) + .5, indexing="ij")
RR = torch.hypot(GX - W / 2, GY - H / 2)
lin = lambda x: torch.where(x <= .04045, x / 12.92, ((x.clamp(min=0) + .055) / 1.055) ** 2.4)
srgb = lambda x: torch.where(x <= .0031308, x * 12.92, 1.055 * x.clamp(min=1e-8) ** (1 / 2.4) - .055)
def hexc(h): h = h.lstrip("#"); return lin(torch.tensor([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], device=DEV))
RED, YEL, CREAM, ULTRA, BLACK, GOLD, SKY = map(hexc, ("#e02a1a", "#f7b718", "#f4e8cd", "#1a2fa3", "#070608", "#e9b44a", "#7fb7d6"))
LUM = torch.tensor([.2126, .7152, .0722], device=DEV)
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u, p=3): return 1 - (1 - clamp(u)) ** p
def ein(u, p=3): return clamp(u) ** p
mix = lambda a, b, u: a + (b - a) * u
def rnd(*k): return np.random.default_rng(abs(hash(tuple(int(round(v * 1000)) if isinstance(v, float) else v if isinstance(v, int) else sum(map(ord, str(v))) for v in k))) % 2 ** 32)

# ---- colour: ramps the pictures can be printed through
RAMPS = {k: [hexc(c) for c in v.split()] for k, v in dict(
    blue="#04051a #16279a #7fa6e6 #f7f0dc", red="#140303 #a81a0c #f0642c #fcecca", gold="#0a0602 #6e3b0b #dfa63c #fff3d2", cream="#0b0908 #57483b #c9b592 #f8edd6", violet="#0a0318 #4a2193 #c47cd2 #fce8ec",
    cyan="#02080d #0b5a74 #69cfd0 #f4f5de", poster="#0d1140 #c8261a #f5b520 #fbf0d4", night="#02030c #0d1746 #4c6bc0 #dfe8f8", rust="#0a0503 #5c2413 #cf7b3e #f8e6c6", green="#020a06 #0c5a3c #7cc58e #f6f3d8", white="#0a0a0a #555555 #b5b5b5 #fbfbf8").items()}
def grade(c, how):
    """c: 3,h,w in linear light"""
    if not how or how == "nat": return c
    inv = how.startswith("inv:"); how = how[4:] if inv else how
    if how.startswith("sat"): g = (c * LUM[:, None, None]).sum(0, True); return (g + (c - g) * float(how[3:])).clamp(min=0)
    y = srgb((c * LUM[:, None, None]).sum(0)).clamp(0, 1); s = y[::7, ::7].flatten(); lo, hi = torch.quantile(s, torch.tensor([.02, .985], device=DEV)); y = ((y - lo) / (hi - lo + 1e-4)).clamp(0, 1); y = 1 - y if inv else y
    R = RAMPS[how]; x = y * (len(R) - 1); o = torch.zeros_like(c)
    for i in range(len(R) - 1): u = (x - i).clamp(0, 1); u = u * u * (3 - 2 * u) * .4 + u * .6; o = torch.where((x >= i) if i == 0 else (x > i), srgb(R[i])[:, None, None] * (1 - u) + srgb(R[i + 1])[:, None, None] * u, o)
    return lin(o)

class Tex:
    """a picture with its smaller copies, colour already multiplied by how solid it is"""
    def __init__(s, rgba): s.h, s.w = rgba.shape[1:]; s.m = [rgba]
    def level(s, r):
        n = int(clamp(math.floor(math.log2(max(r, 1e-6)) + .35), 0, 9))
        while len(s.m) <= n and min(s.m[-1].shape[1:]) >= 8: s.m.append(F.avg_pool2d(s.m[-1][None], 2)[0])
        return s.m[min(n, len(s.m) - 1)]
_cache = collections.OrderedDict(); _raw = {}; _lock = threading.Lock(); LIMIT = int(os.environ.get("KEEP", 150))         # how many pictures stay ready on the graphics card
def _load(name, box, size):
    k = (name, box, size)
    with _lock:
        if k in _raw: return _raw[k]
    f = glob.glob(f"{ROOT}/stills/{glob.escape(name)}.*") if not os.path.isabs(name) else [name]
    if not f: raise FileNotFoundError(name)
    im = Image.open(f[0]); im.seek(0) if getattr(im, "is_animated", False) else None; im.draft("RGB", (size * 2, size * 2)) if im.format == "JPEG" else None; cw, chh = im.size
    im = im.convert("RGBA") if im.mode in ("P", "RGBA", "LA") else im.convert("RGB")
    if im.mode == "RGBA": b = Image.new("RGB", im.size, (0, 0, 0)); b.paste(im, (0, 0), im); im = b
    if box: im = im.crop((int(box[0] * cw), int(box[1] * chh), int(box[2] * cw), int(box[3] * chh)))
    s = min(1., size / max(im.size)); w, h = [max(32, int(round(v * s / 32)) * 32) for v in im.size]; a = np.asarray(im.resize((w, h), Image.LANCZOS));
    with _lock: _raw[k] = a
    return a
def tex(name, look="nat", cut=False, disc=None, box=None, size=1920, lvl=.2, power=.75, soft=.0, ink=None, gain=None):
    """fetch a picture ready to place.  look: colour treatment; cut: use the cut-out; disc: (cx, cy, r) keeps only a circle; lvl: how bright it should average"""
    key = (name, look, cut, disc, box, size, lvl, power, soft, ink, gain)
    if key in _cache: _cache.move_to_end(key); return _cache[key]
    a = _load(name, box, size); c = lin(torch.from_numpy(a.copy()).to(DEV).permute(2, 0, 1).float() / 255); h, w = c.shape[1:]; al = torch.ones(h, w, device=DEV)
    if cut:
        m = Image.open(f"{ROOT}/cut/{name}.png")
        if box: m = m.crop((int(box[0] * m.width), int(box[1] * m.height), int(box[2] * m.width), int(box[3] * m.height)))
        al = torch.from_numpy(np.asarray(m.resize((w, h), Image.LANCZOS)).copy()).to(DEV).float() / 255; al = ((al - .22) / .62).clamp(0, 1)
    if disc:
        yy, xx = torch.meshgrid((torch.arange(h, device=DEV) + .5) / h, (torch.arange(w, device=DEV) + .5) / w, indexing="ij"); r = torch.hypot(xx - disc[0], (yy - disc[1]) * h / w); al = al * ((disc[2] - r) / (.006 + soft) + .5).clamp(0, 1)
    c = grade(c, look); y = (c * LUM[:, None, None]).sum(0); mean = float((y * al).sum() / al.sum().clamp(min=1)); g = gain if gain else clamp((lvl / max(mean, 1e-4)) ** power, .3, 4.5) if lvl else 1.; c = c * g; c = torch.where(c > .8, .8 + .45 * torch.tanh((c - .8) / .45), c)
    if ink is not None: c = c * 0 + hexc(ink)[:, None, None] * (.55 + .75 * y / (y.mean() + 1e-3)).clamp(0, 1.6)
    t = Tex(torch.cat([c * al, al[None]])); _cache[key] = t
    while len(_cache) > LIMIT: _cache.popitem(last=False)
    return t
def solid(c): return Tex(torch.cat([c, torch.ones(1, device=DEV)])[:, None, None].expand(4, 32, 32).clone())

class Clip:
    """a stretch of film.  secs a..b of the file; fr() gives the picture at a moment"""
    def __init__(s, name, a, b, look="nat", vf="", width=1280, lvl=.2, power=.7, gain=None):
        key = f"{name}_{a}_{b}_{width}_{abs(hash(vf)) if False else sum(map(ord, vf))}".replace("/", "_"); p = f"{ROOT}/clips/{key}.npy"; os.makedirs(f"{ROOT}/clips", exist_ok=True)
        s.look, s.lvl, s.power, s.gain, s.t = look, lvl, power, gain, {}
        if not os.path.exists(p):                                    # first use: lift the stretch out of the full film
            f = glob.glob(f"{ROOT}/raw/{name}*") if "/" not in name else [f"{ROOT}/raw/{name}"]; f = sorted(f, key=lambda q: (not q.startswith(f"{ROOT}/raw/{name}."), q))[0]
            r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate,r_frame_rate", "-of", "json", f], capture_output=True, text=True).stdout)["streams"][0]; q = r["avg_frame_rate"].split("/"); fps = float(q[0]) / max(1., float(q[1])); fps = 30. if not 5 < fps < 121 else fps; flt = (vf + "," if vf else "") + f"scale={width}:-32:flags=lanczos,setsar=1"
            sz = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-i", f, "-frames:v", "1", "-vf", flt, "-f", "image2pipe", "-c:v", "bmp", "-"], capture_output=True).stdout; import io; w, h = Image.open(io.BytesIO(sz)).size
            d = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", f, "-vf", f"fps={fps}," + flt, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout; x = np.frombuffer(d, np.uint8); x = x[:len(x) // (w * h * 3) * (w * h * 3)].reshape(-1, h, w, 3); np.save(p, x); json.dump(fps, open(p + ".json", "w"))
        s.x = np.load(p, mmap_mode="r"); s.fps = json.load(open(p + ".json")); s.h, s.w = s.x.shape[1:3]
        if gain is None: q = np.asarray(s.x[::max(1, len(s.x) // 6), ::8, ::8]).astype(np.float32) / 255; y = (np.where(q <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4) * np.array([.2126, .7152, .0722])).sum(-1).mean(); s.gain = clamp((lvl / max(y, 1e-4)) ** power, .4, 5.)
    def fr(s, t, speed=1.):
        i = int(clamp(int(t * speed * s.fps + 1e-6), 0, len(s.x) - 1))
        if i not in s.t:
            c = lin(torch.from_numpy(np.array(s.x[i])).to(DEV).permute(2, 0, 1).float() / 255); c = grade(c, s.look) * s.gain; c = torch.where(c > .8, .8 + .45 * torch.tanh((c - .8) / .45), c); s.t[i] = Tex(torch.cat([c, torch.ones_like(c[:1])]))
            if len(s.t) > 4: s.t.pop(next(iter(s.t)))
        return s.t[i]
_clips = {}
def clip(*a, **k):
    q = (a, tuple(sorted(k.items())))
    if q not in _clips: _clips[q] = Clip(*a, **k)
    return _clips[q]

# ---- placing
CAM = dict(x=0., y=0., z=1., r=0.)                                   # the whole frame's shake, breathing and weave
def cam(p):
    X, Y, u, v, S, th = p
    if CAM["r"]: c, s = math.cos(CAM["r"]), math.sin(CAM["r"]); dx, dy = X - W / 2, Y - H / 2; X, Y = W / 2 + c * dx - s * dy, H / 2 + s * dx + c * dy
    return (X - W / 2) * CAM["z"] + W / 2 + CAM["x"], (Y - H / 2) * CAM["z"] + H / 2 + CAM["y"], u, v, S * CAM["z"], th + CAM["r"]
def draw(t, p0, p1=None, taps=None, edge="zeros"):
    """p = (X, Y, u, v, S, angle): the picture's point (u, v) sits at X, Y on screen; the picture is S pixels wide.  p0 to p1 is what happens while the shutter is open"""
    p0 = cam(p0); p1 = cam(p1) if p1 else p0; ex = max(abs(p0[0] - 960), 960), max(abs(p0[1] - 540), 540)
    if taps is None: d = abs(math.log(max(p1[4], 1e-3) / max(p0[4], 1e-3))) * 900 + math.hypot(p1[0] - p0[0], p1[1] - p0[1]) + abs(p1[5] - p0[5]) * 800 + math.hypot((p1[2] - p0[2]) * p0[4], (p1[3] - p0[3]) * p0[4] * t.h / t.w); taps = int(clamp(math.ceil(d / 4), 1, 44))
    lv = t.level(t.w / max(p0[4], p1[4], 1.)); out = 0.
    for k in range(taps):
        q = (k + .5) / taps; X, Y, u, v = (mix(p0[i], p1[i], q) for i in range(4)); S = math.exp(mix(math.log(max(p0[4], 1e-3)), math.log(max(p1[4], 1e-3)), q)); th = mix(p0[5], p1[5], q); c, s = math.cos(th) / S, math.sin(th) / S; dx, dy = GX - X, GY - Y
        g = torch.stack([(u + c * dx + s * dy) * 2 - 1, (v + (c * dy - s * dx) * t.w / t.h) * 2 - 1], -1); out = out + F.grid_sample(lv[None], g[None], mode="bilinear", padding_mode=edge, align_corners=False)[0]
    return out / taps
def over(bg, l, a=1.): return bg * (1 - l[3:4] * a) + l[:3] * a
def screen(bg, l, a=1.): return bg + l[:3] * a
def shadow(bg, l, dx=14, dy=20, k=.55, blur=9):
    """a soft shadow so cut-outs sit in front of the wall like paper"""
    a = F.avg_pool2d(l[3:4][None], 4); a = gauss(a, blur / 4.); a = F.interpolate(a, (H, W), mode="bilinear", align_corners=False)[0]; a = torch.roll(a, (dy, dx), (1, 2)); a[:, :dy] = a[:, dy:dy + 1].clone(); a[:, :, :dx] = a[:, :, dx:dx + 1].clone(); return bg * (1 - k * a)
def empty(c=None): return (torch.zeros(3, 1, 1, device=DEV) if c is None else c[:, None, None]).expand(3, H, W).clone()
def cover(t, z=1.): return max(W, H * t.w / t.h) * z
_gk = {}
def gauss(x, s):
    if s < .3: return x
    k = (round(s, 2), x.shape[1])
    if k not in _gk: r = int(math.ceil(s * 2.6)); a = torch.arange(-r, r + 1, device=DEV).float(); a = torch.exp(-a * a / (2 * s * s)); _gk[k] = (a / a.sum(), r)
    a, r = _gk[k]; n = x.shape[1]; x = F.conv2d(F.pad(x, (r, r, 0, 0), mode="replicate"), a[None, None, None].expand(n, 1, 1, -1), groups=n); return F.conv2d(F.pad(x, (0, 0, r, r), mode="replicate"), a[None, None, :, None].expand(n, 1, -1, 1), groups=n)

# ---- the red pencil
_g = torch.Generator(device=DEV); _g.manual_seed(7); WAX = gauss(torch.randn(1, 1, H, W, device=DEV, generator=_g), 1.1)[0, 0]; WAX = WAX / WAX.std(); WAX2 = gauss(torch.randn(1, 1, H, W, device=DEV, generator=_g), 3.2)[0, 0]; WAX2 = WAX2 / WAX2.std()
def wob(t, seed, amp, n=4):
    r = rnd("wob", seed); y = 0.
    for i in range(1, n + 1): y = y + torch.sin(t * (i * .9 + r.random() * .5) + r.random() * 6.28) * amp / i
    return y
def _wax(d, w, seed): k = (seed * 37) % 400; tx = torch.roll(WAX, (k, k * 2), (0, 1)) * .7 + torch.roll(WAX2, (k * 3, k), (0, 1)) * .5; core = ((w / 2 - d) / 1.3 + .5).clamp(0, 1); return core * ((tx + 1.75 - 1.5 * (d / (w / 2 + 1e-3)).clamp(0, 1.2) ** 2) / .55).clamp(0, 1)
def ring(cx, cy, R, w=9., a0=-1.9, sweep=6.9, seed=1, rough=1.):
    """a circle drawn by hand: it wanders, presses harder in places, and its ends don't quite meet"""
    cx, cy, _, _, R, _ = cam((cx, cy, 0, 0, R, 0)); dx, dy = GX - cx, GY - cy; r = torch.hypot(dx, dy); an = torch.atan2(dy, dx); out = torch.zeros_like(r)
    for lap in (0, 1, 2):
        t = (an - a0) % (2 * math.pi) + lap * 2 * math.pi
        if sweep <= lap * 2 * math.pi: break
        q = R * (1 + (t / 6.283 - .5) * .022 * rough) + wob(t, seed, R * .011 * rough); ww = w * (1 + wob(t * 2.3, seed + 5, .22)) * ((sweep - t) * 6).clamp(0, 1) ** .5 * (t * 9 + .25).clamp(0, 1) ** .5; out = torch.maximum(out, _wax((r - q).abs(), ww, seed + lap) * (t < sweep))
    return out
def line(x0, y0, x1, y1, w=9., seed=1, rough=1., u=1.):
    if u <= 0: return torch.zeros_like(GX)
    x0, y0, _, _, _, _ = cam((x0, y0, 0, 0, 1, 0)); x1, y1, _, _, _, _ = cam((x1, y1, 0, 0, 1, 0)); L = max(1., math.hypot(x1 - x0, y1 - y0)); ex, ey = (x1 - x0) / L, (y1 - y0) / L; dx, dy = GX - x0, GY - y0; t = dx * ex + dy * ey; d = (-dx * ey + dy * ex) + wob(t / 150., seed, 2.2 * rough); L = L * u
    ww = w * (1 + wob(t / 60., seed + 3, .2)) * ((L - t) / 14).clamp(0, 1) ** .5 * ((t + 3) / 10).clamp(0, 1) ** .5; return _wax(d.abs(), ww, seed) * ((t > -4) & (t < L))
def paint(bg, m, c=None, a=.96): c = RED if c is None else c; return bg * (1 - m * a) + c[:, None, None] * m * a

# ---- words
FONT = "/usr/share/fonts/opentype/ebgaramond/EBGaramond%s.otf"; _words = {}
def words(s, size=42, face="12-Regular", track=0., feat=None):
    k = (s, size, face, track, feat); kw = dict(features=[feat]) if feat else {}
    if k not in _words:
        f = ImageFont.truetype(FONT % face, size); x = 0; pos = []
        for ch in s: pos.append(x); x += f.getlength(ch) + track
        if track == 0: x = f.getlength(s, **kw)
        im = Image.new("L", (int(x) + 80, int(size * 1.9) + 40), 0); d = ImageDraw.Draw(im)
        if track: [d.text((40 + p, 20), ch, fill=255, font=f) for p, ch in zip(pos, s)]
        else: d.text((40, 20), s, fill=255, font=f, **kw)
        a = torch.from_numpy(np.asarray(im).copy()).to(DEV).float() / 255; sh = gauss(F.pad(a, (30, 30, 30, 30))[None, None], 7.)[0, 0]; sh2 = gauss(F.pad(a, (30, 30, 30, 30))[None, None], 2.2)[0, 0]; big = gauss(F.pad(a, (90, 90, 90, 90))[None, None], 26.)[0, 0]; _words[k] = (a, (sh * 1.9 + sh2 * .8).clamp(0, 1), (big * 3.4).clamp(0, 1))
    return _words[k]
def caption(img, s, y=1014, size=42, a=1., c=None, x=W / 2, face="08-Regular", track=0., dark=.72):
    if not s or a <= 0: return img
    m, sh, big = words(s, size, face, track); h, w = m.shape; X, Y = int(round(x - w / 2)), int(round(y - h / 2));
    def lay(m, X, Y, col, k):
        x0, y0, x1, y1 = max(0, X), max(0, Y), min(W, X + m.shape[1]), min(H, Y + m.shape[0])
        if x1 <= x0 or y1 <= y0: return
        q = m[y0 - Y:y1 - Y, x0 - X:x1 - X] * k; img[:, y0:y1, x0:x1] = img[:, y0:y1, x0:x1] * (1 - q) + col[:, None, None] * q
    if dark:                                                             # the brighter the picture behind the words, the deeper the shade under them
        q = clamp((float((img[:, max(0, Y + 20):Y + h - 20, max(0, X + 30):X + w - 30] * LUM[:, None, None]).sum(0).mean()) - .10) / .45); lay(big, X - 90, Y - 88, BLACK, (.62 + .26 * q) * a); lay(sh, X - 30, Y - 27, BLACK, (dark + (.96 - dark) * q) * a)
    lay(m, X, Y, (CREAM if c is None else c) * .98, a); return img

# ---- the film stock
_n = torch.Generator(device=DEV); _n.manual_seed(62); GRAIN = torch.stack([gauss(torch.randn(1, 3, H, W, device=DEV, generator=_n) * torch.tensor([.75, .65, 1.], device=DEV)[None, :, None, None] + torch.randn(1, 1, H, W, device=DEV, generator=_n), .62)[0] for _ in range(10)]); GRAIN = GRAIN / GRAIN.std()
SAT, CON = 1.14, .34
VIG = (1 - .30 * (RR / 1101) ** 2.6)
def finish(img, f, grain=.026, bloom=.5, hal=.35, expo=1., vig=1., dust=1.):
    x = img * expo; q = F.avg_pool2d(x[None], 4); hi = (q - .55).clamp(min=0); hi = hi / (1 + .35 * hi); b1, b2, b3 = gauss(hi, 2.2), gauss(hi, 7), gauss(hi, 22); b = b1 * .35 + b2 * .4 + b3 * .5; hh = (b2 * .7 + b1 * .5).mean(1, True) * torch.tensor([1., .22, .05], device=DEV)[None, :, None, None]
    x = x + F.interpolate(b * bloom + hh * hal, (H, W), mode="bilinear", align_corners=False)[0]; x = x * (1 + (VIG - 1) * vig); x = torch.where(x > .72, .72 + .28 * torch.tanh((x - .72) / .5), x); y = srgb(x.clamp(0, 1)); l = (y * LUM[:, None, None]).sum(0, True); y = l + (y - l) * SAT; y = y + CON * (y - .44) * (1 - (2 * y - 1) ** 2).clamp(min=0); y = y.clamp(0, 1); l = y.mean(0, True); r = rnd("film", f); g = torch.roll(GRAIN[f % 10], (int(r.integers(0, H)), int(r.integers(0, W))), (1, 2)); y = y + g * grain * (.45 + 1.1 * (l * (1.15 - l)).clamp(min=0) * 1.9)
    if dust and r.random() < .30 * dust:
        for _ in range(int(r.integers(1, 3))):
            cx, cy, s = r.random() * W, r.random() * H, 1.5 + r.random() * 4; an = r.random() * 3.14; dx, dy = GX - cx, GY - cy; u, v = dx * math.cos(an) + dy * math.sin(an), -dx * math.sin(an) + dy * math.cos(an); v = v + u * u * .012 * (r.random() - .5); m = (1 - ((u / (s * (1 + 5 * r.random()))) ** 2 + (v / s) ** 2)).clamp(0, 1) * .75; y = y * (1 - m) + m * (.93 if r.random() < .7 else .04)
    return (y.clamp(0, 1) * 255 + torch.rand(1, H, W, device=DEV) - .0).clamp(0, 255).to(torch.uint8)

class Writer:
    """hands finished frames to the encoder without making the graphics card wait"""
    def __init__(s, out, crf=15, preset="medium", audio=None, start=0., extra=()):
        a = ["-ss", str(start), "-i", audio] if audio else []; s.p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *a, "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", *(["-c:a", "aac", "-b:a", "320k", "-shortest"] if audio else []), *extra, "-movflags", "+faststart", out], stdin=subprocess.PIPE); s.q = queue.Queue(24); s.t = threading.Thread(target=s.run); s.t.start()
    def run(s):
        while (x := s.q.get()) is not None: s.p.stdin.write(x.permute(1, 2, 0).contiguous().cpu().numpy().tobytes())
        s.p.stdin.close(); s.p.wait()
    def add(s, x): s.q.put(x)
    def close(s): s.q.put(None); s.t.join()
