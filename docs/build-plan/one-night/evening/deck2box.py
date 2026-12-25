import trimesh,numpy as np
D='/home/claude/agents/main-battery/cad/out_tower17/stl/'
P=[trimesh.load(D+n+'.stl') for n in('bs5191_body','bs5191_strap','bs5191_stud_0','nut_5191_m10','g10_key')]
for n in('deck2','screws_d2_top','posts_d2','inverter_nts400p','bms_pcb','bms_posts','contactor_gv141bax','w_a1_ac_rib','w_h2_load_a','w_h2_gnd','plug_j3','plug_j5'):
    m=trimesh.load(D+n+'.stl'); q=trimesh.sample.sample_surface(m,150000,seed=1)[0]; b=1e9
    from scipy.spatial import cKDTree
    for p in P:
        a=trimesh.sample.sample_surface(p,30000,seed=1)[0]; s=q[q[:,2]>p.bounds[0,2]]
        if len(s): b=min(b,cKDTree(s[:,:2]).query(a[:,:2])[0].min())
    print(n,'least plan gap to 5191 + nut + key on the way down',round(float(b),2))
