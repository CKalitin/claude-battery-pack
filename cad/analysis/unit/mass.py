import trimesh,numpy as np
from sets import *
CU,G10,AL,ST,PA=8.96e-6,1.85e-6,2.70e-6,7.9e-6,1.15e-6     # kg/mm3
CAT={'charger_npb360':1.3,'inverter_nts400p':0.75,'contactor_gv141bax':0.44,'sb175_housing':0.20,'relay_body':0.045,'shunt_pcb':0.02,'bms_pcb':0.15,'bs2151_body':0.08,'bs2151_fuse_0_body':0.02,'bs2151_fuse_1_body':0.02,'plug_c13':0.05}   # maker's / docs; SB175, relay, BMS, 2151, fuses, C13 estimated
def dens(n):
    if n.startswith(('bus_mod','shunt_bar','sb175_contact','lug_','ring_','bs2151_strap','bs2151_fuse','relay_tab')): return CU
    if n.startswith(('g10_bay','deck')): return G10
    if n.startswith(('screws_d2','posts_d2','bay_standoffs','bms_posts','spacers_inv','screws_bay','plug_','tie_','chg_pads')): return PA
    if n.startswith('w_p'): return 4.2e-6
    if n.startswith('w_'): return 3.0e-6
    if n.startswith('chg_br'): return AL
    if n.startswith(('bms_','term_','relay_br')): return 0.8e-6
    return ST
def group(n):
    if n=='deck1': return 'deck1'
    if n.startswith(('charger','term_chg','chg_','screws_chg','plug_c13','w_a1_ac_rib')): return 'charger'
    if n.startswith(('deck2','inverter','spacers_inv','screws_inv','bms_','screws_bms','relay_','screws_relay','plug_','screws_d2_top','w_h3_cn','posts_d2')): return 'deck2'
    return 'bay'
G={}
for n in UNIT:
    m=trimesh.load(D+n+'.stl'); c=m.center_mass if m.is_watertight else m.bounds.mean(0)
    k=CAT.get(n,abs(m.volume)*dens(n)); a=G.setdefault(group(n),[0,np.zeros(3)]); a[0]+=k; a[1]+=k*np.asarray(c)
G={k:(v[0],v[1]/v[0]) for k,v in G.items()}
M=sum(v[0] for v in G.values()); C=sum(v[0]*v[1] for v in G.values())/M
if __name__=='__main__':
    for k,(m,c) in G.items(): print(f'{k:8s} {m:.2f} kg at {c.round(0)}')
    print(f'unit {M:.2f} kg, {M*9.81:.0f} N, centre {C.round(1)}')
