"""The opening in the cave, the fifty-year clock, and the breath before midnight."""
from kit import *
O0, D0, K0, H0, H1 = (TL.bar(b) for b in (0, 9, 15, 33, 34)); R = 422.
WARM = torch.tensor([1.22, .80, .46], device=DEV)
def fire(img, f, cx=1000, cy=600, r=640., k=1., amb=.015):
    """light from a small flame: it breathes, it leans, it never sits still"""
    fl = 1 + .10 * math.sin(f * 1.9) + .07 * math.sin(f * 3.1 + 1) + .05 * math.sin(f * 5.3); d = ((GX - cx - 16 * math.sin(f * .83)) ** 2 + (GY - cy - 9 * math.sin(f * 1.27)) ** 2) / (r * (.94 + .06 * fl)) ** 2; return img * (amb + k * fl * torch.exp(-1.15 * d)) * WARM[:, None, None]
def sparks(img, f, f0, x=1290., y=800., n=30, seed=1, power=1.):
    """steel on flint"""
    g = f - f0
    if g < 0 or g > 11: return img
    r = rnd("sp", seed); m = torch.zeros_like(GX)
    for _ in range(n):
        an, v, life, w = r.uniform(-2.95, -.35), r.gamma(3., 13.), r.uniform(2.5, 10.), r.uniform(2., 5.)
        if g > life: continue
        p = lambda t: (x + math.cos(an) * v * t * .97 ** t, y + math.sin(an) * v * t * .97 ** t + 1.5 * t * t); a, b = p(g + .02), p(g + SHUT + .25); L = max(2., math.hypot(b[0] - a[0], b[1] - a[1])); ex, ey = (b[0] - a[0]) / L, (b[1] - a[1]) / L; dx, dy = GX - a[0], GY - a[1]; t = (dx * ex + dy * ey).clamp(0, L); d = torch.hypot(dx - t * ex, dy - t * ey); m = m + torch.exp(-(d / w) ** 2) * (1 - g / life) ** .6 * 3.2
    return img + m[None] * hexc("#ffc873")[:, None, None] * power * 1.6 + hexc("#ffd9a0")[:, None, None] * torch.exp(-torch.hypot(GX - x, GY - y) / 26) * 6 * power * math.exp(-g / 1.1)
HAND = "q_stencil~5"
def cave_hand(f, z=1., look="nat", lvl=.2):
    t = tex(HAND, look, lvl=lvl, size=2448); u = .505 + (GX - 960) / (1310 * z); m = (u / .10).clamp(0, 1) * ((.955 - u) / .15).clamp(0, 1); m = m * m * (3 - 2 * m); return shot(empty(), t, f, 0, 1, .505, .535, S=1310 * z, z1=1.) * m

# ======== opening
FLICK = ["n059~0:.5:.42:1.0", "c_pantheon~2:.474:.407:1.1", "c_rose2~2:.5:.493:1.0", "g_gutenberg~4:.5:.5:1.0", "c_vitruvian~0:.507:.416:1.05", "a_eclipse~2:.5:.465:1.5", "c_locowheel~0:.53:.516:1.0", "x_bulb~2:.53:.42:1.0", "n118~0:.60:.42:1.6", "n005~0:.48:.42:1.0", "c_radial~1:.5:.5:1.0", "n099~0:.80:.33:1.2", "n012~0:.53:.45:1.0", "n014~0:.52:.65:2.0", "g_die~0:.5:.5:1.0", "n116~0:.42:.385:1.0"]
SUNS = ["n_sun~4:.5:.5:.41", "a_eclipse~6:.51:.46:.30", "l_flare~0:.5:.5:.41", "c_eclipse~4:.503:.505:.33", "n_sun~6:.5:.5:.41", "c_marble~0:.4975:.5:.445", "n_sun~5:.5:.5:.41", "c_eclipse~1:.497:.507:.33", "c_sun~2:.5:.5:.41", "a_eclipse~2:.5:.465:.285"]
def day(f):
    """days and nights go by behind the clock: slowly, then all at once"""
    g = max(0., f - 228); n = g / 13. + (g / 62.) ** 3.1; return n
def turn(f): g = max(0., f - 228); return 360 * ((g / 96.) + (g / 74.) ** 3.4 * .55)
def opening(f):
    if f < 84:
        k = 0.
        for f0, p, dec in ((0, .55, 1.3), (12, 1., 2.2)):
            if f >= f0: k += p * math.exp(-(f - f0) / dec)
        torchlit = ease((f - 15) / 34) * .98; img = cave_hand(f, 1 + .0011 * f); a = fire(img, f, 1000, 620, 560, torchlit, 0.); b = fire(img, 0, 1290, 800, 760, 1.5 * k, 0.); img = a + b; img = sparks(sparks(img, f, 0, seed=3, power=.7, n=18), f, 12, seed=8); return speak(img, f)
    if f < 120:                                                                      # how far: from one hand to a wall of them
        q = (f - 84) / 36; e = eout(q, 2.6); t = tex("n097~0", "sat1.05", lvl=.2); S = math.exp(mix(math.log(6900), math.log(2020), e)); S1 = math.exp(mix(math.log(6900), math.log(2020), eout((f + SHUT - 84) / 36, 2.6))); u = mix(.391, .5, e ** 2); v = mix(.462, .5, e ** 2); img = over(empty(), draw(t, (960, 540, u, v, S, 0), (960, 540, u, v, S1, 0))); img = fire(img, f, 960, 560, mix(560, 1150, e), 1.); return speak(img, f)
    if f < 158.4:                                                                    # how fast: everything to come, sixteen pictures in a second and a bit
        i = int((f - 120) / 2.4 + 1e-6); n, u, v, z = FLICK[i].split(":"); t = tex(n, "sat1.1", lvl=.17); s = 120 + 2.4 * i; img = shot(empty(), t, f, s, 2.4, float(u), float(v), z0=float(z), z1=float(z) * 1.05); return speak(img, f)
    n = day(f); g = clamp((f - 384) / 34); r = R * (1 - g ** 2.2) if f < 419 else 0.
    if f >= 419: return empty()
    base = cave_hand(f, 1.09 + .0011 * (f - 158)); lit = fire(base, f, 980, 580, 620, 1.); dark = ease((f - 196) / 30); d = RR / max(r, 1.); inside = ((1.0 - d) * r / 3 + .5).clamp(0, 1)
    if f >= 228:                                                                     # outside the ring the sky begins to wheel
        k = ease((f - 228) / 70); w = (turn(f + SHUT) - turn(f)) * .0105; th = turn(f) * .0105; zz = (1 - g) ** 1.4 + .02; s = sky(f, 0, 0, 2700 * zz, .034, "n116~0", th, w, 1 - .05 * g, taps=int(clamp(6 + w * 260, 6, 44))); lit = lit * (1 - k) * .3 + s * k * (1.15 - .5 * g)
        i = int(n); fr = n - i; a = SUNS[i % len(SUNS)].split(":"); q = .52 * ease((f - 228) / 26)
        def orb(a, k): t = tex(a[0], "sat1.05", disc=(float(a[1]), float(a[2]), float(a[3])), size=1200, lvl=.2); Sx = r / float(a[3]) * .985; return draw(t, (960, 540, float(a[1]), float(a[2]), max(Sx, 4), 0))[:3] * k
        ins = fire(base, f, 980, 580, 620, 1.) * (1 - ease((f - 228) / 30)) + orb(a, q * (.75 + .5 * math.sin(math.pi * clamp(fr))))
        img = lit * (1 - inside) + ins * inside
    else: img = lit * (1 - .86 * dark * (1 - inside))
    if f >= 180:
        sw = 6.75 * clamp((f - 180) / 22) ** .8; b = boil(f); img = loop(img, f if f > 204 else 180, r, sweep=max(sw, .05), w=11 * clamp(r / 120, .3, 1)) if r > 14 else dot(img, 960, 540, 5 + r * .4); nt = int(clamp((f - 204) / 2, 0, 12))
        if nt and r > 60: img = marks(img, f, r, nt)
        if f >= 222 and r > 30:
            w0, w1 = turn(f), turn(f + SHUT); u = eout((f - 222) / 6); kk = int(clamp((w1 - w0) / 5, 1, 7)); m = 0.
            for j in range(kk): an = math.radians(mix(w0, w1, (j + .5) / kk)); m = m + calm(lambda: line(960 - math.sin(an) * r * .1, 540 + math.cos(an) * r * .1, 960 + math.sin(an) * r * .8, 540 - math.cos(an) * r * .8, 15 * clamp(r / 200, .4, 1), 90 + b, .6, u)) / kk
            img = paint(img, m.clamp(0, 1))
    return speak(img, f)

# ======== the clock: fifty thousand years pressed into fifty
KEYS = [(720, 288.), (864, 324.), (960, 352.8), (1056, 358.8), (1200, 359.4), (1344, 359.86), (1552, 360.), (1700, 360.)]
def angle(f):
    i = max(0, bisect.bisect_right([k[0] for k in KEYS], f) - 1); (a, x), (b, y) = KEYS[i], KEYS[min(i + 1, len(KEYS) - 1)]; n = max(1., (b - a) / 12); j = (f - a) // 12; to = lambda j: x + (y - x) * .8 * j / n; frm = to(j - 1) if j else (KEYS[i - 1][1] + (x - KEYS[i - 1][1]) * .8 if i else x - 40); t = (f - a) % 12; return to(j) + (frm - to(j)) * math.exp(-t * .9) * math.cos(t * 1.5)
def film(name, a, b, f, s, u=.5, v=.5, z=1., look="nat", speed=1., vf="", lvl=.2, X=W / 2, Y=H / 2, z1=None, d=48, cap=None, **k):
    c = clip(name, a, b, look, vf, lvl=lvl, **k); return shot(empty(), c.fr((f - s) / FPS, speed), f, s, d, u, v, z0=z, z1=z1 or z * 1.05, X=X, Y=Y, cap=cap)
def pic(n, f, s, d, u=.5, v=.5, z0=1., z1=1.08, look="nat", S=None, lvl=.2, edge="border", **k):
    return shot(empty(), tex(n, look, lvl=lvl), f, s, d, u, v, S=S, z0=z0, z1=z1, edge=edge, **k)
def ringed(img, k=.55): return img * (1 - k * ((RR - R) / 5).clamp(0, 1) * (.75 + .25 * ((RR - R) / 700).clamp(0, 1)))
STONES = [("y_dolmen~4", "3500 BC", .55, .52, 1.25, "sat1.1"), ("n059~0", "2560 BC", .50, .47, 1.15, "sat1.15"), ("t_pyramid~2", "2500 BC", .62, .42, 1.1, "sat1.1"), ("y_stonehenge~0", "2500 BC", .52, .72, 1.35, "sat1.15"), ("y_parthenon~1", "432 BC", .72, .42, 1.0, "sat1.1"), ("y_petra~2", "40", .48, .36, 1.0, "sat1.1"), ("c_pantheon~2", "126", .474, .407, 1.0, "sat1.1"), ("y_dna~1", "1519", .52, .45, 1.0, "gold")]
S_CUTS = cuts((816, 8, 6))
SCRIPTS = [("mg_cunei~2", "1900 BC", .5, .4, 2.2, "sat1.1"), ("mg_papyrus~2", "1400 BC", .35, .5, 1.5, "sat1.1"), ("eg_oracle~2", "1200 BC", .45, .4, 1.8, "cream"), ("mg_papyrus~0", "300 BC", .3, .5, 1.6, "sat1.1"), ("eg_rosetta~1", "196 BC", .5, .3, 1.8, "inv:gold"), ("mg_manuscript~0", "1350", .5, .5, 1.05, "sat1.2"), ("eg_sanskrit~2", "1500s", .5, .5, 1.05, "sat1.1"), ("g_sanskrit~1", "1756", .3, .5, 1.05, "sat1.1")]
P_CUTS = cuts((936, 8, 3))
PRINTS = [("g_gutenberg~4", "1455", .4, .35, 1.3, "sat1.1"), ("c_copern~0", "1543", .503, .517, 1.0, "cream"), ("c_galileo~2", "1610", .613, .279, 1.0, "cream"), ("c_cellarius~4", "1660", .5, .5, 1.05, "sat1.2"), ("w_mont~0", "1783", .5, .38, 1.0, "blue"), ("n110~0", "1831", .42, .42, 1.1, "sat1.2"), ("s_watt~4", "1831", .5, .5, 1.05, "cream"), ("c_phenak~8", "1833", .5, .5, 1.0, "poster"), ("n107~0", "1878", .5, .45, 1.25, "gold"), ("a_eclipse~9", "1881", .55, .4, 1.0, "nat"), ("s_poster~0", "1936", .5, .45, 1.0, "sat1.2"), ("s_expo~3", "1939", .5, .5, 1.0, "sat1.2")]
R_CUTS = cuts((1008, 12, 4))
def _chuffs():
    """the engine's breaths, so a wheel lands on each one"""
    t, g, o = 37.04, .34, [1140.]
    while t < 40.0:
        if t * 30 > 1140.5: o.append(t * 30)
        t += g; g = max(.085, g * .86)
    return [(a, (o + [1200.])[i + 1] - a) for i, a in enumerate(o)]
E_CUTS = _chuffs()
WHEELS = [("s_turner~1", "1844", .57, .50, 1.0, "sat1.2"), ("s_watt~3", "1892", .30, .55, 1.0, "cream"), ("c_locowheel~0", "1900", .53, .516, 1.0, "rust"), ("@mh:221.5:223", "1936", .5, .55, 1.25, "gold"), ("s_loco~3", "1923", .5, .42, 1.0, "sat1.1"), ("s_benz~0", "1886", .72, .62, 1.3, "nat"), ("c_ferris~0", "1893", .645, .367, 1.0, "red"), ("@mh:1217:1218.5", "1936", .47, .48, 1.0, "cream"), ("x_loco2~2", "1938", .45, .85, 1.0, "sat1.2"), ("@mechprin:335.4:337", "1930", .56, .82, 1.0, "blue"), ("n_fan~7", "1943", .5, .5, 1.0, "gold"), ("s_tbm~1", "1997", .66, .45, 1.0, "red"), ("@mh:1559:1560.5", "1936", .50, .52, 1.1, "rust"), ("s_benz~3", "1886", .30, .5, 1.0, "gold"), ("n_fan~1", "1944", .5, .3, 1.0, "blue"), ("s_tbm~0", "1992", .49, .45, 1.6, "sat1.1"), ("@mechprin:186:187.5", "1930", .5, .5, 1.15, "gold"), ("c_radial~1", "1935", .575, .5, 1.0, "gold"), ("n_fan~2", "1979", .526, .29, 1.0, "sat1.2"), ("@mh:1794:1795.5", "1936", .53, .5, 1.05, "cream"), ("c_wtunnel~1", "1941", .5, .295, 1.0, "blue"), ("h_hine~1", "1920", .5, .5, 1.05, "gold")]
FLYERS = [("n118~0", "1903", .60, .42, 1.5, "gold"), ("n017~0", "1921", .61, .34, 1.0, "cream"), ("w_lindbergh~1", "1927", .45, .35, 1.1, "gold"), ("y_airship~4", "1932", .5, .5, 1.05, "blue"), ("s_hoover~4", "1941", .5, .45, 1.05, "gold"), ("h_rosie~8", "1942", .45, .3, 1.0, "sat1.1")]
F_CUTS = cuts((1326, 6, 3))
def wall_dark(f, k=.34):
    """the starry wall again, seen by candle: only a hint of what is coming"""
    y = (f - 720) * 1.1; t = wall(); q = lambda y: (W / 2, H / 2, .5, .37 - y / 1980, 1980, 0); return draw(t, q(y), q(y + SHUT * 1.1), edge="reflection")[:3] * k * (1.12 - .9 * (RR / 1100) ** 1.5).clamp(.04)
def run(list_, cs, f, lvl=.2):
    i = min(at(cs, f), len(list_) - 1); s, d = cs[i]; n, yr, u, v, z, look = list_[i]
    if n[0] == "@": a = n[1:].split(":"); c = clip(a[0], float(a[1]), float(a[2]), look, lvl=lvl); t = c.fr((f - s) / 30, 1.); return shot(empty(), t, f, s, d, u, v, z0=z, z1=z * (1 + .012 * d), edge="border"), yr
    return shot(empty(), tex(n, look, lvl=lvl), f, s, d, u, v, z0=z, z1=z * (1 + .012 * d), edge="border"), yr
def tv(f, s, d):
    """a set from the early fifties, showing the first rocket ever filmed hitting the Moon"""
    t = tex("s_tvset~0", "night", lvl=.13); z = 1.0 + .06 * ((f - s) / d); S = 1985 * z; X, Y, u, v = 960, 540, .485, .385; img = over(empty(), draw(t, (X, Y, u, v, S, 0), edge="border")); w, h = .355 * S, .262 * S; dx, dy = (GX - X) / w, (GY - Y) / h; m = ((1 - (dx.abs() ** 4.5 + dy.abs() ** 4.5)) * 14).clamp(0, 1)
    if f - s < 4: g = torch.Generator(device=DEV); g.manual_seed(f); n = F.interpolate(torch.randn(1, 1, 270, 480, device=DEV, generator=g), (H, W), mode="nearest")[0]; p = (.25 + .22 * n).clamp(0, 1).expand(3, H, W)
    else: c = clip("melies_bw/moon.mp4", 66., 73., "white", lvl=.26); p = shot(empty(), c.fr((f - s - 4) / 30 + 3.4, 1.), 0, 0, 1, .50, .52, S=w * 2.1)
    p = p * (.86 + .14 * torch.sin(GY * 2.1)) * (1.15 - .35 * (dx ** 2 + dy ** 2)) * torch.tensor([.86, 1.0, 1.16], device=DEV)[:, None, None]; return img * (1 - m) + p * m + torch.exp(-((RR - 300).clamp(min=0) / 260) ** 2) * .03 * (1 - m)
def clock_run(f):
    yr = None; q = lambda a, b: (f - a) / (b - a)
    if f < 745: t = tex("h_mechanic~3", "gold", cut=True, lvl=.17); img = shot(wall_dark(f), t, f, 720, 25, .505, .52, S=R / .325, z0=1., z1=1.05, sh=.7)
    elif f < 766: img = fire(pic("s_chauvet~1", f, 745, 21, .60, .45, 1.05, 1.14, "sat1.1", lvl=.24), f, 960 + (f - 755) * 14, 540, 780, 1.1)
    elif f < 816:
        c = lambda x: x ** 2.3; img = pic("y_inside~7", f, 766, 50, .47, .335, 1.0, 5.2, "sat1.15", S=1020, lvl=.16, curve=c, edge="zeros"); img = flash(img, .55 * ein(q(800, 816), 3), hexc("#dff0ff"))
    elif f < 864: img, yr = run(STONES, S_CUTS, f)
    elif f < 906: img = pic("s_ur~0", f, 864, 42, .34, .5, 1., 1.06, "sat1.2", S=3050, u1=.64, lvl=.17)
    elif f < 936: t = tex("mg_cunei~3", "sat1.1", disc=(.498, .515, .398), lvl=.2, soft=.004); img = shot(wall_dark(f), t, f, 906, 30, .498, .515, S=R / .395, z0=1., z1=1.07, spin=.004, sh=.7)
    elif f < 960: img, yr = run(SCRIPTS, P_CUTS, f)
    elif f < 984: img = pic("s_press2~1", f, 960, 24, .52, .46, 1.1, 1.3, "rust", lvl=.17)
    elif f < 1008: img = pic("g_type~1", f, 984, 24, .30, .55, 1., 1.05, "gold", S=3000, u1=.52, lvl=.15)
    elif f < 1056: img, yr = run(PRINTS, R_CUTS, f)
    elif f < 1086: img = film("mechprin", 174.7, 176.7, f, 1056, .5, .5, 1.10, "gold", d=30, lvl=.18)
    elif f < 1116: img = film("mechprin", 539, 541, f, 1086, .5, .52, 1.12, "red", d=30, lvl=.16)
    elif f < 1140: img = pic("s_corliss~0", f, 1116, 24, .50, .52, 1.05, 1.28, "rust", lvl=.18)
    elif f < 1200: img, yr = run(WHEELS, E_CUTS, f)
    elif f < 1230: img = film("mh", 216.0, 217.5, f, 1200, .463, .458, 1.0, "cream", d=30, lvl=.16)
    elif f < 1257:
        on = 1 - math.exp(-max(0., f - 1231.4) / 2.6) * (1 + .55 * math.sin(f * 2.4)) if f > 1231 else 0.; img = pic("x_bulb~1", f, 1230, 27, .48, .385, 1.0, 1.12, "sat1.1", lvl=.15) * (.03 + 1.15 * on)
    elif f < 1269: img = pic("s_bell~1", f, 1257, 12, .47, .42, 1.15, 1.24, "cream", lvl=.17)
    elif f < 1281: img = pic("h_board~1", f, 1269, 12, .42, .42, 1.0, 1.08, "sat1.1", lvl=.17)
    elif f < 1295: img = pic("s_modelt~3", f, 1281, 14, .45, .5, 1.05, 1.15, "rust", lvl=.17)
    elif f < 1309: img = film("mh", 215.0, 215.7, f, 1295, .55, .48, 1.0, "gold", d=14, lvl=.17)
    elif f < 1326: img = film("wright1909", 268.5, 270.5, f, 1309, .58, .33, 1.25, "cream", d=17, lvl=.2, speed=1.5)
    elif f < 1344: img, yr = run(FLYERS, F_CUTS, f)
    elif f < 1378: img = film("century21", 375, 377, f, 1344, .50, .46, 1.02, "sat1.15", d=34, lvl=.18)
    elif f < 1425: lk = ("sat1.1", "cyan", "gold", "violet")[min(3, max(0, (f - 1380) // 12))]; img = ringed(pic("c_petri~0", f, 1378, 47, .4975, .5015, 1.0, 1.14, lk, S=R / .395, lvl=.12, spin=-.006), .35)
    elif f < 1449: img = tv(f, 1425, 24)
    elif f < 1476: img = pic("s_reactor~2", f, 1449, 27, .5, .62, 1.05, 1.32, "sat1.15", lvl=.13) * (.55 + .85 * q(1449, 1476))
    elif f < 1488:
        j = (f - 1476) // 3; a, u, v, z, lk = ((435.5, .5, .42, 1.1, "sat1.1"), (390.5, .5, .5, 1.2, "sat1.1"), (405.5, .5, .5, 1.0, "gold"), (463., .5, .5, 1.0, "red"))[j]; img = film("atom", a, a + .4, f, 1476 + 3 * j, u, v, z, lk, d=3, lvl=.2); img = flash(img, 1.1 * math.exp(-(f - 1476) / 2.2), hexc("#fff2d6"))
    elif f < 1508: img = pic("n113~0", f, 1488, 20, .47, .40, 1.15, 1.42, "sat1.15", lvl=.19); img = flash(img, .5 * math.exp(-(f - 1488) / 3))
    elif f < 1529: img = pic("l_pillars~2", f, 1508, 21, .62, .34, 1.0, 1.25, "sat1.2", lvl=.17)
    elif f < 1552: img = pic("n116~0", f, 1529, 23, .42, .385, 1.0, 2.1, "sat1.25", lvl=.10, curve=lambda x: x ** 1.7)
    else: img = pic("n_citynight~4", f, 1552, 32, .5, .60, 2.3, 1.02, "sat1.25", lvl=.11, curve=lambda x: eout(x, 2.2))
    img = clock(img, f, angle(f), R, 12, shake=.25 + 1.0 * clamp((f - 720) / 830)); return year(img, yr) if yr and not talking(f) else speak(img, f)

# ======== midnight: everything stops, and looks at you
def hush(f):
    s, d = 1584, 48; q = (f - s) / d; dive = ein((f - 1616) / 16, 2.6); dv1 = ein((f + SHUT - 1616) / 16, 2.6); S0 = R / .285; S = S0 * (1 + .05 * q) * 15 ** dive; S1 = S0 * (1 + .05 * (q + SHUT / d)) * 15 ** dv1
    t = tex("x_eye~0", "sat1.15", lvl=.055, size=1920); open_ = 1 - math.exp(-(f - s + 1) / 2.4); img = over(empty(), draw(t, (960, 540, .522, .525, S, 0), (960, 540, .522, .525, S1, 0), edge="border")) * open_
    if dive > .5: img = img * (1 - ease((dive - .5) / .5))
    r = R * (1 + .05 * q) * (1 + 3.2 * dive)
    if r < 1300: img = hand(marks(loop(img, f, r), f, r) if r < 700 else loop(img, f, r), f, 360 + .5 * math.sin(f * 2.4) * kick(f, .2), r)
    return speak(img, f)
SECTIONS = [(O0, D0, opening), (K0, H0, clock_run), (H0, H1, hush)]
