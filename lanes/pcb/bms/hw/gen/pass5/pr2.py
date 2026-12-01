import json,re
T=eval(re.search(r"T=(\[.*?\])\n",open('/home/claude/pcb-work/cmv/plant.py').read()).group(1));d=json.load(open('o.json'))['violations']
for n,o,g in T:
    h=[v['description'][:70] for v in d if len(v['items'])==2 and all('length 2.0000' in i['description'] for i in v['items']) and any('['+n+']' in i['description'] for i in v['items']) and any('['+o+']' in i['description'] for i in v['items'])]
    print(n,'|',o,g,'->',h[:1] or 'NOT CAUGHT')
