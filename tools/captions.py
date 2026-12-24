"""Every picture that carries a year on screen, next to its own title and date, for checking by eye."""
import json, re, sys
M = json.load(open('lists/pictures_meta.json', encoding='utf8')); out = []
def grab(path, a, b, pick):
    s = open(path, encoding='utf8').read(); i = s.index(a); j = s.index(b, i); ns = {}; exec("def cuts(*a): return []\ndef chain(*a): return []\n" + s[i:j], ns); return ns
sec = []
ns = {}
src = open('src/circles.py', encoding='utf8').read(); exec(src[src.index('CIRCLES'):], ns); sec.append(('circles', [(c[0], c[5]) for c in ns['CIRCLES']]))
s = open('src/act_a.py', encoding='utf8').read()
for n in ('STONES', 'SCRIPTS', 'PRINTS', 'WHEELS', 'FLYERS'): m = re.search(rf'^{n} = (\[.*?\])$', s, re.M); sec.append((n, [(x[0], x[1]) for x in eval(m.group(1))]))
s = open('src/act_b.py', encoding='utf8').read()
for n in ('TOWERS', 'WINGS', 'LIGHTS', 'CODES'): m = re.search(rf'^{n} = (\[.*?^\])', s, re.M | re.S); sec.append((n, [(x[0], x[1]) for x in eval(m.group(1))]))
s = open('src/act_c.py', encoding='utf8').read()
for n in ('FIRES', 'HANDS', 'STEPS'): m = re.search(rf'^{n} = (\[.*?\])$' if n != 'FIRES' else rf'^{n} = (\[.*?^\])', s, re.M | re.S); sec.append((n, [(x[0], x[1]) for x in eval(re.sub(r'#.*', '', m.group(1)))]))
a = s.index('ALL = """'); b = s.index('Z_CUTS = cuts'); ns = {}; exec(s[a:b], ns); sec.append(('ALL', [(n.split(':')[0], y) for n, y in zip(ns['ALL'], ns['YEARS'])]))
seen = set()
for n, L in sec:
    print('##', n)
    for p, y in L:
        if (p, y) in seen: continue
        seen.add((p, y)); m = M.get(p, {}); d = re.sub(r'date QS.*|Taken on |\(original upload date\)', '', str(m.get('date') or '')); print(f"{y:>10} | {p:14} | {re.sub('^File:', '', m.get('title', '?'))[:64]} | {d[:22]}")
