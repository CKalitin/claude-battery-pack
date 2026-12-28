# deck-1 screw keys with the fan in its final place (it now goes down with the unit). Long arm level.
exec(open('/home/claude/agents/main-battery/docs/build-plan/one-night/evening/lanes.py').read().split("for n,x,y in")[0])
_f=np.array([k.startswith("fan") for k in N]); P[_f]+=[32.55,0,0]   # fan in its FINAL place
z1=223.8-1.3+17; z0=z1-2.9
for L in(54,36):
  for n,x,y in(('RR strip',-149.1,-55),('RR conv',-149.1,48),('FR strip',151.9,-48),('FR conv',151.9,55)):
    s=(P[:,2]>z0-1)&(P[:,2]<z1+1); d=P[s]-[x,y,0]; r=np.hypot(d[:,0],d[:,1]); k=(r>5)&(r<L); d=d[k]; nn=np.array(N)[s][k]; fr=[]; hit={}
    for a in range(0,360,5):
        t=np.radians(a); u=d[:,0]*np.cos(t)+d[:,1]*np.sin(t); v=-d[:,0]*np.sin(t)+d[:,1]*np.cos(t); b=(u>5)&(abs(v)<2.5)
        if b.any():
            for q in set(nn[b]): hit[q]=hit.get(q,0)+5
        else: fr.append(a)
    run=best=0
    for a in range(0,720,5):
        run=run+5 if a%360 in fr else 0; best=max(best,min(run,360))
    print(L,'mm',n,'free',len(fr)*5,'longest',best,'blocked by',dict(sorted(hit.items(),key=lambda t:-t[1])[:4]))
# straight blade from above at RR conv
d=P-[-149.1,48,0]; r=np.hypot(d[:,0],d[:,1]); s=P[:,2]>226; o=np.argsort(np.where(s,r,99))
seen=[]
for i in o:
    if N[i] not in seen: seen.append(N[i]); print('RR conv above:',N[i],r[i].round(1),'z',P[i,2].round(0))
    if len(seen)>4: break
