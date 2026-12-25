# two-lane evening and prep totals. Minutes: c = estimate-independent.csv, m = my estimate. Human hand work, nothing timed.
import csv
R={}
for r in csv.reader(open('../estimate-independent.csv'),delimiter='|'):
    if r[0]!='step': R[r[0].rstrip('*')]=(int(r[2]),int(r[3]),r[1])
# id, lane, (likely,bad) or csv step, after, text
E=[
('talk','AB','S0',[], 'safety talk, tools taped, exits'),
('gate','A',(20,32),['talk'],'[csv 10.7 14/22, m 6/10] covers off one cell at a time: 8 voltages against the prep list, pack + to pack - about 0 V'),
('laybars','B',(14,22),['talk'],'fetch the 3 series bars, washers, nuts; check covers and towels in the side slots'),
('pack','A',(6,10),['gate','laybars'],'4 nuts of the two pack bars checked at 4 N.m'),
('ser','AB',(56,95),['pack'],'[csv 10.8 46/75, m 10/20 for working between the walls] series bars A, A, then B last: 13 V from here'),
('b1','AB',(10,10),['ser'],'break'),
('flex','A',(31,53),['b1'],'[csv 10.10 28/48, m 3/5] flex, five taps, five readings at the pads, five at the tail end'),
('unitchk','B',(20,30),['b1'],'wired unit: ribbons on, plugs tugged, caps on rings, inverter input < 1 V'),
('meal','AB',(30,30),['flex','unitchk'],'meal, module covered'),
('ret','A','10.11',['meal'],'second tightening: 16 nuts, 5 taps'),
('g12','A','10.12',['ret'],'gate; STOP 1 possible here'),
('clear','B',(17,28),['meal'],'[csv 10.12, m 5/8] clear the bench, unit on its ribbons; count 16 caps, towels out'),
('land','AB',(20,35),['g12','clear'],'lower the unit 4.6 kg on two pins; pins out (E5b); ribbon ends taped outside'),
('scr','A',(14,24),['land'],'4 deck-1 screws with the cut key'),
('hang','B',(5,8),['land'],'inlet over the wall, leads tied back'),
('rear','B','11.3',['scr','hang'],'rear plate home, up to the fan'),
('fan','B',(10,18),['rear'],'four fan screws from outside'),
('refw','B','11.13',['fan'],'chassis reference wire'),
('5191','A','11.10',['scr'],'main fuse block, no fuse'),
('led','B','11.5',['refw','5191'],'LED board and diffuser'),
('nodeA','A','11.9',['5191','rear'],'main minus joint 8 N.m'),
('b2','AB',(15,15),['nodeA','led'],'break; STOP 2: cover on, no fuse, J1 out'),
('front','AB','11.6',['b2'],'front plate home, feet'),
('earth','B',(7,12),['front'],'rear earth leads pressed home'),
('c04','A',(3,5),['front'],'J4 out, C04 pin 2 to pack - and to the case: open; J4 in'),
('c02','A','11.19',['c04'],'C02 gate'),
('j23','A',(8,14),['c02'],'J2, J3 in, flex tail laid, labels read'),
('leads','B',(9,16),['earth'],'lid beside the shell: C16 into the inverter, leads laid'),
('inlet','B',(25,40),['leads'],'inlet into the lid'),
('chring','B','12.14',['inlet'],'four earth rings on the lid stud, once'),
('insp','A','11.23',['j23'],'inspection'),
('bond','AB','12.17',['chring','insp'],'five earth paths to the front stud, 10 A for 60 s each'),
('ins','AB','12.18',['bond'],'500 V insulation, pack isolated'),
('g121','A','12.1',['ins'],'gate before the main fuse'),
('count','B','12.20',['ins'],'clean, count tools and nuts'),
('strap','A','12.3',['g121','count'],'fuse, strap, B+ ring: once'),
('j1','A','12.4',['strap'],'J1, button'),
('notes','B','13.13',['strap'],'write up the readings'),
('b3','AB',(10,10),['j1','notes'],'break; fresh eyes for the gate'),
('g125','A','12.5',['b3'],'gate before the first close; B reads out'),
('close','AB','12.6',['g125'],'FIRST CLOSE'),
('pol','A','12.7',['close'],'polarity at the outlet: FIRST POWER'),
('load','A','13.4',['pol'],'small load 1 to 5 A'),
('rib','AB',(6,12),['load'],'ribbons out; outlet still dead, four pair voltages still right'),
('lid','AB','12.25',['rib'],'board off, button plug, lid down'),
('ant','A','12.26',['lid'],'antenna'),
('lidon','A',(20,36),['ant'],'read only, then close once with the lid on (13.2, 13.3)'),
('tidyB','B',(20,32),['ant'],'tidy, count tools'),
('end','AB',(8,12),['lidon','tidyB'],'fuse label, SB175 cap, charger cord away, sign'),
]
for i,nm in ((0,'LIKELY'),(1,'BAD')):
    t={'A':0,'B':0}; done={}; busy={'A':0,'B':0}
    print(nm)
    for id,l,d,af,tx in E:
        dur=(R[d][i] if isinstance(d,str) else d[i]); src=('c '+d) if isinstance(d,str) else 'm'
        s=max([t[k] for k in l]+[done[a] for a in af]) ; e=s+dur; done[id]=e
        for k in l: t[k]=e; busy[k]+=dur
        print(f'{s//60}:{s%60:02d}-{e//60}:{e%60:02d} {l:2} {dur:3} [{src}] {tx}')
    print('end %.1f h, first power %.1f h, 13 V from %.1f h'%(max(t.values())/60,done['pol']/60,done['ser']/60),{k:round(v/60,1) for k,v in busy.items()})
# PREP
EVE={'S0','12.14','12.17','10.8','10.9','10.10','10.11','10.12','11.3','11.5','11.6','11.9','11.10','11.13','11.19','11.23','12.18','12.1','12.20','12.3','12.4','12.5','12.6','12.7','13.4','12.25','12.26','13.2','13.3','13.13','END','12.22','12.15'}
GONE={'12.10':'strap goes in once','11.4':'unit lands as one','2nd-tight':'same as 10.11','11.8*':''}
SPLIT={'11.14':(0,0),'12.12':(5,10),'12.13':(5,14),'11.15':(0,0),'11.20':(15,24),'12.24':(0,0)}
ADD={'line walls, towels, ribbons, pins, cut key':(20,40),'caps, films, sign, voltages written down (ops)':(24,40),'rehearsal in the shell: caps to film, unit down, bars marked, unit up':(45,80),'unit down once more on the tightened bars, caps back':(20,35)}
lane={'A':0,'B':0,'AB':0}; tot=[0,0]; pers=[0,0]; rows={}
for k,v in R.items():
    if k in EVE or k in GONE: continue
    x=SPLIT.get(k,v[:2]); rows.setdefault(k.split('.')[0],[0,0]); 
    for i in(0,1): tot[i]+=x[i]; pers[i]+=x[i]*len(v[2]); rows[k.split('.')[0]][i]+=x[i]
    lane[v[2]]+=x[0]
a=[sum(v[i] for v in ADD.values()) for i in(0,1)]
print('PREP csv by section',rows,'lanes',lane); print('added',a)
print('sequential one pair of hands min',[tot[i]+a[i] for i in(0,1)],'h',[round((tot[i]+a[i])/60,1) for i in(0,1)],'person-h',[round((pers[i]+a[i])/60,1) for i in(0,1)])
