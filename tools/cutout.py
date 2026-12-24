"""Cuts objects out of their pictures.  cutout.py stills out name name ...   (names may use * )  -> out/<name>.png holds how solid each point is"""
import glob, os, sys, time, torch, numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
from torchvision import transforms
from transformers import AutoModelForImageSegmentation
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); fs = sorted({f for n in sys.argv[3:] for f in glob.glob(os.path.join(src, n + ".*"))}); m = AutoModelForImageSegmentation.from_pretrained("ZhengPeng7/BiRefNet", trust_remote_code=True); torch.set_float32_matmul_precision("high"); m = m.to("cuda").eval().half()
tf = transforms.Compose([transforms.Resize((1024, 1024)), transforms.ToTensor(), transforms.Normalize([.485, .456, .406], [.229, .224, .225])]); t0 = time.time(); k = 0
for f in fs:
    o = os.path.join(out, os.path.splitext(os.path.basename(f))[0] + ".png")
    if os.path.exists(o): continue
    im = Image.open(f).convert("RGB"); im.thumbnail((2400, 2400))
    with torch.no_grad(): p = m(tf(im)[None].cuda().half())[-1].sigmoid()[0, 0].float().cpu().numpy()
    Image.fromarray((p * 255).astype(np.uint8)).resize(im.size, Image.LANCZOS).save(o); k += 1
print(k, "cut out in", round(time.time() - t0, 1), "s")
