"""Downloads the chosen archive films.  pull_films.py list.txt outdir      lines:  short_name | ia:identifier | file name      or   short_name | nasa:id | size word"""
import json, os, subprocess, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
UA = "archive-montage/1.0"
def js(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=60))
def one(l):
    n, src, f = [x.strip() for x in l.split("|")]
    try:
        if src.startswith("ia:"):
            i = src[3:]
            if f in ("", "best"):
                v = [x for x in js("https://archive.org/metadata/" + i)["files"] if x["name"].lower().endswith((".mp4", ".mov", ".m4v", ".mpeg", ".mpg", ".mkv", ".avi"))]
                v.sort(key=lambda x: -(min(int(x.get("height") or 0), 1100) * 1e6 + int(x.get("size") or 0) / 1e3)); f = v[0]["name"]
            u = f"https://archive.org/download/{i}/{urllib.parse.quote(f)}"
        elif src.startswith("nasa:"):
            items = [x["href"] for x in js("https://images-api.nasa.gov/asset/" + urllib.parse.quote(src[5:]))["collection"]["items"]]
            v = [x for x in items if x.lower().endswith((".mp4", ".mov", ".m4v"))]
            pick = [x for x in v if f and f in x] or [x for x in v if "~orig" in x] or [x for x in v if "~large" in x] or v
            u = urllib.parse.quote(pick[0].replace("http://", "https://"), safe=":/%~")
        else: u = src
        ext = os.path.splitext(urllib.parse.urlparse(u).path)[1] or ".mp4"; out = f"{n}{ext}"
        if os.path.exists(os.path.join(sys.argv[2], out)) and not os.path.exists(os.path.join(sys.argv[2], out + ".aria2")): return f"have {out}"
        r = subprocess.run(["aria2c", "-q", "-x", "6", "-s", "6", "-k", "4M", "--retry-wait=5", "-m", "8", "--allow-overwrite=true", "--auto-file-renaming=false", "-U", UA, "-d", sys.argv[2], "-o", out, u], capture_output=True, text=True)
        p = os.path.join(sys.argv[2], out); return f"{'ok ' if r.returncode == 0 else 'BAD'} {out} {os.path.getsize(p) // 1000000 if os.path.exists(p) else 0}MB {'' if r.returncode == 0 else r.stdout[-200:] + u}"
    except Exception as e: return f"BAD {n} {e!r}"
os.makedirs(sys.argv[2], exist_ok=True)
with ThreadPoolExecutor(5) as ex:
    for r in ex.map(one, [l for l in open(sys.argv[1], encoding="utf8") if l.strip() and not l.startswith("#")]): print(r, flush=True)
print("DONE")
