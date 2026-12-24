"""Measures every cut-out: where its tip, base, sides and middle are, as shares of the picture.  cutinfo.py cut lists/cutinfo.json"""
import glob, json, os, sys, numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
d, out = sys.argv[1:3]; I = json.load(open(out)) if os.path.exists(out) else {}
for f in sorted(glob.glob(d + "/*.png")):
    n = os.path.basename(f)[:-4]
    if n in I: continue
    im = Image.open(f).convert("L"); ar = im.width / im.height; im.thumbnail((1000, 1000)); m = np.asarray(im) > 128
    if m.mean() < .002: continue
    ys, xs = np.nonzero(m); h, w = m.shape; t = int(np.percentile(ys, .05)); b = int(np.percentile(ys, 99.9)); I[n] = dict(tip=[round(float(xs[ys <= t + h * .01].mean() / w), 4), round(t / h, 4)], base=round(b / h, 4), left=round(float(np.percentile(xs, .1) / w), 4), right=round(float(np.percentile(xs, 99.9) / w), 4), cx=round(float(xs.mean() / w), 4), cy=round(float(ys.mean() / h), 4), ar=round(ar, 4), area=round(float(m.mean()), 3)); print(n, I[n])
json.dump(I, open(out, "w"))
