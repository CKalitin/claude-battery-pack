import re, json, sys
from collections import defaultdict
s = open('bms.net').read()
def tokens(s):
    for m in re.finditer(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', s):
        yield m.group(0)
def parse(it):
    out = []
    for t in it:
        if t == '(': out.append(parse(it))
        elif t == ')': return out
        else: out.append(t.strip('"') if t.startswith('"') else t)
    return out
tree = parse(tokens(s))[0]
def find(node, key): return [c for c in node if isinstance(c, list) and c and c[0] == key]
def val(node, key):
    f = find(node, key); return f[0][1] if f and len(f[0]) > 1 else ''
comps = {}
for c in find(find(tree, 'components')[0], 'comp'):
    ref = val(c, 'ref'); sp = find(c, 'sheetpath'); sheet = val(sp[0], 'names') if sp else ''
    props = {val(p, 'name'): val(p, 'value') for p in find(c, 'property')}
    fields = {}
    fl = find(c, 'fields')
    if fl:
        for f in find(fl[0], 'field'):
            fields[val(f, 'name') or f[1][1] if isinstance(f[1], list) else ''] = f[-1] if isinstance(f[-1], str) else ''
    comps[ref] = dict(value=val(c, 'value'), fp=val(c, 'footprint'), sheet=sheet, desc=val(c, 'description'), lib=val(find(c,'libsource')[0],'part') if find(c,'libsource') else '', props=props)
nets = {}
for n in find(find(tree, 'nets')[0], 'net'):
    name = val(n, 'name'); nodes = [(val(x, 'ref'), val(x, 'pin'), val(x, 'pinfunction')) for x in find(n, 'node')]
    nets[name] = nodes
json.dump(dict(comps=comps, nets=nets), open('bms.json', 'w'), indent=0)
by = defaultdict(list)
for r, c in comps.items(): by[c['sheet']].append(r)
print(len(comps), 'components', len(nets), 'nets')
for sh in sorted(by):
    refs = sorted(by[sh], key=lambda r: (re.sub(r'\d', '', r), int(re.sub(r'\D', '', r) or 0)))
    print(f"\n## {sh} ({len(refs)})")
    print('; '.join(f"{r} {comps[r]['value']}" for r in refs))
