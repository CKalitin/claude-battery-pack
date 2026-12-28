# Point 4 and part of 3: sideways offset and tilt at first touch, by height above home. Voxels 0.5 mm: figures good to about 0.5 mm.
import trimesh,numpy as np,glob,os,sys
D='/home/claude/agents/main-battery/cad/out_tower17/stl/'; G=.5
M={os.path.basename(f)[:-4]:trimesh.load(f) for f in glob.glob(D+'*.stl')}
SH=('body_half','pem_bond_clinch','pe_nut_B','pe_nut_AR','pe_ring_B','pe_ring_AR','w_pe_brl_B','w_pe_brl_AR'); PF=('plate_front','pe_nut_F','pe_ring_F','w_pe_brl_F'); PR=('plate_rear','pe_nut_R','pe_ring_R','w_pe_brl_R')
ST=('cell_','g10_spacers','module_end','tnuts','rods','rodnuts','g10_floor','mylar_cap','so_deck1','panel_standoffs'); BR=('bus_A','bus_B','bus_C','bus_pack','bolt_nodeA','bolt_5191','screws_term','screws_tap')
U=('deck1','charger','term_chg','chg_','screws_chg','plug_c13','bay_st','screws_bay','posts_d2','screws_d2','g10_bay','shunt_','sb175','hw_sb','contactor','hw_ct','nut_ct','bus_mod','bs2151','bolt_2151','nut_2151','bolt_nodeB','nut_nodeB','bolt_foot','screw_nodeC','washer_nodeC','deck2','inverter','spacers_inv','screws_inv','bms_','screws_bms','relay','screws_relay','lug_','plug_pp45','plug_cn1','plug_cn3','plug_j4','plug_j6','plug_j7','fan_')
LIVE=BR; NONMETAL=('deck','g10','posts','bay_st','screws_bay','screws_d2','chg_pads','bms_posts','spacers','screws_bms','plug','mylar','fan')
pick=lambda pre:[k for k in M if k.startswith(pre)]
def pts(k,dens): m=M[k]; return np.vstack([trimesh.sample.sample_surface(m,int(max(m.area*dens,300)),seed=1)[0],m.vertices])
OFF=np.array([-260,-130,-30]); N=(1040,520,1500)
def code(p): i=np.floor((p-OFF)/G).astype(np.int64); ok=((i>=0)&(i<N)).all(1); return i[:,0]*N[1]*N[2]+i[:,1]*N[2]+i[:,2],ok
def static(names):
    C=[];I=[]
    for n,k in enumerate(names):
        p=pts(k,14); p=p+[32.55 if k.startswith(PF) else -32.55 if k.startswith(PR) else 0,0,0]; c,ok=code(p); c=np.unique(c[ok]); C.append(c); I.append(np.full(len(c),n))
    C=np.concatenate(C);I=np.concatenate(I);o=np.argsort(C,kind='stable'); return C[o],I[o]
def case(title,mov,stat,live,skip):
    names=stat; C,I=static(names); occ=np.zeros(N[0]*N[1]*N[2],bool); occ[C]=True; P=[];K=[]
    for n,k in enumerate(mov): p=pts(k,.5); P.append(p);K.append(np.full(len(p),n))
    P=np.vstack(P);K=np.concatenate(K); c0=(P.min(0)+P.max(0))/2; piv=np.array([c0[0],c0[1],P[:,2].min()])
    def hit(h,off,rx,ry):
        a,b=np.radians(rx),np.radians(ry); R=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])@np.array([[np.cos(b),0,np.sin(b)],[0,1,0],[-np.sin(b),0,np.cos(b)]])
        q=(P-piv)@R.T+piv+[off[0],off[1],h]; c,ok=code(q); s=ok.copy(); s[ok]=occ[c[ok]]; w=np.flatnonzero(s); j=np.searchsorted(C,c[w])
        pr={(mov[a],names[b]) for a,b in set(zip(K[w].tolist(),I[j].tolist()))}
        return {x for x in pr if not any(x[0].startswith(u) and x[1].startswith(v) for u,v in skip)}
    print('==',title,'size',(P.max(0)-P.min(0)).round(0).tolist(),flush=True)
    for h in (200,120,60,30,10,3):
        base=hit(h,(0,0),0,0); row=[f'h {h}: base touches {sorted(base)[:3]}' if base else f'h {h}:']
        for lab,f in (('+x',lambda t:((t,0),0,0)),('-x',lambda t:((-t,0),0,0)),('+y',lambda t:((0,t),0,0)),('-y',lambda t:((0,-t),0,0)),('roll+',lambda t:((0,0),t,0)),('roll-',lambda t:((0,0),-t,0)),('pitch+',lambda t:((0,0),0,t)),('pitch-',lambda t:((0,0),0,-t))):
            rot='l' in lab or 'pitch' in lab; r=l=None
            for t in ((.1,.2,.3,.4,.5,.7,1,1.5,2,3,4,6) if rot else (.5,1,1.5,2,2.5,3,4,5,7,10)):
                x=hit(h,*f(t))-base
                if x and r is None: r=(round(float(t),1),sorted(x)[0])
                lv=[y for y in x if live(y)]
                if lv: l=(round(float(t),1),lv[0]); break
            row.append(f"{lab} rigid {r[0] if r else '>max'} {'/'.join(r[1]) if r else ''}; live {l[0] if l else '>max'} {'/'.join(l[1]) if l else ''}")
        print('\n    '.join(row),flush=True)
shell=pick(SH+PF+PR); which=sys.argv[1]
if which=='stack': case('stack 22 kg, no bars, into shell',pick(ST),shell,lambda x:x[0].startswith('cell_'),())
if which=='whole': case('27 kg: stack, bars and unit into shell',pick(ST+BR+U),shell,lambda x:x[0].startswith(LIVE+('cell_','shunt','bus_mod_neg')),())
if which=='unit': case('unit onto live stack in shell',pick(U),shell+pick(ST+BR),lambda x:x[1].startswith(LIVE) and not x[0].startswith(NONMETAL),(('deck1','so_deck1'),('shunt_bar','bolt_nodeA')))
