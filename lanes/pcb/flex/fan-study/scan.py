import pyvista as pv, glob, os, sys
R={"A flat L":(-166,-118,-50,25,204,226),"B lane":(-166,-149,-50,-26,212,332),"C top":(-166,-104,-50,42,314,336)}
for f in sorted(glob.glob("/home/claude/agents/main-battery/cad/out_tower17/stl/*.stl")):
    m=pv.read(f); b=m.bounds
    for k,r in R.items():
        if b[0]>r[1] or b[1]<r[0] or b[2]>r[3] or b[3]<r[2] or b[4]>r[5] or b[5]<r[4]: continue
        c=m.clip_box(r,invert=False).extract_surface(algorithm='dataset_surface') if m.n_cells else m
        if c.n_cells==0: continue
        print(k, os.path.basename(f)[:-4], [round(float(v),1) for v in c.bounds])
