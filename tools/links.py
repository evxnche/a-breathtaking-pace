"""Checks that every picture page named in pictures.json really exists.   links.py pictures.json"""
import concurrent.futures as cf, json, re, sys, urllib.error, urllib.parse, urllib.request
R = json.load(open(sys.argv[1], encoding="utf8")); H = {"User-Agent": "archive-montage/1.0"}; bad = []; hosts = {}
com = [r for r in R if "commons.wikimedia.org/wiki/" in r["page"]]; rest = [r for r in R if r not in com]; T = lambda r: urllib.parse.unquote(r["page"].split("/wiki/")[1]).replace("_", " ")
for k in range(0, len(com), 50):
    part = com[k:k + 50]; q = urllib.parse.urlencode(dict(action="query", format="json", formatversion=2, titles="|".join(T(r) for r in part), prop="imageinfo", iiprop="extmetadata", iiextmetadatafilter="LicenseShortName")).encode(); d = json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php", q, H), timeout=60))["query"]; nm = {n["from"]: n["to"] for n in d.get("normalized", [])}; pg = {p["title"]: p for p in d["pages"]}
    for r in part:
        p = pg.get(nm.get(T(r), T(r)), {}); l = p.get("imageinfo", [{}])[0].get("extmetadata", {}).get("LicenseShortName", {}).get("value")
        if p.get("missing") or "imageinfo" not in p: bad.append((r["name"], T(r), "no such page"))
        elif l and l != r["lic"] and not (l.lower().startswith("public") or l in ("PD", "CC0")): bad.append((r["name"], T(r), f"licence there: {l}, here: {r['lic']}"))
def head(r):
    try: return r, urllib.request.urlopen(urllib.request.Request(r["page"], headers=H), timeout=40).status
    except urllib.error.HTTPError as e: return r, e.code
    except Exception as e: return r, str(e)[:60]
def nasa(r):
    i = urllib.parse.unquote(r["page"].split("/details/")[1])
    try: return r, 200 if json.load(urllib.request.urlopen(urllib.request.Request("https://images-api.nasa.gov/search?" + urllib.parse.urlencode({"nasa_id": i}), headers=H), timeout=40))["collection"]["items"] else "not found"
    except Exception as e: return r, str(e)[:60]
with cf.ThreadPoolExecutor(8) as ex: res = list(ex.map(lambda r: nasa(r) if "images.nasa.gov" in r["page"] else head(r), rest))
for r, s in res: hosts.setdefault((urllib.parse.urlparse(r["page"]).netloc, s), []).append(r["name"])
print(len(com), "Commons pages checked,", len(rest), "others"); print({k: len(v) for k, v in hosts.items()}); [print("  ", k, v) for k, v in hosts.items() if k[1] != 200]; print("to look at:", len(bad)); [print("  ", b) for b in bad]
