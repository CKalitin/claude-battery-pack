import glob,os
D=os.path.dirname(os.path.abspath(__file__))+'/stl/'
N=[os.path.basename(f)[:-4] for f in sorted(glob.glob(D+'*.stl'))]
RIGID=('deck1','charger','term_chg','chg_','screws_chg','bay_standoffs','screws_bay','posts_d2','screws_d2','plug_c13','g10_bay','shunt_','sb175','hw_sb','contactor','hw_ct','nut_ct','bus_mod','bs2151','bolt_2151','nut_2151','bolt_nodeB','nut_nodeB','bolt_foot','deck2','inverter','spacers_inv','screws_inv','bms_','screws_bms','relay_','screws_relay','plug_pp45','plug_cn100','plug_cn301','plug_relay','plug_j2','plug_j3','plug_j4','plug_j5','plug_j6','plug_j7','lug_','ring_pos_load','washer_nodeC','screw_nodeC','tie_shelf')
WIRES=('w_p','w_h1','w_h2_load','w_ring_load','w_h3','w_h5','tie_w_h1','tie_w_h3','w_a1_ac_rib')
NOTU=('w_pe_',)
UNIT=[n for n in N if n.startswith(RIGID+WIRES) and not n.startswith(NOTU)]
FIX=[n for n in N if n.startswith(('body_half','pem_body','pem_bond','pe_nut_B','pe_nut_A','pe_nut_R','pe_ring_B','pe_ring_A','pe_ring_R','w_pe_brl_B','w_pe_brl_A','w_pe_brl_R','plate_rear','screws_rear','cell_','module_endplates','so_deck1','tnuts','rod','bus_A','bus_B','bus_C','bus_pack','screws_term','screws_tap','bolt_nodeA','bolt_5191','side_pads','mylar_cap','panel_standoffs','flex_strip'))]
FRONT=[n for n in N if n.startswith(('ledboard','diffuser','plate_front','pe_nut_F','pe_ring_F','w_pe_brl_F'))]
