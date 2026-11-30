"""BMS U501 (ESP32-S3) GPIO assignment by annealing: minimise straight-line crossings, nets under the module, length.
Constraints: ADC nets stay on ADC1 pins; strapping/USB/UART fixed; power-enable outputs only on GPIO21, 35-42, 47, 48 (no power-up glitch).
Input /tmp/board.pkl = parsed bms.kicad_pcb pads. Result 2026-11-30: 123 -> 44 crossings."""
import pickle,math,random,itertools
F=pickle.load(open('/tmp/board.pkl','rb')); import collections
nets=collections.defaultdict(list)
for r,(x,y,rot,p) in F.items():
    for n,X,Y,net,pf in p: nets[net].append((r,X-205,145-Y))
P={int(n):(X-205,145-Y,net) for n,X,Y,net,pf in F['U501'][3] if n.isdigit() and int(n)<40 and net}
digital=[8,9,10,11,19,20,21,22,23,24,25,28,29,30,31,32,33,34,35]      # freely assignable digital GPIOs
adc=[4,5,6,7,12,17,18,38,39]                                            # ADC1 pins
digital+= [18] if False else []
adcn={'/BOX_NTC_ADC','/FLEX_NTC4_ADC','/FLEX_NTC5_ADC','/BOARD_NTC_ADC','/AC_SENSE_ADC','/IMD_ADC','/SNS_GV14','/SNS_RLY'}
fixed=[p for p in P if p not in digital+adc]
A=[p for p in adc if P[p][2] in adcn]; D=[p for p in digital+[18] if p in P and P[p][2] not in adcn]
print('adc pins',[(p,P[p][2]) for p in adc]); 
def dest(net):
    q=[(x,y) for r,x,y in nets[net] if r!='U501']
    # target = farthest group's nearest active part: use the mean of non-passives if any else mean
    a=[(x,y) for r,x,y in nets[net] if r[0] in 'UKQDJ' and r!='U501'] or q
    return (sum(x for x,_ in a)/len(a),sum(y for _,y in a)/len(a))
allp=[p for p in P if 'GND' not in P[p][2] and '3V3' not in P[p][2]]
T={P[p][2]:dest(P[p][2]) for p in allp}
def cr(a,b,c,d):
    o=lambda p,q,r:(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    return o(a,b,c)*o(a,b,d)<0 and o(c,d,a)*o(c,d,b)<0
C=(-3.5,17)
def cost(asg):
    s=[((P[p][0],P[p][1]),T[n]) for p,n in asg.items()]
    x=sum(cr(*s[i],*s[j]) for i in range(len(s)) for j in range(i))
    # chords that pass under the module body cost extra
    u=0
    for (a,b) in s:
        for t in (.1,.2,.3,.4):
            q=(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
            if -12.3<q[0]<5 and 8.8<q[1]<25.2: u+=1
    L=sum(math.dist(*k) for k in s)
    return x,u,L
def sc(c): return c[0]*3+c[1]*3+c[2]*.05
asg={p:P[p][2] for p in allp}; base=cost(asg); print('now: crossings, under-module, length',base)
SAFE={'/GV14_EN','/PRE_EN1','/PRE_PUMP','/INV_SET','/INV_RESET','/LED_EN','/LED_DATA','/CHG_RLY_EN'}
OKP={23,24,25,28,29,30,31,32,33,34,35}      # GPIO21,47,48,35-42: no power-up glitch
def legal(c): return all((p in OKP) for p,n in c.items() if n in SAFE and p in D)
best=None
for seed in range(3):
    rnd=random.Random(seed); cur=dict(asg); cs=sc(cost(cur)); T0=12
    for it in range(14000):
        g=D if rnd.random()<.8 else A; i,j=rnd.sample(g,2); n=dict(cur); n[i],n[j]=cur[j],cur[i]
        if not legal(n): continue
        s=sc(cost(n))
        if s<cs or rnd.random()<math.exp((cs-s)/T0): cur,cs=n,s
        T0=max(.05,T0*.9994)
    if best is None or cs<best[0]: best=(cs,cur)
print('best',cost(best[1]))
print('legal now',legal(asg))
IO={4:4,5:5,6:6,7:7,8:15,9:16,10:17,11:18,12:8,13:19,14:20,15:3,16:46,17:9,18:10,19:11,20:12,21:13,22:14,23:21,24:47,25:48,26:45,27:0,28:35,29:36,30:37,31:38,32:39,33:40,34:41,35:42,36:44,37:43,38:2,39:1}
for p in sorted(best[1]):
    if best[1][p]!=asg[p]: print(f'pin {p:2d} IO{IO[p]:<2d}: {asg[p]:16s} -> {best[1][p]}')
