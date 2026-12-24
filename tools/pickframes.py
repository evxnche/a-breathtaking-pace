"""python pickframes.py out.jpg cols cell f1 f2 ...   chosen moments of the film on one sheet"""
import sys, os
sys.path.insert(0, os.path.expanduser("~/f/src"))
from film import *
out, cols, cw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = []
for a in sys.argv[4:]:
    if "-" in a: r, st = (a.split(":") + ["1"])[:2]; x, y = r.split("-"); fs += list(range(int(x), int(y), int(st)))
    else: fs.append(int(a))
ch = cw * 9 // 16; S = Image.new("RGB", (cols * cw, -(-len(fs) // cols) * ch)); d = ImageDraw.Draw(S); F0 = ImageFont.truetype("DejaVuSans.ttf", max(10, cw // 26))
with torch.no_grad():
    for k, f in enumerate(fs):
        x = F.interpolate(shoot(f)[None].float(), (ch, cw), mode="area")[0].to(torch.uint8).permute(1, 2, 0).cpu().numpy(); S.paste(Image.fromarray(x), (k % cols * cw, k // cols * ch)); d.text((k % cols * cw + 4, k // cols * ch + 2), str(f), fill="#ff0", font=F0, stroke_width=1, stroke_fill="#000")
S.save(out, quality=88); print(out, len(fs))
