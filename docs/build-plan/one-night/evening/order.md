# Step order for the assembly run (one-evening order, 25 Dec 2026)
Names are the STL names; "x*" = every part starting with x. "Down" = straight down along −z from above the walls (360 mm). Positions as in the model unless a shift is given.
This is the order of part 2: the unjoined stack goes into the shell in prep, the bars go on in the shell, the wired unit lands on them. **The 27 kg drop is not in it.**

mylar_cap lies on the cell tops (z 189.0 to 189.3), UNDER the bars, so it goes in with the stack. My part 2 wrongly called it a cover on the bars.

## Prep (nothing joined)
| Step | Parts | Direction | Already in place |
|---|---|---|---|
| P0 | body_half_A, body_half_B, side_pads, pem_body_lid, pem_bond_clinch; wall earth bonds as in 0b (pe_nut_BF, _BR, _AR, pe_ring_ and w_pe_brl_ BF, BR, AR, w_pe_la, w_pe_lb, w_pe_bf); w_h2b_chassis with its rear ring | reference | two 38 mm blocks. plate_front with pe_nut_F, pe_ring_F*, w_pe_brl_F* parked +32.55 mm in x; plate_rear with flex_strip, pe_nut_R*, pe_ring_R*, w_pe_brl_R* parked −32.55 mm. **No fan on the plate** |
| P1 | cell_1 to cell_8, g10_spacers, module_endplates, tnuts, rods, rodnuts, g10_floor, mylar_cap, so_deck1, panel_standoffs | down, one body | P0 |
| P2 | screws_hold | up from below, 2.5 mm L-key | P1 |
| P3 bench, the **unit** U | see below | today's bench steps 2, 5, 6, 9, 9a, 12, 12a, 13, part of 14 | not in the shell |

**U, one rigid body:** deck1, charger_npb360, term_chg*, chg_brackets, chg_pads, screws_chg, plug_c13, w_a1_ac_rib, bay_standoffs, screws_bay_bot, posts_d2, screws_d2_bot, g10_bay, shunt_bar, shunt_pcb, sb175*, hw_sb*, contactor_gv141bax, hw_ct*, nut_ct*, bus_mod_neg, bus_mod_pos, bus_mod_in, bs2151*, bolt_2151, nut_2151*, bolt_nodeB, nut_nodeB, bolt_foot, screw_nodeC, washer_nodeC, screws_bay_top (**in, but loose**), deck2, inverter_nts400p, spacers_inv, screws_inv, screws_d2_top, bms*, screws_bms*, relay*, screws_relay, fan_8015 (**rides on deck 2's rear wing**, its plug sits under the board), lug*, w_p1a, w_p1b, w_p2, w_p3*, w_p4*, plug_relay*, plug_pp45*, plug_cn100, plug_cn301, plug_j4, plug_j6, plug_j7, w_h1_shunt, w_h3*, w_h5*, w_h6_fan, w_h2_load_a, ring_pos_load, w_ring_load, tie_shelf, tie_w_h3*.
Rides loose and parked, so not in the swept body: plug_j2, plug_j3, ring_neg_gnd, w_ring_gnd, w_h2_gnd, w_h2_bplus_a, ring_pos_bplus, w_ring_bplus, w_a1_ac_in, w_a1_pe, w_h7_coax.

## Evening
| Step | Parts | Direction | Already in place |
|---|---|---|---|
| E1 | bus_pack_neg with bolt_nodeA, then its two nuts of screws_term | down | P0 to P2. Tool on each of the 16 studs: Ø36 body, Ø55 hand, straight up, between the walls |
| E2 | bus_pack_pos with bolt_5191, two nuts | down | E1 |
| E3 | bus_A (cells 1 to 4, y +33.5), then bus_C (cells 5 to 8, y +33.5), then **bus_B last** (cells 3 to 6, y −33.5); four nuts of screws_term each | down | E2 |
| E4 | flex_ccs, screws_tap | down; tail then stands up outside the rear edge, taped to the parked plate_rear | E3 | bus_A (cells 1 to 4, y +33.5), then bus_C (cells 5 to 8, y +33.5), then **bus_B last** (cells 3 to 6, y −33.5); four nuts of screws_term each | down | E2 |
| E5 | **U** | down | E4, both plates still parked |
| E6 | screws_deck1 | carried in from the end gaps, then down. Key: short leg up from the screw, long leg 36 mm level at z 234 to 243 | E5 |
| E7 | ring_neg_gnd, w_ring_gnd, nut_nodeA; then screws_bay_top tightened | down; socket Ø18 | E6, deck 2 on |
| E8 | g10_key | down | E7 |
| E9 | bs5191*, nut_5191_m10 | down; socket Ø23.5 | E8, deck 2 on |
| E10 | plate_rear with its earth stack, screws_rear | slides +x 32.55 mm | E9 |
| E11 | screws_fan (fan_8015 moved from deck 2 to the plate) | from outside, +x | E10 |
| E12 | screws_h201, ring_chassis_bms, w_ring_chassis_bms | down | E10 |
| E13 | ledboard_f, ledboard_hdr, panel_spacers, diffuser_f; screws_panelmount | down; key from the front, 32 mm gap | plate_front parked |
| E14 | plate_front with its earth stack, screws_front; feet | slides −x 32.55 mm; feet up from below | E13 |
| E15 | plug_j2, plug_j3, plug_j5, plug_led, w_h4_led | their mating directions | E14 |
| E16 | bs5191_fuse_0* if swept apart from the block; strap_main, ring_pos_bplus, w_h2_bplus_a, hw_foot_disc, nut_strap_top, nut_foot; then plug_j1 end of the flex | down | E15 |
| E17 | lid group as in today's step 17 | down | E16 |
| E18 | ant_whip | down | E17 |

**Correction to part 2:** the fan can't be mounted on the rear plate in prep. Its plug (plug_cn100) lies under the control board and its lead is 110 mm, so it rides on deck 2 and is screwed on at E11. About 10 min more for the second person.
