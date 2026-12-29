# Step order of the one-evening build (25 Dec 2026, after the break review)

**The unjoined cells stand in the shell with both pack bars on. In the evening the three series bars go on, then the wired unit lands on them.** Nothing here has been built. The 27 kg drop is not used.

- Names are the STL names; "x*" means every part starting with x. Ties and ring tails go with their lead. "Down" is straight down from above the walls. Positions are in mm, model axes: −x rear, +x front, −y strip side, +y converter side.
- "Ops" marks a decision by ops (24 Dec 2026), not Chris's word.
- **Always:** glasses, no rings or watch, taped tools, one bar open at a time, everything else covered. Two people from E1 to the end.
- **Order inside the stack:** mylar_cap (film with 24 mm holes) lies on the cell tops, under the bars. The cells' own black caps go on over it.

## Tools that must be there
| Tool | Length or size | Where |
|---|---|---|
| Large torque screwdriver MP014811, adaptors, deep 10 mm socket, taped | 4.0 N·m, no extension | cell nuts |
| Small torque screwdriver MP014810, 2 mm bit, taped | 0.55 N·m | flex |
| 2.5 mm L-key Bondhus 12254 | long leg cut to **36 mm**, short leg 17 mm ⚠️ measure | deck-1 screws |
| Whole 2.5 mm and 2.0 mm L-keys | short leg about 18 and 15 mm ⚠️ | hold-downs, LED board |
| Click torque wrench, deep 13 and 17 mm sockets, **3/8 inch extension of 75 mm or more**, all taped | 8.0 and 8.1 N·m; the wrench only, never the torque screwdrivers | node A, M10 nut |
| Two ribbons, non-conductive, smooth | 25 mm wide at most, under 1 mm thick, about 1.2 m each | the lift |
| Two guide pins, M4 threaded steel rod (to buy) | 100 and 115 mm, ends rounded | the landing |
| Two rolled towels; magnet on a stick (check that it lifts a cell nut) | fill the 20 mm slots beside the cells | dropped nuts |
| 16 black caps from the cells; the four spare films (130 × 195 mm, 0.25 mm) | – | covers |

## Prep: the end state the evening starts from
| Step | What | Live, and what covers it |
|---|---|---|
| P0 | **Shell on two 38 mm blocks:** body_half_A, body_half_B, side_pads, pem_body_lid, pem_bond_clinch, the wall earth joints (pe_nut_, pe_ring_ and w_pe_brl_ BF, BR, AR; w_pe_la, w_pe_lb, w_pe_bf). plate_front with its earth stack parked +32.55 mm. plate_rear with its earth stack and flex_strip parked −32.55 mm, **no fan on it**. Walls lined with card for the stack | nothing |
| P1 | **Stack on the bench:** cells clamped, film on, then a black cap back on every stud. Deck height set with deck 1 and the bay (10.6), shims on top of so_deck1, each held by a flag of Kapton at its edge, clear of the seat: a loose one could fall on live copper. **These shims alone set the height at node A.** Both pack bars come off again | each cell 3.2 V; 16 caps |
| P2 | **Stack into the shell** (cell_*, g10_spacers, module_endplates, tnuts, rods, rodnuts, g10_floor, mylar_cap, so_deck1, panel_standoffs), about 22 kg, two people, straps under the end plates. screws_hold from below. Card off the walls, Kapton on the wall lips only, towels into the side slots | as P1 |
| P3 | **Unit U wired and tested dead on the bench** (list below). Node B's nut is tightened **before** C01 is laid and tied over it; the fan's lead is held aside for the deck-2 screw at (−143, 28) and the relay. C12 tied inwards: it reaches the wall lip. **All five screws_bay_top tight** | nothing |
| P4 | **Gate (10.7), one cell at a time:** two caps off, read, caps back. Eight signs right, all eight within 0.020 V, **each pair within 0.010 V**. Write the voltages down with the date | 3.2 V |
| P5 | Guide pins hand-tight into so_deck1 at (−149.1, 48), the 115 mm one, and at (151.9, 55). They stay in until E5b | as P4 |
| P6 | **Pack bars:** 2 caps off, bus_pack_neg with bolt_nodeA over cells 1 and 2, nuts finger-tight. The same for bus_pack_pos with bolt_5191 over cells 7 and 8. Kapton cap with a pull tab on the + end | each pair 3.2 V, not joined |
| P7 | **Rehearsal, about an hour** (film instead of caps: ops, for this hour only). Insulated tools, no loose metal near. Cut and lay out all 12 film pieces first. Then **one stud at a time**: cap off, film taped over that stud, and only then the next cap; deck 1 clears the studs by only 1.3 mm. Towels out. U down as in E5, bars pushed until both joints fit. **Height:** the − flange lies flat on the shunt with no gap and no push; if not, U up, change the deck-1 shims, down again. screws_deck1 tried with the cut key, U up on its ribbons | 3.2 V under film |
| P8 | Bars back on their lines, marked, **4.0 N·m**, stripe. **U down once more on the tightened bars, then up.** If it doesn't seat, loosen and go back to P7 | 3.2 V |
| P9 | **Waiting state** (ops, with conditions): straight after the rehearsal the 12 caps go back on, one stud at a time (if a cap won't push on, its film stays), then all eight cell voltages are read and written down; Kapton over the four nuts and both bars, wraps on both raised ends; two films over everything, taped at the edges; towels in. Pack + to pack − reads no steady voltage: write it down. Sign on the shell: "LIVE CELLS, 3.2 V each. Two bars on. No fuse. Don't put metal in." | every terminal covered |
| P10 | **The three series bars go into a labelled box in another room** (ops). No fuse and no in-bar connected: U stays on the bench, off the stack | – |

**U, one body:** deck1, charger_npb360, term_chg*, chg_brackets, chg_pads, screws_chg, plug_c13, w_a1_ac_rib, bay_standoffs, screws_bay_bot, posts_d2, screws_d2_bot, g10_bay, shunt_bar, shunt_pcb, sb175*, hw_sb*, contactor_gv141bax, hw_ct*, nut_ct*, bus_mod_neg, bus_mod_pos, bus_mod_in, bs2151*, bolt_2151, nut_2151*, bolt_nodeB, nut_nodeB, bolt_foot, screw_nodeC, washer_nodeC, screws_bay_top, deck2, inverter_nts400p, spacers_inv, screws_inv, screws_d2_top, bms*, screws_bms*, relay*, screws_relay, lug*, w_p1a, w_p1b, w_p2, w_p3*, w_p4*, plug_relay*, plug_pp45*, plug_cn100, plug_cn301, plug_j4, plug_j6, plug_j7, w_h1_shunt, w_h3*, w_h5*, w_h6_fan, w_h2_load_a, ring_pos_load, w_ring_load, tie_shelf, tie_w_h3*, and **fan_8015, taped upright in its final place** behind deck 2.

**Loose on U, tied back:** plug_j2, plug_j3; C02's black ring (ring_neg_gnd, w_h2_gnd) and red ring (ring_pos_bplus, w_h2_bplus_a), each in Kapton; w_h7_coax; C15 (w_a1_ac_in, w_a1_pe) **with the inlet taped to U**, its pins taped over.

## Evening
| Step | What goes where | Leads | Covers | Tool | Live after it |
|---|---|---|---|---|---|
| E0 | Read all 8 cells, two caps at a time, against P4. **Pack + to pack − must drift or read about 0 V; a steady voltage means stop.** Fetch the series bars | – | the rest covered | meter | 3.2 V per pair |
| E1 | The 4 pack-bar nuts checked at 4.0 N·m | – | only that bar open | large torque screwdriver | same |
| E2 | bus_A, down, cells 1 to 4, y +33.5. Off come **only its four caps**. Test each pair first. Nuts 4.0 N·m. Bar covered. Then bus_C, cells 5 to 8, the same way | – | neighbour bar stays covered while washers go on: a washer bridges the 11.6 mm gap | same, straight up between the walls | 6.4 V steps |
| E3 | **bus_B last**, cells 3 to 6, y −33.5, the last four caps | – | same | same | **13 V, no fuse** |
| E4 | flex_ccs down, screws_tap at 0.55 N·m, five readings at the pads, **then five at the tail's end**, Kapton on its fingers | tail stands up at the rear, taped to the parked plate_rear | bars covered again | small torque screwdriver | flex too |
| – | Meal. Then 16 nuts and 5 taps a second time, gate 10.12. **Stop 1 possible** | | | | |
| E5 | **Before the drop: count 16 caps into the box. Towels out. All films off, Kapton on bars and nuts stays.** Take the wrap off the − end, Kapton stays on its bolt head and sides. + end keeps its Kapton cap. **U down over the two pins**, until the M8 bolt stands through the shunt | ribbons crosswise under deck 1 at **x −84 to −59** and **x 60 to 85**, the rear one inside C12; ends taped outside the walls; C02 black laid inside the front ribbon | wall lips: Kapton | four hands, one ribbon end each | shunt, − rail, charger − and inverter − become pack − |
| E5b | **Both guide pins out**, straight up through deck 1. Count two into the box | – | + cap stays on | fingers; pliers on the plain end | same |
| E6 | screws_deck1 started by finger, then tight by hand; paper strip under each corner. Inlet hung over the converter-side wall | C15 over the wall | | cut key; (151.9, 55) from above with the torque screwdriver | same |
| E7 | w_ring_gnd, ring_neg_gnd, nut_nodeA, 8.0 N·m. If the bolt turns: pliers on the thread end | C02 black along the strip side | board edge covered; + end still capped | click wrench, 13 mm socket, extension | same |
| E8 | g10_key down into its slot | – | | fingers | same |
| E9 | + cap off by its tab. **bs5191 without its fuse**, nut_5191_m10, 8.1 N·m, Kapton over it | J5 not plugged; leads tied back | board edge covered: 2.9 mm beside the socket | click wrench, 17 mm socket, extension | base of the 5191 |
| E10 | plate_rear with its earth stack slides +x 32.55 mm up to the fan; screws_rear | flex tail flat on its film strip; C03 upright on the plate | | 2.5 mm bit | same |
| E11 | screws_fan from outside | tape off the fan | | PH2 | same |
| E12 | screws_h201, ring_chassis_bms, w_ring_chassis_bms | C03 | | 2.5 mm bit | same |
| E13 | ledboard_f, ledboard_hdr, panel_spacers, diffuser_f; screws_panelmount | C08 at the LED board | | whole 2.0 mm key, 32 mm gap | same |
| – | **Stop 2 possible:** cover on, no fuse, J1 out | | | | |
| E14 | plate_front with its earth stack slides −x 32.55 mm; screws_front; feet from below, blocks out. Short front earth lead shaped **before** C15 is tied | front earth lead slack until home | | 2.5 mm bit | same |
| E15 | **C04 again:** J4 out, pin 2 to pack − and to the case, both open; J4 in. Then gate 11.19 on C02 | J4 back in | | meter | same |
| E16 | plug_j2, plug_j3, plug_led, w_h4_led, plug_j5. Read every label. Flex tail laid to J1, not plugged | C01, C02, C08 | flex fingers taped | fingers | same |
| E17 | Lid on its box beside the shell: C16 into the inverter; **inlet into the lid (12.13)**; the four earth rings on the lid stud, **once**, 1.6 N·m | C15, C16, C17 on 150 mm loops | pack covered under the lid's leads | 7 mm deep socket | same |
| E18 | Inspection. **5 A for 60 s, five readings to the front stud: inlet pin, outlet earth, charger case, body A, body B.** Then the meter check, mains to earth and to pack copper (12.18) | wall cord in no wall | | supply, multimeter | same |
| E19 | Gate 12.1. Then the 250 A fuse, strap_main, w_h2_bplus_a, ring_pos_bplus, hw_foot_disc, nut_strap_top, nut_foot | C02 red | tools counted first | click wrench | **fused + side, B+ wire** |
| E20 | plug_j1, after the strap. Button plug J8 | flex | | fingers | board's cell inputs |
| E21 | Gate 12.5, **first close**, polarity at the outlet, small load, board off | | | meter | outlet while closed |
| E22 | **Last gate before the lid: ribbons out**, slowly, pulled up on the converter side, so the free end slips away from the strip-side leads. Then: outlet dead, board's four pair voltages unchanged | – | | hands | same |
| E23 | Lid group down (step 17 of today's order), J8, screws; ant_whip | lid loops folded in | | 2.5 mm bit | closed |

## The ribbons from E5 to E22
- **Room:** on the converter side deck 1, charger, deck 2 and inverter reach y 79.0 and the wall starts at 81.8, so 2.8 mm for a ribbon under 1 mm. On the strip side they run inside C12 (y −82.5) and between the leads and the wall (`ribbon.py`).
- **Later steps:** node A's socket is 41 mm behind the rear ribbon, the M10 socket 26 mm in front of the front one. No plug or screw of E8 to E20 sits in either strip. New leads go inside the ribbons, never outside.
- **Heat:** nothing near them carries more than 5 A before E22, and the charger is off. The contactor's coil gets warm; its temperature isn't known ⚠️.
- **Sharp edges:** the wall lips and the earth sleeves. Kapton on the lip under each ribbon.
- **Mains-to-earth check:** ribbons dry. If a reading isn't open, they are the first suspect.

## If it goes wrong
- **U doesn't seat:** straight up on the ribbons, + cap still on. Look for a cap, a towel or a bar off its line.
- **M8 or M10 bolt turns with its nut:** hold the thread end with pliers. At the M10, cap the + end again before anything is lifted.
- **A fault below after E14:** fuse, strap and J1 out, joints and deck screws undone, plates parked, U up on the ribbons. About 2.5 to 3 h (my estimate).

## Two points the reviewer and the messages don't cover
1. **Caps and rehearsal exclude each other.** U can't seat with 12 caps on. So P7 swaps them for 0.25 mm film while U is down, and P9 puts them back. During that hour the terminals are insulated by film, not by caps.
2. **Do the caps still push on once mylar_cap is under them?** ⚠️ Not known. Try one at P1. If not, the film over the studs has to serve in the waiting state too, and ops should know.
