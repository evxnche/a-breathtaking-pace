"""Second drop: everything people ever stood on end, everything they flew, every light they lit, everything they wrote."""
from kit import *
CUT = _INFO = json.load(open(f"{ROOT}/lists/cutinfo.json"))
T0, W0, L0, C0, C1 = (TL.bar(b) for b in (34, 38, 42, 45, 49))

# ======== towers: the clock's hand stands at midnight and becomes everything we ever raised
# (picture, year, height on screen, colour, (tip across, tip down, base down) if measured by hand, angle)
TOWERS = [
    ("t_gobekli~3", "9500 BC", 1010, "sat1.1"), ("n059~0", "2560 BC", 700, "sat1.2"), ("t_menhir~2", "2000 BC", 900, "nat"), ("t_obelisk~2", "1250 BC", 960, "sat1.1"), ("t_pharos~0", "280 BC", 930, "cream", (.65, .215, .86)), ("t_ziggurat~2", "851", 860, "sat1.15"), ("t_qutb~1", "1220", 1010, "sat1.2"), ("n006~0", "1508", 900, "cream", (.13, .22, .89), .42),
    ("t_babel~0", "1563", 880, "sat1.1", (.50, .0, 1.)), ("t_bigben~0", "1859", 1010, "nat"), ("t_cologne~2", "1880", 960, "cream", (.47, .03, .99)), ("t_washington~2", "1884", 950, "nat"), ("t_eiffel~0", "1888", 900, "nat"), ("t_strasbourg~0", "1890", 960, "sat1.1"), ("t_warden~2", "1904", 860, "cream"),
    ("t_woolworth~1", "1913", 960, "cream"), ("t_shukhov~1", "1922", 1000, "sat1.1"), ("t_goddard~0", "1926", 860, "cream", (.51, .11, .95)), ("t_chrysler~4", "1930", 1010, "nat"), ("t_empire~2", "1930", 900, "cream"), ("t_light~3", "1939", 860, "nat"), ("s_expo~0", "1939", 960, "cream", (.79, .0, .82)), ("t_vostok~2", "1961", 1000, "nat"), ("t_redstone~1", "1961", 930, "nat"), ("t_gemini~3", "1964", 900, "nat"), ("t_gemini~1", "1964", 900, "nat"), ("n_a11~1", "1969", 1000, "cream"), ("t_saturn~4", "1969", 930, "nat"),
    ("t_saturn2~3", "1969", 940, "cream"), ("n_sts1~2", "1981", 900, "nat"), ("n_shuttle~4", "1981", 900, "nat"), ("t_shuttle~2", "1996", 960, "nat"), ("t_turbine~1", "2008", 900, "nat"), ("t_falcon~2", "2016", 860, "nat"), ("t_ariane~2", "2021", 930, "nat"), ("t_ariane~0", "2021", 930, "nat"), ("n_sls~5", "2022", 930, "nat"), ("t_sls~0", "2022", 930, "nat"), ("x_isro~0", "2024", 960, "nat"), ("x_isro~2", "2024", 960, "nat"), ("t_soyuz~0", "2024", 930, "nat"), ("t_turbine~3", "2025", 900, "nat"), ("t_sls~5", "2026", 930, "nat"), ("t_starship~0", "2026", 960, "nat"),
]
T_CUTS = cuts((T0, 8, 6), (T0 + 48, 8, 6), (T0 + 96, 12, 4), (T0 + 144, 16, 3))
def climb(f): g = f - T0; return 9 * g + .115 * g * g
def tower_bg(f):
    y0, y1 = climb(f), climb(f + SHUT); t = wall(); k = ease((f - T0 - 112) / 30); S = 1980.; bg = draw(t, (W / 2, H / 2, .5, 1 - y0 / S, S, 0), (W / 2, H / 2, .5, 1 - y1 / S, S, 0), edge="reflection")[:3]; g = 1.05 - .42 * ((GY - 160) / 1000).clamp(0, 1) - .22 * ((GX - 960).abs() / 960) ** 2; bg = bg * g
    if k > 0: s = sky(f, 0, -y0 * .9, 2300, .04); s1 = tex("n116~0", lvl=.04, power=1.); q = lambda y: (W / 2, H / 2, .5, .5 - y * .9 / 2300 * s1.w / s1.h, 2300, 0); s = draw(s1, q(y0), q(y1), edge="reflection")[:3]; bg = bg * (1 - k) ** 1.5 + s * k + hexc("#0a1440")[:, None, None] * k * .55 * ((GY / 1080) ** 2)
    return bg
def tower(f):
    i = at(T_CUTS, f); s, d = T_CUTS[i]; it = TOWERS[i]; n, yr, hp, look = it[:4]; c = CUT[n]; tu, tv, bv = it[4] if len(it) > 4 and it[4] else (c["tip"][0], c["tip"][1], c["base"]); th = it[5] if len(it) > 5 else 0.
    img = tower_bg(f); t = tex(n, look, cut=True, lvl=.24, power=.7); S = hp * (t.w / t.h) / (bv - tv); ty = 165.
    m = calm(lambda: line(960, -30, 960, ty - 4, 11, 21 + boil(f), .7)); img = paint(img, m)
    img = shot(img, t, f, s, d, tu, tv, S=S, z0=1., z1=1.075, X=960, Y=ty + 34, Y1=ty, th=th, sh=.6, curve=lambda q: 1 - (1 - min(q, 1)) ** 2 + max(0, q - 1) * .1)
    return year(img, yr)

# ======== wings
# (picture, year, width on screen, colour, angle, (centre across, centre down) if measured by hand)
WINGS = [
    ("w_leonardo~1", "1485", 1350, "sat1.1"), ("w_leonardo~3", "1500", 1350, "sat1.1", 0., (.48, .74)), ("w_mont~0", "1783", 640, "cream"), ("n085~0", "1894", 1000, "cream"), ("n064~0", "1895", 1000, "cream"), ("w_wright2~0", "1902", 1450, "cream", -.19), ("w_wright2~1", "1902", 1400, "cream"), ("w_wright~0", "1903", 1350, "cream", .05),
    ("w_wright~3", "1903", 1500, "cream"), ("w_santos~1", "1909", 1500, "sat1.1"), ("w_bleriot~0", "1909", 1450, "sat1.1"), ("w_lindbergh~1", "1927", 1500, "cream"), ("w_lindbergh~2", "1927", 1100, "sat1.1"), ("y_airship~4", "1932", 1500, "cream", -.17), ("w_dc3~2", "1936", 1500, "nat"), ("n015~0", "1947", 1450, "white"),
    ("n_x1~2", "1951", 1500, "white"), ("w_comet~0", "1952", 1450, "white"), ("n_x1~3", "1952", 1400, "white"), ("n_x1~0", "1953", 1400, "white"), ("w_x1~0", "1954", 1150, "nat"), ("w_concorde~0", "1969", 1700, "nat"), ("w_747~1", "1969", 1600, "nat"), ("w_shuttle~4", "1977", 1450, "nat"), ("w_alba~2", "1980", 1350, "nat"), ("n020~0", "1984", 760, "nat"), ("w_sr71~0", "1994", 1500, "nat"), ("n_sr71~2", "1997", 1500, "nat"),
    ("n_sr71~4", "1997", 1500, "nat"), ("w_sr71~2", "1997", 1550, "nat"), ("w_helios~4", "1999", 700, "nat", 1.35), ("w_x15~1", "2001", 1400, "nat"), ("n_helios~1", "2001", 1600, "nat"), ("w_shuttle2~1", "2011", 1500, "nat"), ("w_iss~1", "2011", 900, "nat"), ("w_iss~3", "2011", 1500, "nat"), ("w_shuttle~1", "2011", 1450, "nat"), ("w_schlieren~4", "2018", 1000, "nat"), ("w_lindbergh~3", "2019", 800, "nat"), ("w_ingen~0", "2023", 1200, "nat"), ("w_x1~1", "2026", 1600, "nat"), ("w_x1~2", "2026", 1600, "nat"), ("w_x59~0", "2026", 1600, "nat"), ("w_x59~2", "2026", 1600, "nat"),
]
W_CUTS = cuts((W0, 8, 6), (W0 + 48, 8, 6), (W0 + 96, 12, 4), (W0 + 144, 16, 3))
def wing_bg(f):
    g = f - W0; rot = g * .055; b = g // 48
    if b == 0: return rays(960, 540, 14, rot, CREAM * .92, YEL * .92)
    if b == 1: return rays(960, 540, 14, rot, CREAM * .92, SKY * .82)
    if b == 2: return rays(960, 540, 14, rot, hexc("#1a2fa3") * .75, hexc("#3f63d8") * .85)
    return rays(960, 540, 14, rot, hexc("#0a1244"), hexc("#2140b4"), 1.3) + sky(f, g * 30, 0, 2300, .03)
def wing(f):
    i = at(W_CUTS, f); s, d = W_CUTS[i]; it = WINGS[i]; n, yr, wp, look = it[:4]; c = CUT[n]; th = it[4] if len(it) > 4 else 0.; u, v = it[5] if len(it) > 5 else ((c["left"] + c["right"]) / 2, c["cy"])
    img = wing_bg(f); img = paint(img, calm(lambda: line(-20, 548, 1940, 536, 11, 31 + boil(f), 1.2))); t = tex(n, look, cut=True, lvl=.24, power=.7, box=(0, 0, 1, .935) if n == "w_mont~0" else None); S = wp / (c["right"] - c["left"]); k = 1 if i % 2 else -1
    img = shot(img, t, f, s, d, u, v, S=S, z0=.955, z1=1.05, X=960 - 26 * k, X1=960 + 14 * k, th=th, sh=.5); return year(img, yr, ink=f < W0 + 96)

# ======== light: one bright point that never moves
# (picture, year, point across, point down, colour, widest allowed)
LIGHTS = [
    ("l_fire~0", "400,000 BC", .52, .40, "sat1.15", 0), ("l_candle~4", "500 BC", .475, .46, "sat1.1", 0), ("l_latour~1", "1640", .50, .50, "sat1.1", 0), ("l_coal~0", "1801", .53, .52, "sat1.15", 0),
    ("l_menzel~0", "1875", .51, .55, "rust", 0), ("l_edison~2", "1879", .46, .43, "nat", 0), ("l_teslacoil~0", "1891", .54, .30, "sat1.1", 0), ("l_tesla~1", "1899", .30, .35, "blue", 4200), ("l_buffalo~0", "1901", .46, .42, "gold", 0), ("l_neon~2", "1910", .50, .43, "sat1.15", 0), ("l_steel~4", "1942", .45, .62, "red", 0), ("@laser", "1960", .5, .5, "nat", 0),
    ("s_reactor~0", "1967", .50, .50, "sat1.1", 0), ("l_fiber~4", "1970", .50, .50, "sat1.1", 0), ("l_plasma~0", "1971", .50, .50, "sat1.1", 2400), ("l_nova~0", "2005", .53, .45, "sat1.2", 0), ("l_guide~0", "2010", .50, .30, "sat1.2", 0), ("l_city~0", "2012", .50, .60, "sat1.2", 0), ("l_neon~1", "2019", .50, .50, "sat1.15", 0), ("l_times~2", "2019", .58, .42, "sat1.1", 0), ("c_bhole~2", "2019", .50, .50, "nat", 2600), ("l_webb~0", "2022", .42, .385, "sat1.2", 0), ("c_nif~0", "2022", .46, .48, "sat1.1", 0), ("l_flare~0", "2024", .50, .50, "nat", 2300),
]
L_CUTS = cuts((L0, 4, 12), (L0 + 48, 8, 6), (L0 + 96, 12, 4))
def light_pic(i, f, dim=1.):
    s, d = L_CUTS[i]; n, yr, u, v, look, cap = LIGHTS[i]
    if n == "@laser": c = clip("light", 219.4, 220.6, "sat1.2", lvl=.16); t = c.fr((f - s) / 30); u, v = .40, .52; cap = 0
    else: t = tex(n, look, lvl=.15, power=.7)
    return shot(empty(), t, f, s, d, u, v, z0=1.02, z1=1.02 + .022 * d, cap=cap or None)
def light(f):
    i = at(L_CUTS, f); s, d = L_CUTS[i]; img = light_pic(i, f)
    if i and f - s < 5: img = img + light_pic(i - 1, s - 1 + (f - s) * .5) * .42 * math.exp(-(f - s) / 1.6)
    q = (f - L0) / 144; col = mix(hexc("#ffb14a"), hexc("#bcd4ff"), ease(q)); r = torch.hypot(GX - 960, GY - 540); k = .55 + .7 * kick(f, .14); g = 1.5 * torch.exp(-(r / 15) ** 2) + .42 * torch.exp(-r / 60) + .10 * torch.exp(-r / 300) + .28 * torch.exp(-((GY - 540) / 3.2) ** 2 - ((GX - 960).abs() / 420) ** 1.3); img = img + col[:, None, None] * g * k
    return year(loop(img, f, 74, w=7.5, seed=51), LIGHTS[i][1])

# ======== code: rows and columns, from clay to silicon
# (picture, year, colour, point across, point down, how far in)
CODES = [
    ("mg_cunei~2", "1900 BC", "sat1.1", .5, .5, 1.5), ("mg_papyrus~2", "1400 BC", "sat1.1", .48, .5, 1.45), ("eg_oracle~2", "1200 BC", "gold", .5, .55, 1.4), ("mg_cunei~1", "500 BC", "sat1.1", .48, .52, 2.1), ("mg_papyrus~0", "300 BC", "sat1.1", .5, .5, 1.05), ("eg_rosetta~1", "196 BC", "inv:cream", .5, .5, 1.3), ("mg_manuscript~2", "1350", "sat1.2", .5, .5, 1.6), ("g_gutenberg~4", "1455", "nat", .5, .5, 1.05), ("g_sanskrit~1", "1756", "sat1.1", .7, .5, 1.05), ("g_loom~1", "1804", "sat1.1", .5, .6, 1.5), ("g_babbage~5", "1864", "inv:blue", .5, .5, 1.1), ("g_typewriter~2", "1940", "sat1.1", .5, .5, 1.05),
    ("g_enigma~2", "1940", "nat", .5, .5, 1.02), ("g_colossus~0", "1944", "gold", .45, .45, 1.1), ("g_eniac~0", "1945", "sat1.2", .5, .5, 1.05), ("g_eniac~2", "1946", "blue", .45, .5, 1.05), ("g_vacuum~0", "1951", "gold", .5, .5, 1.05), ("g_vacuum~2", "1954", "sat1.1", .5, .5, 1.1), ("g_vacuum~3", "1954", "sat1.1", .5, .5, 1.05), ("g_punch~0", "1964", "blue", .5, .5, 1.05), ("g_core~6", "1964", "sat1.1", .5, .5, 1.05), ("g_ibm~4", "1965", "cyan", .5, .5, 1.05), ("g_agc~0", "1969", "gold", .5, .27, 1.0),
    ("g_core~7", "1973", "gold", .5, .5, 1.05), ("g_core~3", "", "violet", .5, .5, 1.05), ("g_core~5", "", "sat1.1", .5, .5, 1.05), ("g_rope~0", "1974", "sat1.1", .5, .5, 1.05), ("g_die~0", "1985", "sat1.2", .5, .5, 1.02), ("g_die~1", "1985", "sat1.2", .5, .5, 1.05), ("g_die~2", "1985", "sat1.2", .5, .5, 1.05), ("g_die~3", "1985", "violet", .5, .5, 1.05), ("g_die2~3", "1994", "sat1.2", .5, .5, 1.02), ("g_die2~6", "1994", "sat1.2", .5, .5, 1.02), ("g_die2~7", "1994", "sat1.1", .5, .45, 1.3), ("g_die~11", "2004", "sat1.2", .5, .5, 1.1), ("g_die~4", "2004", "sat1.2", .5, .5, 1.3), ("g_die~6", "2006", "sat1.2", .5, .5, 1.1), ("g_die~9", "2004", "cyan", .5, .5, 1.1), ("g_datacenter~3", "2021", "blue", .5, .5, 1.02), ("g_pcb~0", "2025", "sat1.1", .5, .5, 1.02),
    ("g_die~6", "2006", "gold", .4, .4, 2.6), ("g_die~11", "2004", "blue", .6, .6, 2.6), ("g_wafer~2", "1989", "gold", .5, .5, 1.7), ("g_wafer~4", "2014", "sat1.2", .5, .5, 1.5), ("g_pcb~5", "2023", "green", .5, .4, 1.1), ("g_pcb~2", "", "gold", .5, .5, 1.1), ("mg_tiles~3", "1300s", "sat1.1", .5, .5, 1.1), ("mg_tiles~2", "1200s", "green", .5, .5, 1.7), ("c_lotf~2", "1619", "blue", .5, .5, 1.1), ("g_cityg~2", "2013", "gold", .5, .45, 1.3), ("n_citynight~6", "2013", "sat1.2", .5, .5, 1.1), ("n_citynight~5", "2013", "cyan", .5, .5, 1.1), ("n_citynight~7", "2013", "sat1.2", .5, .5, 1.1), ("n_citynight~4", "2013", "sat1.2", .5, .6, 1.2), ("n_citynight~1", "2014", "red", .5, .5, 1.2), ("g_cityg~1", "2009", "sat1.35", .60, .52, 1.7), ("l_lichten~1", "2016", "blue", .5, .5, 1.2), ("a_neuron~3", "2023", "sat1.3", .5, .5, 1.1), ("a_neuron~0", "2023", "sat1.2", .5, .5, 1.1), ("a_crystal~5", "2015", "sat1.2", .5, .5, 1.1), ("a_bubble~3", "1973", "sat1.2", .5, .55, 1.1), ("c_opte~2", "2005", "sat1.3", .5, .5, 1.1), ("a_neuron~5", "2022", "sat1.3", .5, .6, 1.2), ("a_neuron~1", "2026", "sat1.2", .5, .5, 1.1),
]
C_CUTS = cuts((C0, 12, 4), (C0 + 48, 12, 4), (C0 + 96, 16, 3), (C0 + 144, 24, 2))
MORSE = (("H", "...."), ("U", "..-"), ("M", "--"), ("A", ".-"), ("N", "-."))
def morse(img, f):
    """the machines spell one word: a red mark for every beep"""
    u, x0, k, g = 0, 172., 36., (f - C0) / 3; m = None; words_ = []
    for c, code in MORSE:
        a = u
        for s in code:
            n = 1 if s == "." else 3
            if g >= u: q = clamp((g - u + .34) / n); l = calm(lambda: line(x0 + u * k, 540, x0 + (u + n) * k - 6, 540, 30, 70 + u + 100 * boil(f), .5, max(q, .2))); m = l if m is None else torch.maximum(m, l)
            u += n + 1
        if g >= u - 1.3: words_.append((c, x0 + (a + u - 1) / 2 * k - 3))
        u += 2
    if m is None: return img
    b = torch.exp(-((GY - 572).abs() / 80) ** 4); img = img * (1 - .62 * b * ease((g + 1) / 3)); img = paint(img, m, None, 1.)
    for c, x in words_: img = caption(img, c, 612, 60, x=x, dark=.5)
    return img
def code(f):
    i = at(C_CUTS, f); s, d = C_CUTS[i]; n, yr, look, u, v, z = CODES[i]; t = tex(n, look, lvl=.2, power=.8); img = shot(empty(), t, f, s, d, u, v, z0=z, z1=z * (1 + .012 * d), X=960 + (10 if i % 2 else -10), X1=960)
    return year(morse(img, f), yr)
SECTIONS = [(T0, W0, tower), (W0, L0, wing), (L0, C0, light), (C0, C1, code)]
