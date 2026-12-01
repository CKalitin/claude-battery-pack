import pcbnew, collections
def loop(fn):
    b=pcbnew.LoadBoard(fn);R=collections.defaultdict(float)
    for t in b.GetTracks():
        if t.GetClass()!="PCB_TRACK": continue
        n=t.GetNetname();w=t.GetWidth()/1e6
        if w<=.11: continue
        R[n]+=1.72e-8*(t.GetLength()/1e6*1e-3)/(w*1e-3*35e-6)
    return R
a=loop('old/flex.kicad_pcb');c=loop('flex.kicad_pcb')
neck=1.72e-8*3e-3/(.1e-3*35e-6);Rold=[0.040,0.054,0.077,0.097]  # s, design.md 5b
k=['CELL0','CELL1','CELL2','CELL3','CELL4']
print('R old/new',[(n,round(a[n],3),round(c[n],3)) for n in k],'neck',round(neck,4))
for i in range(4):
    ro=a[k[i]]+a[k[i+1]]+2*neck;rn=c[k[i]]+c[k[i+1]]+2*neck
    print('T%d-T%d loop %.3f -> %.3f ohm, I %.2f -> %.2f A, time %.0f -> %.0f ms'%(i+1,i+2,ro,rn,3.3/ro,3.3/rn,Rold[i]*1e3,Rold[i]*1e3*(rn/ro)**2))
