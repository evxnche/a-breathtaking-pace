"""Finds eyes in portraits, only to line the pictures up.  faces.py stills out.json name name ..."""
import cv2, glob, json, os, sys, urllib.request, numpy as np
src, out = sys.argv[1:3]; M = "tools/yunet.onnx"
if not os.path.exists(M): urllib.request.urlretrieve("https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx", M)
D = cv2.FaceDetectorYN.create(M, "", (320, 320), .5, .3, 50); R = {}
for f in sorted({f for n in sys.argv[3:] for f in glob.glob(os.path.join(src, n + ".*"))}):
    im = cv2.imread(f); n = os.path.splitext(os.path.basename(f))[0]
    if im is None: print("cannot read", f); continue
    h, w = im.shape[:2]; best = None
    for S in (320, 640, 1000):
        s = S / max(h, w); q = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA); D.setInputSize((q.shape[1], q.shape[0])); _, r = D.detect(q)
        if r is not None:
            r = max(r, key=lambda v: v[2] * v[3] * v[14]); 
            if best is None or r[14] > best[1] + .03: best = (r / s, r[14])
    if best is None: R[n] = None; continue
    b = best[0]; e = sorted([(b[4] / w, b[5] / h), (b[6] / w, b[7] / h)]); R[n] = dict(l=[float(v) for v in e[0]], r=[float(v) for v in e[1]], box=[float(b[0] / w), float(b[1] / h), float(b[2] / w), float(b[3] / h)], score=round(float(best[1]), 2), w=w, h=h)
json.dump(R, open(out, "w"), indent=0); print(len(R), "looked at; no face found in", [k for k, v in R.items() if v is None])
