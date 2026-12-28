# Geometry for joining the bars inside the shell and landing the wired unit there.
import trimesh,numpy as np,glob,os
D='/home/claude/agents/main-battery/cad/out_tower17/stl/'
L=lambda n:trimesh.load(D+n+'.stl')
names=sorted(os.path.basename(f)[:-4] for f in glob.glob(D+'*.stl'))
print(len(names)); print([n for n in names if not n.startswith(('w_','tie','plug','bs','pe_'))])
for n in names:
    if n.startswith(('body_half','plate_','cells','cell','studs','nuts_term','screws_term','bus_','module_end','mod_','pe_','fan','ledboard','g10_floor','lid','deck1','deck2','film','screws_deck1','so_deck1','rods','ant')):
        m=L(n); print(n,m.bounds.round(1).tolist())
