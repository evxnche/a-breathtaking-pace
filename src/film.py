"""A Breathtaking Pace: what is on screen at every moment.   python film.py render from to out.mp4 [crf]   |   python film.py sheet from to step out.jpg cols cell"""
import sys, os, json, math, bisect, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from circles import CIRCLES
import act_a, act_b, act_c
# ======== first drop: one unbroken dive through every circle people ever made
A0 = TL.bar(TL.DROPA); A_CUTS = cuts((A0, 16, 6), (A0 + 96, 24, 4), (A0 + 192, 32, 3)); R0 = 408.
def hole(i): c = CIRCLES[i]; return clamp(c[4] / c[3], .17, .62)
def c_tex(i): c = CIRCLES[i]; return tex(c[0], c[6], disc=(c[1], c[2], c[3] * 1.012), size=1700, lvl=.21)
def dive(f, cs=A_CUTS, n0=0):
    """radius on screen of every circle near this moment"""
    i = at(cs, f); s, d = cs[i]; u = clamp((f - s) / d); e = .16 * u + .84 * u ** 2.5; R = {i: R0 * (1 / hole(i)) ** e}
    if i + 1 < len(cs): R[i + 1] = R[i] * hole(i)
    if i + 2 < len(cs): R[i + 2] = R[i + 1] * hole(i + 1)
    j = i
    while j > 0 and R[j] < 1250 and i - j < 5: R[j - 1] = R[j] / hole(j - 1); j -= 1
    return i, R
def turn(j, f): s, d = A_CUTS[j]; return (.55 if j % 2 else -.55) * ((f - s) / FPS) * 1.6 + (0 if CIRCLES[j][0][:2] in ("a_",) else 0)
def drop_a(f):
    i, R = dive(f); i1, Q = dive(f + SHUT); img = empty()
    for j in sorted(R):
        t = c_tex(j); c = CIRCLES[j]; r0 = R[j]; r1 = Q.get(j, r0 * 1.02)
        if r0 < 5: continue
        if i1 != i and j not in Q: r1 = r0
        k = (RR / r0); img = img * (1 - .62 * torch.exp(-((k - 1).clamp(min=0) / .055) ** 2) * (k > .9)) if j > min(R) else img
        img = over(img, draw(t, (W / 2, H / 2, c[1], c[2], r0 / c[3], turn(j, f)), (W / 2, H / 2, c[1], c[2], r1 / c[3], turn(j, f + SHUT))))
    s, d = A_CUTS[i]; b = (f - A0) // 4; g = ring(W / 2, H / 2, R0 * 1.035, 12, -1.9 + .9 * (b % 3), 6.75, 11 + b % 3); img = paint(img, g)
    return year(img, CIRCLES[i][5])

SECTIONS = [(A0, TL.bar(TL.CLOCK), drop_a), *act_a.SECTIONS, *act_b.SECTIONS, *act_c.SECTIONS]
def frame(f):
    CAM.update(x=1.1 * math.sin(f * 1.7) + .7 * math.sin(f * .61), y=1.3 * math.sin(f * 1.13 + 1) + .6 * math.sin(f * 2.9), z=1., r=0.)
    for a, b, fn in SECTIONS:
        if a <= f < b: return fn(f)
    return empty()
def shoot(f, **k): return finish(frame(f), f, **k)
if __name__ == "__main__":
    t0 = time.time(); mode, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    with torch.no_grad():
        if mode == "render":
            out = sys.argv[4]; crf = int(sys.argv[5]) if len(sys.argv) > 5 else 17; snd = f"{ROOT}/out/music.wav"; w = Writer(out, crf, os.environ.get("PRESET", "medium" if crf < 19 else "veryfast"), snd if os.path.exists(snd) and not os.environ.get("SILENT") else None, a / FPS)
            for f in range(a, b): w.add(shoot(f))
            w.close()
        else:
            st, out, cols, cw = int(sys.argv[4]), sys.argv[5], int(sys.argv[6]), int(sys.argv[7]); ch = cw * 9 // 16; fs = list(range(a, b, st)); S = Image.new("RGB", (cols * cw, -(-len(fs) // cols) * ch)); d = ImageDraw.Draw(S); F0 = ImageFont.truetype("DejaVuSans.ttf", max(10, cw // 26))
            for k, f in enumerate(fs):
                x = F.interpolate(shoot(f)[None].float(), (ch, cw), mode="area")[0].to(torch.uint8).permute(1, 2, 0).cpu().numpy(); S.paste(Image.fromarray(x), (k % cols * cw, k // cols * ch)); d.text((k % cols * cw + 4, k // cols * ch + 2), str(f), fill="#ff0", font=F0, stroke_width=1, stroke_fill="#000")
            S.save(out, quality=88)
    print(mode, a, b, round(time.time() - t0, 1), "s")
