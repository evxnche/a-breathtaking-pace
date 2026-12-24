"""Looks for artist's impressions and computer renderings among the pictures, in their own records.   real.py pictures.json"""
import concurrent.futures as cf, json, re, sys, urllib.parse, urllib.request
R = json.load(open(sys.argv[1], encoding="utf8")); H = {"User-Agent": "archive-montage/1.0"}; T = lambda r: urllib.parse.unquote(r["page"].split("/wiki/")[1]).replace("_", " ")
BAD = re.compile(r".{0,60}\b(?:artist'?s?.? (?:concept|impression|rendering|rendition|illustration)|concept art|illustration|rendering|rendered|renders?|simulat\w+|CGI|computer[- ]generated|3D|ray[- ]trac\w+|AI[- ]generated|generated (?:by|with) AI|midjourney|DALL|stable diffusion|digital art|visuali[sz]ation)\b.{0,60}", re.I)
get = lambda u, d=None: json.load(urllib.request.urlopen(urllib.request.Request(u, d, H), timeout=60)); W = {}
com = [r for r in R if "commons.wikimedia.org/wiki/" in r["page"]]
for k in range(0, len(com), 50):
    part = com[k:k + 50]; q = dict(action="query", format="json", formatversion=2, titles="|".join(T(r) for r in part), prop="imageinfo|categories", cllimit="max", clshow="!hidden", iiprop="extmetadata", iiextmetadatafilter="ImageDescription|ObjectName"); cont = {}; text = {}
    while True:
        d = get("https://commons.wikimedia.org/w/api.php", urllib.parse.urlencode({**q, **cont}).encode()); nm = {n["from"]: n["to"] for n in d["query"].get("normalized", [])}
        for p in d["query"]["pages"]: text[p["title"]] = text.get(p["title"], "") + " ; ".join([c["title"][9:] for c in p.get("categories", [])] + [re.sub("<[^>]+>", " ", str(v["value"])) for i in p.get("imageinfo", []) for v in i.get("extmetadata", {}).values()]) + " ; "
        if "continue" not in d: break
        cont = d["continue"]
    for r in part: W[r["name"]] = r["title"] + " ; " + text.get(nm.get(T(r), T(r)), "?")
def nasa(r):
    i = urllib.parse.unquote(r["page"].split("/details/")[1]); d = get("https://images-api.nasa.gov/search?" + urllib.parse.urlencode({"nasa_id": i}))["collection"]["items"][0]["data"][0]; return r["name"], " ; ".join([d.get("title", ""), d.get("description", ""), " ".join(d.get("keywords", []))])
with cf.ThreadPoolExecutor(6) as ex: W.update(ex.map(nasa, [r for r in R if "images.nasa.gov" in r["page"]]))
print(len(W), "of", len(R), "records read"); n = 0
for k, s in sorted(W.items()):
    m = BAD.findall(re.sub(r"\s+", " ", s))
    if m: n += 1; print("  ", k, "|", s[:60], "|", m[:3])
print(n, "to look at by eye; not read:", [r["name"] for r in R if r["name"] not in W])
