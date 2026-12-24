"""Lines up what the listening machine heard with the words shown on screen, in order, and measures when each phrase ends."""
import json, re, difflib
FIX = {"4": "four", "3": "three", "2": "two", "1": "one", "10": "ten", "5": "five", "lift": "liftoff", "off": ""}
def n(s): return [FIX.get(x, x) for x in re.findall(r"[a-z0-9']+", s.lower().replace("’", "'").replace("50,000", "50000").replace("-", " ")) if FIX.get(x, x)]
say, call = json.load(open("audio/say.json")), json.load(open("audio/call.json"))
for name, src in (("voice", say), ("call", call), ("mix", say + call)):
    src = sorted(src, key=lambda w: w["t"]); want = [(x, i) for i, s in enumerate(src) for x in n(s["words"])]; got = [(x, w) for w in json.load(open(f"out/h_{name}.json")) for x in n(w["w"])]
    m = difflib.SequenceMatcher(None, [x for x, _ in want], [x for x, _ in got], autojunk=False); hit = sum(b.size for b in m.get_matching_blocks()); print(f"## {name}: {hit} of {len(want)} on-screen words heard ({100 * hit / len(want):.1f}%)")
    for tag, a, b, c, d in m.get_opcodes():
        if tag != "equal": print(f"   {tag:8} screen {' '.join(x for x, _ in want[a:b])!r}  heard {' '.join(x for x, _ in got[c:d])!r}  near {src[want[min(a, len(want) - 1)][1]]['t']:.1f} s")
    ends = {}
    for b in m.get_matching_blocks():
        for k in range(b.size): ends[want[b.a + k][1]] = (b.a + k, got[b.b + k][1]["b"])
    last = {i: max(j for j, (_, q) in enumerate(want) if q == i) for i in range(len(src))}; e = [ends[i][1] - src[i]["t"] - src[i]["d"] for i in ends if ends[i][0] == last[i]]
    print(f"   phrase endings, heard against shown: average {sum(e) / len(e):+.2f} s, furthest {max(e, key=abs):+.2f} s ({len(e)} phrases)")
