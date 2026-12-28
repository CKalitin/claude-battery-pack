# prep.md: every prep task, largest first, with a verdict. Minutes: estimate-independent.csv, leads = plan minutes x 0.7 / x 1.2, [m] mine
import csv
S={}
for r in csv.reader(open('../estimate-independent.csv'),delimiter='|'):
    if r[0]!='step': S[r[0].rstrip('*')]=[int(r[2]),int(r[3]),r[1]]
S['12.12'][:2]=[5,10]; S['12.13'][:2]=[5,14]; S['11.20'][:2]=[15,24]
EVE='S0 12.14 12.17 10.8 10.10 10.11 10.12 11.3 11.5 11.6 11.9 11.10 11.13 11.19 11.23 12.18 12.1 12.20 12.3 12.4 12.5 12.6 12.7 13.4 12.25 12.26 13.2 13.3 13.13 END 12.22 12.15 12.10 11.4 2nd-tight 11.8 11.15 12.24 11.14'.split()
OUT=[k for k in S if k[:2] in('4.','5.')]
B,M,ST='BUY IT MADE','SIMPLIFY','STAYS'
T={ # name, verdict, why, saving likely (in a, in b)
'9.20':('Deck 1: posts, brackets, charger, its terminals',ST,'charger inside is a requirement; terminals need 1.5 N·m each',0,0),
'10.2':('Cut and bevel four M6 rods',M,'cut-off wheel instead of a hacksaw: 25 min. No shop found that sells 324.5 mm with a tolerance (notes below)',25,25),
'R1':('Rehearsal in the shell, pack bars marked',ST,'the test of the whole evening; finds a misfit at 3.2 V instead of 13 V',0,0),
'9.21':('Deck 2: four M3 threads in G10, posts, inverter',M,'cordless driver on its lowest clutch for the taps: about 6 min. SendCutSend doesn\'t tap G10',6,6),
'10.4':('Clamp the stack to 3 to 7 kN',ST,'EVE\'s limits; the running torque of each nut must be found',0,0),
'10.6':('Deck height with shims (two people)',ST,'these shims alone set the height at the main − joint; the rehearsal checks them',0,0),
'9.4':('Clean nine copper parts and the shunt',M,'SendCutSend already deburrs them. Rub only the faces that carry current, wipe the rest: about 12 min. Twin: lamp check of each face, joint voltage at 40 A',12,12),
'10.3':('Build the stack (two people)',ST,'every cell is metered on its way in',0,0),
'9.23':('Bay a day later: 4 nuts, tape, 10 A at 4 joints',ST,'the only joint test before these are buried',0,0),
'8.3':('Inverter: switches, first run, floating output',ST,'a test of a bought part; decides the earth wiring',0,0),
'11.18':('Inverter leads on the unit',ST,'a swapped ring is a fire',0,0),
'9.3':('Clear paint from 14 M4 threads in the body',M,'cordless driver: about 12 min. Twin: a screw runs through all 14 by hand. Press nuts don\'t fit (notes)',12,12),
'9.9':('Side bumpers and two wall earth joints',ST,'the earth joints need angle and 0.4 N·m',0,0),
'9.14':('Bay: copper, three bolts, glue',ST,'heads are out of reach later',0,0),
'6.new':('Label, colour-check, tug and beep 15 wires',M,'only if all leads are bought labelled and tested: about 13 min. Twin: vendor\'s test report, tug and gate 11.19 stay',13,0),
'9.22':('Board, five plugs, fan on deck 2',ST,'',0,0),
'6.25':('Splice C04 onto the contactor\'s own leads',ST,'the leads belong to the contactor, so no vendor can do it without having it',0,0),
'11.2':('Stack into the shell, four hold-downs (two people)',ST,'',0,0),
'9.6':('End plates: eight captive nuts',M,'one tape strip over each pair of windows instead of 16: about 6 min. SendCutSend doesn\'t drill or tap cut edges',6,6),
'R2':('Ops\'s conditions: caps, films, sign, voltages',ST,'condition for letting the cells wait in the shell',0,0),
'11.20':('Signal plugs J4, J6, C05 and C04 readings',ST,'',0,0),
'9.11':('Join the shell, park the plates (two people)',ST,'',0,0),
'11.22':('Ten cable ties',ST,'they hold the leads clear in the drop',0,0),
'9.5':('Kapton on the bar edges, cut-outs',M,'a 10 mm hole punch for the round cut-outs: about 8 min',8,8),
'10.9':('Both pack bars, tightened',ST,'',0,0),
'2.5':('Tape the tools',M,'heat-shrink over sockets and shafts instead of two taped layers: about 8 min. Twin: same look for gaps',8,8),
'R3':('Second landing on the tightened bars',ST,'tightening can turn a bar',0,0),
'R4':('Wall lining, towels, ribbons, pins, cut key',ST,'',0,0),
'11.11':('Deck 2 onto deck 1 (two people)',ST,'',0,0),
'9.17':('SB175 contacts and housing',ST,'Chris\'s outlet; can\'t be reached later',0,0),
'8.1':('Charger: set to 14.2 V',ST,'protects the cells',0,0),
'9.16':('Contactor on the bay',ST,'',0,0),
'12.23':('Antenna jack through the lid',ST,'part of the Wi-Fi Chris asked for',0,0),
'9.12':('Rear plate: earth rings',ST,'',0,0),
'11.7':('Bay onto deck 1',ST,'',0,0),
'9.10':('Front plate on half B (two people)',ST,'',0,0),
'3.1':('Tick off the tools',ST,'a missing tool ends the evening',0,0),
'12.16':('Mains leads: right wire on right pin',ST,'shock risk',0,0),
'12.2':('Insulate the strap',ST,'the insulation is the protection right behind the fuse',0,0),
'10.7':('Gate: eight voltages, four pairs',ST,'',0,0),
'11.12':('Charger relay',ST,'',0,0)}
S['R1']=[45,80,'AB']; S['R2']=[24,40,'A']; S['R3']=[20,35,'AB']; S['R4']=[20,40,'B']
LEADS=[('Trial crimps, all kinds (6.1 to 6.5)',155,'nothing to try if nothing is crimped here'),('C15 mains in: charger end, inlet end, earth, test',50+25+30+30,'vendor tests at 500 V'),
('C17 six earth leads',30+15,''),('C16: outlet soldered on (6.27)',40,'vendor solders the outlet'),('C13 inverter +, Powerpoles',40,'also saves the crimper, about CAD 35'),('C14 inverter −, Powerpoles',40,''),
('C10 charger +, shared with C05',30,'must come joined to C05'),('C11 relay to fuse',20,''),('C12 charger −',15,''),('C03 earth reference',15,'')]
assert sum(x[1] for x in LEADS)==535
rows=[]; rest=[]
for k,v in S.items():
    if k in EVE or k in OUT: continue
    if k in T: n,w,y,sa,sb=T[k]; rows.append((v[0],v[1],n,k,w,y,sa,sb))
    else: rest.append((v[0],v[1],k))
hb=sum(r[0] for r in rows)+sum(r[0] for r in rest); hB=sum(r[1] for r in rows)+sum(r[1] for r in rest)
lb=round(535*.7); lB=round(535*1.2)
for n,p,y in LEADS: rows.append((round(p*.7),round(p*1.2),n,'6',B,y or 'as the row above',0,0))
sa=sum(r[6] for r in rows); sb=sum(r[7] for r in rows)
print('hand work without leads',hb,hB,'| leads',lb,lB,'| savings a,b',sa,sb)
for nm,x,X in(('b as planned',hb+lb,hB+lB),('b simplified',hb+lb-sb,hB+lB-sb),('a leads bought',hb,hB),('a simplified',hb-sa,hB-sa)): print(nm,x,X,round(x/60,1),round(X/60,1))
print('parcels+cells left out',sum(S[k][0] for k in OUT),sum(S[k][1] for k in OUT)); print('two-person likely min',sum(S[k][0] for k in S if k not in EVE and k not in OUT and S[k][2]=='AB'))
print('| Min, likely (bad) | Task | Step | Verdict | Why, or what changes |\n|---|---|---|---|---|')
for r in sorted(rows,key=lambda r:-r[0]): print(f"| {r[0]} ({r[1]}) | {r[2]} | {r[3] if not r[3].startswith('R') else 'order.md'} | {r[4]} | {r[5] or 'needed as it is'} |")
print('REST',sum(r[0] for r in rest),sum(r[1] for r in rest),len(rest),sorted(rest,reverse=True))
