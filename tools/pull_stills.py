"""Fetches the chosen pictures.  pull_stills.py jobs.json out      jobs: {name: [address, address, ...]}  first that works wins; one a second from Wikimedia, as its server asks"""
import json, os, sys, time, threading, requests, collections
S = requests.Session(); S.headers["User-Agent"] = "archive-montage/1.0"; J = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True); seen = collections.Counter(); bad = []
HAVE = {f.rsplit(".", 1)[0] for f in os.listdir(out)}; t0 = time.time()
def one(k, us, gap):
    for u in us:
        for t in range(5):
            time.sleep(gap)
            try: r = S.get(u, timeout=(10, 60))
            except Exception as e: seen[type(e).__name__] += 1; continue
            seen[r.status_code] += 1
            if r.status_code == 200 and len(r.content) > 2000:
                b = r.content; e = ".png" if b[:4] == b"\x89PNG" else ".gif" if b[:3] == b"GIF" else ".webp" if b[8:12] == b"WEBP" else ".tif" if b[:4] in (b"II*\0", b"MM\0*") else ".jpg"
                open(os.path.join(out, k + e), "wb").write(b); return
            if r.status_code in (429, 503): time.sleep(min(60, float(r.headers.get("retry-after", 10) or 10))); continue
            break
    bad.append(k + " " + us[0])
def lane(items, gap):
    for k, us in items: one(k, us, gap)
todo = [(k, us) for k, us in J.items() if k not in HAVE]; wm = [x for x in todo if "wikimedia" in x[1][0]]; ot = [x for x in todo if "wikimedia" not in x[1][0]]
T = [threading.Thread(target=lane, args=(wm, .8))] + [threading.Thread(target=lane, args=(ot[k::3], .1)) for k in range(3)]
for t in T: t.start()
for t in T: t.join()
print(len(J), "asked,", len(J) - len(todo), "already here,", len(todo) - len(bad), "new, failed:", bad, round(time.time() - t0), "s", dict(seen))
