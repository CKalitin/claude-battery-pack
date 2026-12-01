import sys; sys.path.insert(0,'/home/claude/agents/main-battery/cad')
import tower15 as t, numpy as np, pyvista as pv
pv.OFF_SCREEN=True
def mesh(s):
    v,f=s.tessellate(0.15,0.4); return pv.PolyData(np.array([(a.X,a.Y,a.Z) for a in v]),np.hstack([[3,*q] for q in f]))
P={}
ep,nuts=t.module_endplates(); P['ep']=ep
r=t.rods(); P['rods'],P['nuts2']=r if isinstance(r,tuple) else (r,None)
P['cells']=t.cells(); P['floor']=t.g10_floor(); P['frame']=t.g10_frame(); so=t.standoffs(); P['so']=so
P['hold']=t.holddown_screws(); P['tray1']=t.tray1(); P['top']=t.g10_top(); b=t.busbars(); P['bus']=b
def flat(x):
    out=[]
    for y in (x if isinstance(x,(list,tuple)) else x.values() if isinstance(x,dict) else [x]):
        out+= flat(y) if isinstance(y,(list,tuple,dict)) else [y]
    return [y for y in out if y is not None]
for k,x in list(P.items()): P[k]=flat(x)
for k,x in P.items(): print(k,len(x),[tuple(round(q,1) for q in (s.bounding_box().min.Z,s.bounding_box().max.Z)) for s in x][:3])
C={'ep':('#c9ccd1',.4),'rods':('#777777',1),'nuts2':('#777777',1),'cells':('#2f6fb5',1),'floor':('#2a9d5b',1),'frame':('#e07b1f',1),'so':('#d9b11e',1),'hold':('#b00020',1),'tray1':('#e8dfb5',.35),'top':('#d8cba0',.5),'bus':('#b8622d',.8)}
def shot(f,off,cam,lab,skip=()):
    p=pv.Plotter(window_size=(1900,1400)); p.set_background('white')
    for k,x in P.items():
        if k in skip: continue
        for s in x:
            m=mesh(s).translate((0,0,off.get(k,0))); p.add_mesh(m,color=C[k][0],opacity=C[k][1],specular=.2)
    p.camera_position=cam; p.enable_anti_aliasing('ssaa')
    if lab: p.add_point_labels([l[0] for l in lab],[l[1] for l in lab],font_size=24,shape_color='white',shape_opacity=.85,always_visible=True,text_color='black',point_size=8,point_color='black')
    p.screenshot(f)
shot('/home/claude/renders/v16_module.png',{},[(620,-820,640),(0,0,110),(0,0,1)],[((0,-64,9),'G10 floor (green)'),((0,-72,40),'G10 frame (orange)'),((152,-40,200),'End plate'),((0,-70,90),'M6 rods')],skip=('tray1','top'))
shot('/home/claude/renders/v16_exploded.png',{'floor':-70,'frame':-25,'hold':-110,'so':60,'top':95,'tray1':140,'bus':45},[(700,-900,760),(0,0,130),(0,0,1)],[((0,-64,-62),'G10 floor'),((0,-72,12),'G10 frame'),((80,0,235),'Tray 1 (deck)'),((80,0,262),'')],skip=())
