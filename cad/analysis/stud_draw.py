exec(open('/home/claude/renders/stud_fit2.py').read().split("for wv in")[0])
from PIL import Image, ImageDraw, ImageFont
pp=np.array([290.,250.]); b=run(pp,1.0); p=b.x; K=4
im=Image.open('/home/claude/renders/docan_stud.png').convert('RGB'); W_,H_=im.size; im=im.resize((W_*K,H_*K),Image.LANCZOS); d=ImageDraw.Draw(im)
F=lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",s)
P=lambda X: [tuple(x) for x in (proj(p,np.atleast_2d(np.array(X,float)),pp)*K)]
# measured corners (yellow) and fitted rectangle (cyan)
R=P([[-W/2,L/2,0],[W/2,L/2,0],[W/2,-L/2,0],[-W/2,-L/2,0]]); d.line(R+[R[0]],fill='#00e5ff',width=4)
for c in C2*K: d.ellipse([c[0]-9,c[1]-9,c[0]+9,c[1]+9],outline='#ffe000',width=4)
d.line([tuple(v) for v in ell(p,pp,(0,0),p[7],0)*K]+[tuple(ell(p,pp,(0,0),p[7],0)[0]*K)],fill='#ff66ff',width=4)
for yy in range(-60,61,10):                                    # 10 mm cross-lines on the top face
    d.line(P([[-W/2,yy,0],[W/2,yy,0]]),fill='#00e5ff',width=1)
for n,(tip,base,y,dia) in tips.items():
    d.line(P([[0,y,0],[0,y,24]]),fill='white',width=3)
    for h in range(0,25):
        a=P([[-1.2 if h%5 else -3,y,h],[1.2 if h%5 else 3,y,h]]); d.line(a,fill='white',width=2 if h%5 else 4)
        if h%5==0: d.text((a[1][0]+6,a[1][1]-14),str(h),fill='white',font=F(26),stroke_width=2,stroke_fill='black')
    for h,c,t in ((5,'#33ff66','pole 5.0'),(18,'#ff3b30','deck today 18.0'),(23,'#ffb000','taller deck 23.0')):
        a=P([[-6,y,h],[6,y,h]]); d.line(a,fill=c,width=5); d.text((a[0][0]-210,a[0][1]-14),t,fill=c,font=F(24),stroke_width=2,stroke_fill='black')
    ht,_=h_at(p,pp,tip,y); t=tip*K; d.ellipse([t[0]-11,t[1]-11,t[0]+11,t[1]+11],outline='#ff3b30',width=5); d.text((t[0]+60,t[1]-40),f'tip {ht:.1f} mm',fill='#ff3b30',font=F(34),stroke_width=3,stroke_fill='white')
    bb=base*K; d.ellipse([bb[0]-8,bb[1]-8,bb[0]+8,bb[1]+8],outline='#33ff66',width=4)
im.crop((600,180,1500,1848)).save('/home/claude/renders/docan_pixels.png')
pr=proj(p,C3,pp)
print('corner residuals px',np.round(pr-C2,2).tolist()); e=box_(ell(p,pp,(0,0),p[7],0)); print('vent fitted w,h px',round(e[1]-e[0],1),round(e[3]-e[2],1),'measured',round(V[1]-V[0],1),round(V[3]-V[2],1),'r',round(p[7],2))
rng=np.random.default_rng(0); T={'minus':[],'plus':[]}
for i in range(60):                                             # Monte Carlo: 1.5 px pick noise (photo px 0.5...) and centre +-30 px
    C2s=C2.copy(); C2+=rng.normal(0,0.8,C2.shape); ppp=pp+rng.normal(0,20,2)
    try:
        q_=run(ppp,1.0).x
        for n,(tip,base,y,dia) in tips.items(): T[n].append(h_at(q_,ppp,tip+rng.normal(0,0.8,2),y)[0])
    except Exception: pass
    C2[:]=C2s
for n in T: print(n,len(T[n]),'tip above can top: mean %.1f, 5-95%% %.1f-%.1f'%(np.mean(T[n]),*np.percentile(T[n],[5,95])))
