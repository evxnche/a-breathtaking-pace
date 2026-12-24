"""The giant rocket, the count, the last drop, and the dark."""
from kit import *
from act_a import pic, film, fire, sparks, cave_hand, R
FACE = json.load(open(f"{ROOT}/lists/faces.json"))
B0, L1, S0_, S1_ = (TL.bar(b) for b in (49, 57, 71, 75))

# ======== the giant rocket
def ruler(img, f, x, y0, y1, u, tick=108., off=0., seed=80):
    """a height measured by hand, in red"""
    if u <= 0: return img
    b = boil(f); m = calm(lambda: line(x, y0, x, y1, 11, seed + b, .8, u)); L = abs(y1 - y0) * u; d = 1 if y1 > y0 else -1; k = 0
    while True:
        y = off % tick + k * tick
        if y > L or k > 14: break
        j = int(k + off // tick); m = torch.maximum(m, calm(lambda: line(x - (30 if j % 5 else 52), y0 + d * y, x + 3, y0 + d * y, 8.5, seed + 10 + (j + b) % 30, .5))); k += 1
    return paint(img, m)
METALS = [("@mh:605:606.5", .60, .40, 1.05, "gold"), ("@steel:284:285.5", .33, .40, 1.1, "red"), ("@mh:563.5:565", .47, .45, 1.1, "gold"), ("@steel:825:826.5", .45, .45, 1.05, "red"), ("@mh:997.5:999", .60, .50, 1.05, "gold"), ("l_steel~6", .47, .45, 1.1, "sat1.15"), ("@mh:317.5:319", .52, .50, 1.1, "red"), ("g_core~3", .5, .5, 1.2, "gold")]
M_CUTS = chain(2472, 12, 9, 9, 6, 6, 4, 3)
NEW = [("a_crystal~0", .5, .5, 1.05, "sat1.2"), ("a_crystal~7", .5, .5, 1.05, "sat1.15"), ("a_crystal~2", .5, .5, 1.05, "sat1.2"), ("a_soap~0", .5, .5, 1.3, "sat1.3"), ("a_ferro~0", .5, .45, 1.15, "sat1.1"), ("a_soap~3", .45, .5, 1.05, "sat1.2"), ("a_crystal~4", .55, .5, 1.05, "sat1.25"), ("g_wafer~4", .5, .5, 1.2, "sat1.25"), ("n_jwst~3", .52, .48, 1.05, "sat1.2"), ("c_aperture~1", .5, .5, 1.0, "cyan")]
N_CUTS = chain(2521, 12, 9, 9, 7, 6, 5, 4, 4, 4, 3)
def pick(list_, cs, f, lvl=.18):
    i = min(at(cs, f), len(list_) - 1); s, d = cs[i]; n, u, v, z, look = list_[i][:5]
    if n[0] == "@": a = n[1:].split(":"); c = clip(a[0], float(a[1]), float(a[2]), look, lvl=lvl); t = c.fr((f - s) / 30, 1.)
    else: t = tex(n, look, lvl=lvl)
    return shot(empty(), t, f, s, d, u, v, z0=z, z1=z * (1 + .011 * d), edge="border")
def count(f):
    """four, three, two, one: an old film leader, wound by a red hand"""
    i = min(3, (f - 2640) // 24); g = (f - 2640) % 24; s = 2640 + 24 * i; q = g / 24
    bg = [lambda: pic("n_vab~1", f, s, 24, .53, .33, 1.12, 1.22, "blue", lvl=.12), lambda: pic("s_mission~3", f, s, 24, .5, .55, 1.0, 1.1, "gold", lvl=.12), lambda: pic("s_crowd~0", f, s, 24, .52, .50, 1.05, 1.15, "red", lvl=.12), lambda: pic("n_f1~6", f, s, 24, .62, .55, 1.0, 1.15, "gold", lvl=.12)][i]()
    if i == 3 and g >= 13: bg = bg * math.exp(-(g - 13) / 2.2)                       # the held breath before ignition
    an = torch.remainder(torch.atan2(GX - 960, -(GY - 540)), 2 * math.pi) / (2 * math.pi); sw = ((q + SHUT / 24 - an) * 260).clamp(0, 1); bg = bg * (.42 + .75 * sw); x = ((GX - 960).abs() < 1.6) | ((GY - 540).abs() < 1.6); bg = bg * (1 - .55 * x) ; b = boil(f)
    img = loop(loop(bg, f, 470, seed=61), f, R, seed=11); img = hand(img, f, 360 * q, 470, r0=0, r1=.985, w=14)
    p = 1 + .22 * math.exp(-g / 2.4); m, sh, big = words("4321"[i], 640, "12-Regular", feat="lnum"); yy, xx = torch.nonzero(m > .5, as_tuple=True); vy = float(yy.min() + yy.max()) / 2 / m.shape[0]; ux = float(xx.min() + xx.max()) / 2 / m.shape[1]; t = Tex(torch.stack([m * float(CREAM[0]), m * float(CREAM[1]), m * float(CREAM[2]), m])); sd = Tex(torch.stack([big * 0, big * 0, big * 0, big * .75])); a = min(1., (24 - g) / 3) if i == 3 else 1.
    img = over(img, draw(sd, (960, 540, .5 + (ux - .5) * m.shape[1] / big.shape[1], .5 + (vy - .5) * m.shape[0] / big.shape[0], big.shape[1] * p, 0)), a); img = over(img, draw(t, (960, 540, ux, vy, m.shape[1] * p, 0)), a); return speak(img, f)
def build(f):
    if f < 2410:                                                                    # dusk, 1967: the first of them
        q = (f - 2352) / 58; t = tex("t_saturn~3", "sat1.2", lvl=.13, size=2600); on = 1 - math.exp(-(f - 2352) / 7); img = shot(empty(), t, f, 2352, 58, .47, .665, S=2050, z0=1.06, z1=1.0, v1=.435, curve=lambda q: ease(q)) * on; img = ruler(img, f, 560, 930, 90, eout((f - 2374) / 40, 2)); return speak(img, f)
    if f < 2472:                                                                    # up the side of it, all 363 feet
        q = (f - 2410) / 62; e = lambda g: ease(clamp((g - 2410) / 60)) * .85 + .15 * clamp((g - 2410) / 60); t = tex("t_saturn2~3", "cream", lvl=.2, size=2600); S = 3300.; v = lambda g: mix(.73, .185, e(g)); img = over(empty(), draw(t, (960, 540, .545, v(f), S, 0), (960, 540, .545, v(f + SHUT), S, 0), edge="border")); px = (.73 - v(f)) * S * t.h / t.w; img = ruler(img, f, 600, -20, 1100, 1., 108., px % 540.)
        if f > 2440: img = caption(img, "363 ft", 540, 64, a=ease((f - 2440) / 8), x=430)
        return speak(img, f)
    if f < 2521: return speak(pick(METALS, M_CUTS, f), f)
    if f < 2584: return speak(pick(NEW, N_CUTS, f, .19), f)
    if f < 2604: return speak(pic("n_glenn~3", f, 2584, 20, .54, .28, 1.0, 1.10, "sat1.1", lvl=.17), f)
    if f < 2620: return speak(pic("n008~0", f, 2604, 16, .52, .13, 2.1, 2.35, "nat", lvl=.17), f)
    if f < 2640: return speak(pic("n020~0", f, 2620, 20, .56, .325, 1.75, 1.0, "sat1.1", lvl=.18, curve=lambda x: eout(x, 2)), f)
    return count(f)

# ======== last drop: every launch, burning in the same place
FY = 640.
FIRES = [  # (picture, year, flame across, flame down, how close, colour)
    ("@artemis_slomo:47:48.8", "2026", .492, .60, 1.55, "sat1.2"), ("n_art2~9", "2026", .55, .74, 1.25, "sat1.15"), ("@artemis_low:44:46", "2026", .52, .60, 2.3, "sat1.2"), ("t_sls~1", "2026", .50, .56, 1.0, "sat1.1"), ("@artemis_slomo:58:60", "2026", .49, .50, 1.15, "sat1.2"), ("t_sls~5", "2026", .51, .52, 1.0, "sat1.15"),
    ("t_gemini~1", "1964", .60, .80, 1.0, "sat1.15"), ("t_saturn~2", "1967", .45, .83, 1.0, "sat1.2"), ("@apollo11:20:20.8", "1969", .50, .62, 1.25, "sat1.1"), ("n012~0", "1969", .47, .79, 1.0, "sat1.15"), ("n_a11~2", "1969", .45, .55, 1.0, "gold"), ("n_a11~4", "1969", .42, .66, 1.0, "sat1.15"), ("n013~0", "1969", .55, .52, 1.0, "sat1.15"), ("@apollo11_25th:824.6:825.6", "1969", .53, .75, 1.05, "sat1.15"), ("n_a11~7", "1969", .50, .33, 1.0, "red"),
    ("n_sts1~0", "1981", .50, .62, 1.0, "sat1.1"), ("n_sts1~3", "1981", .52, .60, 1.0, "sat1.1"), ("n_shuttle~1", "1985", .45, .43, 1.0, "blue"), ("n_shuttle~0", "1990", .57, .65, 1.0, "gold"), ("n_shuttle~5", "2000", .54, .50, 1.0, "violet"), ("n094~0", "2007", .72, .62, 1.0, "sat1.15"), ("@sts133:14:15", "2011", .50, .60, 1.4, "sat1.2"),
    ("t_falcon~0", "2016", .35, .24, 1.0, "sat1.2"), ("n035~0", "2018", .39, .55, 1.1, "sat1.15"), ("n036~0", "2018", .34, .66, 1.1, "sat1.15"), ("t_falcon~4", "2018", .49, .42, 1.0, "sat1.15"), ("n_sls~3", "2022", .74, .27, 1.0, "nat"), ("n_sls~7", "2022", .58, .60, 1.0, "sat1.1"), ("n_sls~5", "2022", .48, .72, 1.0, "sat1.1"), ("x_lvm3~0", "2023", .50, .66, 1.3, "sat1.2"), ("x_isro~1", "2024", .47, .58, 1.0, "sat1.15"), ("x_isro~0", "2024", .50, .62, 1.0, "sat1.15"), ("x_isro~3", "2024", .60, .45, 1.0, "sat1.15"), ("n_art2~8", "2026", .49, .48, 1.2, "sat1.15"), ("n_art2~7", "2026", .515, .42, 1.0, "sat1.15"), ("n_art2~5", "2026", .51, .43, 1.6, "sat1.15"),
]
X_CUTS = chain(2736, 12, 12, 12, 12, 24, 24) + cuts((2832, 8, 6), (2880, 12, 4), (2928, 10, 4))
def launch(f):
    if f < 2968:
        i = min(at(X_CUTS, f), len(FIRES) - 1); s, d = X_CUTS[i]; n, yr, u, v, z, look = FIRES[i]
        if n[0] == "@": a = n[1:].split(":"); c = clip(a[0], float(a[1]), float(a[2]), look, lvl=.2); t = c.fr((f - s) / 30, 1.)
        else: t = tex(n, look, lvl=.2)
        img = shot(empty(), t, f, s, d, u, v, z0=z, z1=z * (1 + .010 * d), Y=FY, edge="border"); r = torch.hypot((GX - 960) * 1.15, GY - FY); img = img + hexc("#ffbf70")[:, None, None] * (.30 * torch.exp(-r / 150) + .06 * torch.exp(-r / 420)) * (.7 + .6 * kick(f, .12)); img = flash(img, 1.15 * math.exp(-(f - 2736) / 2.4), hexc("#fff0d2")); img = rush(img, .10 * math.exp(-(f - s) / 1.3), 8, 960, FY)
        return speak(img, f) if talking(f) else year(img, yr)
    if f < 2980: return speak(pic("s_crowd~3", f, 2968, 12, .40, .48, 1.0, 1.12, "sat1.15", lvl=.2), f)
    if f < 2992: return speak(film("percy_joy", 45.7, 46.6, f, 2980, .5, .55, 1.05, "sat1.15", d=12, lvl=.2), f)
    if f < 3006: return speak(film("artemis_slomo", 334, 335.5, f, 2992, .56, .56, 1.5, "sat1.15", d=14, lvl=.18, z1=1.2), f)
    return speak(pic("n_a8~1", f, 3006, 18, .55, .50, 1.75, 1.02, "sat1.15", lvl=.13, curve=lambda x: eout(x, 2.4)), f)

# ======== one face: eyes held in the same place for three thousand years
PEOPLE = ["n083~0", "n022~0", "n039~0", "n038~0", "n082~0", "n078~0", "n062~0", "n055~0", "n000~0", "n045~0", "n002~0", "n067~0", "n076~0", "n068~0", "n030~0", "n115~0", "n103~0", "n032~0", "n084~0", "n117~0", "n043~0", "n101~0", "n074~0", "n017~0", "n016~0", "n098~0", "n010~0", "n050~0", "n004~0", "n119~0", "n089~0", "n072~0", "n057~0", "n047~0", "n070~0", "n056~0"]
Q_CUTS = cuts((3024, 8, 6), (3072, 12, 4), (3120, 16, 3))
def face_layer(n, f, s, d, dist=372.):
    e = FACE[n]; t = tex(n, "sat1.05", lvl=.2, size=2600); ar = t.w / t.h; dx, dy = e["r"][0] - e["l"][0], (e["r"][1] - e["l"][1]) / ar; S = dist / math.hypot(dx, dy); u, v = (e["l"][0] + e["r"][0]) / 2, (e["l"][1] + e["r"][1]) / 2; k = 1 + .20 * (f - 3024) / 144; k1 = 1 + .20 * (f + SHUT - 3024) / 144; th = -math.atan2(dy, dx); uu = u + ((GX - 960) * math.cos(th) + (GY - 455) * math.sin(th)) / (S * k); m = (uu / .09).clamp(0, 1) * ((1 - uu) / .09).clamp(0, 1); return draw(t, (960, 455, u, v, S * k, th), (960, 455, u, v, S * k1, th), edge="border")[:3] * m * m * (3 - 2 * m)
def faces(f):
    i = at(Q_CUTS, f); s, d = Q_CUTS[i]; img = face_layer(PEOPLE[i], f, s, d)
    if i and f - s < 1: img = img * .72 + face_layer(PEOPLE[i - 1], f, s, d) * .28
    r = torch.hypot((GX - 960) / 1.05, GY - 520); img = img * (1.06 - .93 * ((r - 330) / 620).clamp(0, 1) ** .9); return speak(img, f)

# ======== hands, then footprints
HANDS = [("q_stencil~5", "", 0, 0, 0, "sat1.1", 0.), ("n006~0", "1508", .385, .45, 2600, "sat1.15", 0.), ("h_adam~2", "1511", .47, .42, 2300, "sat1.1", 0.), ("n042~0", "1895", .50, .47, 2000, "gold", 0.), ("@mh:116.6:117.4", "1936", .55, .66, 2700, "cream", 0.), ("n_voyager~0", "1977", .42, .52, 1900, "blue", 0.), ("n_robonaut~4", "2003", .585, .565, 3300, "sat1.1", 0.), ("n_robonaut~0", "2004", .30, .50, 2500, "sat1.1", 0.), ("h_robonaut~0", "2010", .495, .823, 3900, "sat1.1", 0.), ("h_prosth~2", "2016", .53, .37, 1900, "sat1.1", 0.), ("h_glove~4", "2019", .46, .555, 2100, "sat1.05", 0.), ("h_adam~1", "1511", .487, .40, 4300, "sat1.1", 0.)]
H_CUTS = cuts((3168, 12, 4))
STEPS = [("n014~0", "1969", .52, .65, 2.0, "nat"), ("n_boot~1", "1969", .52, .63, 1.7, "blue"), ("h_boot~1", "1969", .30, .35, 1.6, "gold"), ("n_aldrin~1", "1969", .50, .60, 1.2, "sat1.1"), ("n079~0", "1968", .58, .50, 1.6, "sat1.2"), ("s_mission~2", "1972", .45, .48, 1.2, "sat1.1"), ("n106~0", "1972", .50, .50, 1.0, "sat1.15"), ("n_mccandless~0", "1984", .54, .22, 1.5, "sat1.15"), ("n_rover~0", "2021", .72, .48, 1.2, "sat1.1"), ("w_ingen~0", "2023", .62, .54, 1.7, "sat1.1"), ("n_cupola~1", "2026", .55, .45, 1.05, "sat1.15"), ("n_a8~1", "2026", .55, .50, 1.05, "sat1.15")]
F2_CUTS = cuts((3216, 12, 4))
def touch(f):
    if f < 3216:
        i = at(H_CUTS, f); s, d = H_CUTS[i]; n, yr, u, v, S, look, th = HANDS[i]
        if n[0] == "@": a = n[1:].split(":"); t = clip(a[0], float(a[1]), float(a[2]), look, lvl=.2).fr((f - s) / 30, 1.)
        else: t = tex(n, look, lvl=.2, size=2600)
        img = shot(empty(), t, f, s, d, u, v, S=S, z0=1., z1=1.05, th=th, edge="border") if S else cave_hand(f, 1.02 + .012 * (f - s), look) * 1.35
        img = loop(img, f, R, seed=11); return year(img, yr) if yr else img
    i = at(F2_CUTS, f); s, d = F2_CUTS[i]; n, yr, u, v, z, look = STEPS[i]; return year(shot(empty(), tex(n, look, lvl=.18), f, s, d, u, v, z0=z, z1=z * 1.05, edge="border"), yr)

# ======== the whole of it again, in under five seconds
ALL = """q_stencil~5:.505:.52:.8 s_chauvet~1:.6:.45:1.1 y_dolmen~4:.55:.52:1.3 n059~0:.5:.45:1.1 s_ur~0:.5:.5:1.2 y_stonehenge~0:.52:.72:1.4 c_phaistos~1:.53:.515:1.4 y_parthenon~1:.72:.42:1 c_pantheon~2:.474:.407:1.2 c_rose2~2:.5:.493:1.1 g_gutenberg~4:.5:.5:1.1 c_vitruvian~0:.507:.416:1.1 n006~0:.42:.5:1 c_copern~0:.503:.517:1.1 c_cellarius~2:.495:.505:1.3 h_mechanic~3:.505:.52:1.4
w_mont~0:.5:.38:1 c_phenak~8:.5:.5:1.05 n110~0:.42:.42:1.1 s_turner~1:.57:.5:1 c_locowheel~0:.53:.516:1.1 n107~0:.5:.45:1.3 x_bulb~1:.48:.385:1 n113~0:.47:.4:1.2 n042~0:.5:.45:1.1 l_tesla~1:.3:.35:1 n118~0:.6:.42:1.5 n032~0:.46:.33:1 s_modelt~3:.45:.5:1 c_petri~0:.4975:.5:1.2 w_lindbergh~1:.45:.35:1.1 y_airship~4:.5:.5:1 t_empire~2:.4:.35:1.2 g_enigma~4:.5:.5:1.1 h_rosie~2:.45:.39:1.1 g_eniac~2:.45:.5:1 n015~0:.5:.4:1.5 y_dna~0:.5:.5:1 g_punch~0:.5:.5:1.1 n099~0:.8:.33:1.2
n119~0:.44:.33:1 n_glenn~1:.52:.2:1 n102~0:.5:.5:1 n079~0:.58:.5:1.6 n012~0:.47:.6:1 n007~0:.52:.2:1.5 n014~0:.52:.65:2 n_a11~2:.45:.45:1 g_agc~0:.5:.27:1 n106~0:.5:.5:1 c_voyager~0:.5:.5:1 n_sts1~2:.5:.6:1 g_mac~1:.5:.4:1 n020~0:.58:.3:1.5 g_wafer~2:.5:.5:1.5 c_cd~1:.5:.5:1 w_shuttle2~1:.5:.5:1 n_x1~0:.5:.5:1 g_die~6:.5:.5:1.2 n056~0:.42:.31:1 a_nebula~4:.5:.5:1.1 c_atlas~2:.495:.44:1 c_opte~2:.5:.5:1.1 c_nif~0:.46:.48:1
h_robonaut~0:.495:.823:1 n_iss~4:.5:.45:1.1 c_jwst~0:.508:.474:1.2 c_cupola~3:.5:.5:1.2 n_citynight~4:.5:.6:1.1 h_prosth~2:.53:.4:1 l_fiber~4:.5:.5:1 n021~0:.51:.4:1.3 n035~0:.39:.55:1.1 n018~0:.507:.475:1.6 c_chute~0:.416:.5:1.2 n_rover~0:.72:.48:1.2 n116~0:.42:.385:1 l_pillars~2:.6:.35:1 x_lvm3~0:.5:.66:1.3 a_neuron~1:.51:.51:1.1 g_pcb~0:.5:.5:1 a_galaxy~2:.525:.46:1.2 w_x59~0:.5:.55:1.2 t_sls~5:.51:.5:1 n_a8~1:.55:.5:1.05 a_neuron~0:.5:.5:1.1 l_flare~0:.5:.5:1.1 n_sun~4:.5:.5:1.6""".split()
YEARS = "-,33,000 BC,3500 BC,2560 BC,2600 BC,2500 BC,1700 BC,432 BC,126,1235,1455,1492,1508,1543,1660,1695,1783,1833,1831,1844,1900,1878,1879,1889,1895,1899,1903,1904,1913,1928,1927,1932,1930,1940,1942,1946,1947,1952,1964,1957,1961,1962,1962,1968,1969,1969,1969,1969,1969,1972,1977,1981,1984,1984,1989,1982,2011,1953,2006,2002,2007,2005,2005,2022,2010,2001,2011,2012,2013,2016,1970,2016,2018,2019,2021,2021,2022,2023,2023,2026,2025,2025,2026,2026,2026,2023,2024,2014".replace(" BC", "~").split(",")
def _years():
    o, k = [], 0
    while k < len(YEARS):
        a = YEARS[k]
        if a.isdigit() and k + 1 < len(YEARS) and YEARS[k + 1].endswith("~") and len(a) <= 2: a = a + "," + YEARS[k + 1]; k += 1
        o.append(a.replace("~", " BC")); k += 1
    return o
YEARS = _years(); assert len(YEARS) == len(ALL)
_when = lambda y: -1e6 if y == "-" else -int(y[:-3].replace(",", "")) if y.endswith("BC") else int(y)
_o = sorted(range(len(ALL)), key=lambda i: _when(YEARS[i])); ALL, YEARS = [ALL[i] for i in _o], [YEARS[i] for i in _o]        # the years only ever climb
Z_CUTS = cuts((3264, 16, 3), (3312, 24, 2), (3360, 48, 1))
def everything(f):
    i = min(at(Z_CUTS, f), len(ALL) - 1); s, d = Z_CUTS[i]; n, u, v, z = ALL[i].split(":"); u, v, z = float(u), float(v), float(z); q = (f - 3264) / 144; img = cave_hand(f, 1.02 + .02 * (f - s), "sat1.12") * 1.35 if n == "q_stencil~5" else shot(empty(), tex(n, "sat1.12", lvl=.2, power=.85), f, s, d, u, v, z0=z, z1=z * (1 + .03 * d), edge="border", cap=4200); img = rush(img, .02 + .09 * q ** 2, 7); img = loop(img, f, R * (1 + .02 * kick(f)), seed=11)
    if f >= 3396: k = (f - 3396) / 12; img = flash(img, 1.5 * k ** 2, hexc("#fff3dc")) + torch.exp(-(RR / (120 + 500 * k)) ** 2) * hexc("#ffe2a8")[:, None, None] * 2.2 * k
    return year(img, YEARS[i].strip("-"))

# ======== and then the dark, and one more spark
def silence(f):
    if f < 3480 or f >= 3582: return empty()
    g = f - 3480; k = 1.25 * math.exp(-g / 3.2) + .34 * ease(g / 16) * (1 - ease((g - 46) / 36)); img = fire(cave_hand(f, 1.), f, 1080, 660, 640, k, 0.); img = sparks(img, f, 3480, 1290, 800, 34, 21, 1.); return caption(img, "tomorrow.", 1010, 46, a=ease((g - 22) / 8) * (1 - ease((g - 78) / 16)))
SECTIONS = [(B0, L1, build), (L1, 3024, launch), (3024, 3168, faces), (3168, 3264, touch), (3264, S0_, everything), (S0_, S1_, silence)]
