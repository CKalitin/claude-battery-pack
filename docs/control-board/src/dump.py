import json, re
from collections import defaultdict
d = json.load(open('bms.json')); comps, nets = d['comps'], d['nets']
pins = defaultdict(dict)
for n, nodes in nets.items():
    for r, p, f in nodes: pins[r][p] = (n, f)
def short(n): return n.replace('/', '').replace('Net-(', 'N(')
by = defaultdict(list)
for r, c in comps.items(): by[c['sheet']].append(r)
key = lambda r: (re.sub(r'\d', '', r), int(re.sub(r'\D', '', r) or 0))
for sh in sorted(by, key=lambda s: int(re.sub(r'\D','',s.split('.')[0]) or 0)):
    print(f"\n## {sh}")
    for r in sorted(by[sh], key=key):
        pp = pins[r]; pk = sorted(pp, key=lambda p: (len(p), p))
        print(f"{r} {comps[r]['value']}: " + ' '.join(f"{p}{('('+pp[p][1]+')') if pp[p][1] and not pp[p][1].startswith('Pin_') and len(pk)>3 else ''}={short(pp[p][0])}" for p in pk))
