# Cable assemblies for NextPCB (2026-12-01)

**Not ready to upload: no length is final.** The connectors, pin maps and wires below are enough for a budget quote. Status: 0 ready, 9 provisional, 8 blocked.

- `all_cables.pdf`: all 17 sheets. `sheets/Cxx.pdf`: one per cable. `bom.csv`: quantities for one pack.
- `make_sheets.py` writes all of these. When main-battery sends final lengths, edit the table and re-run. Don't edit the PDFs.
- Lengths: main-battery's model centrelines of 2026-12-01, + 50 mm, rounded up to 10 (as harnesses.md 3b; + 150 mm loop on lid leads). Exceptions, rings included: B+ ≤ 140 (was 130), LOAD+ ≤ 85, AC sense ≤ 135. GV14 leads stay 380. All PROVISIONAL until main-battery says final. Colours not in harnesses.md, tolerances, label text, strip length and test class are proposals. "MPN OPEN" means harnesses.md gives a size but no part number.
- The old `docs/harness-drawings/*_preCAD.pdf` must not be used.

## Decision per cable
| ID | Cable | Decision | Status | What is missing |
|---|---|---|---|---|
| C01 | Shunt, J2 | **Not ordered: Chris already has the shunt harness (3 Dec, via ops)** | Dropped | - |
| C02 | Power taps, J3 | Custom | Provisional | Lengths; M8 ring MPN |
| C03 | Chassis, H201 | Custom (one wire, two rings) | Provisional | Length; ring MPNs |
| C04 | GV14 coil, J4 | Vendor terminates the part's own leads | Blocked | GV14 consigned, or its lead gauge and insulation OD; 225 mm slack |
| C05 | Relay + AC sense, J6 | Custom | Provisional | Lengths; piggyback fit on pin 30; receptacle MPNs |
| C06 | Inverter remote, J7 | Custom. MEAN WELL supplies a 50 mm CN301 lead with the inverter, too short for the 170 mm run and open-ended | Provisional | Length |
| C07 | Lid button, J8 | Custom | Blocked | Button part and terminals |
| C08 | LED board, J5 | Custom (nearest to a standard cable: 2×2 Mini-Fit Jr both ends, 1:1) | Provisional | 140 mm (layout A) |
| C09 | Inverter fan (80 mm, D54) | Vendor terminates the fan's own leads | Blocked | Fan consigned; lead gauge and length unread |
| C10, C11 | P1a, P1b charger + | Custom | Blocked | Receptacle MPN, relay position (review pass 10), charger terminal, C11 stud size |
| C12 | P2 charger − | Custom | Provisional | Charger terminal wire range |
| C13 | P3 inverter + | Custom | Provisional | Stud size; length (review pass 10 wants about +25 mm) |
| C14 | P4 inverter − | Custom | Provisional | TB1 check on the unit |
| C15 | A1 mains in | Custom: short, C13 to lid tabs | Blocked | Lid inlet part |
| C16 | A2 mains out | Custom | Blocked | Lid outlet part; length |
| C17 | A3 earth bonds | Custom | Blocked | Lid parts; how two earths share a tab |
| — | Wall cord to the lid C14 inlet | **Buy standard** (NEMA 5-15P to C13). Probably what Zep means by "charger cables" | Not a design | — |
| — | Antenna coax | **Buy** a U.FL pigtail ≥ 250 mm | Not a harness | — |
| — | SB175, sense flex | Not cables | — | — |

## Checked in this pass
- J203–J208 and LED J1 pad nets read from `bms.kicad_pcb` and `led.kicad_pcb`: they agree with the sheets. H201 is CHASSIS.
- Relay tabs are **6.3 × 0.8 mm** on the datasheet drawing (TE F4 Rev 0217, p. 3). This answers the coil-tab-size question in harnesses.md; the piggyback fit is still open.
- Fan: **3 leads, UL1007 26 AWG, 305 ± 10 mm** (Sunon D04111330G-01 p. 6). Yellow is an FG (tach) output (p. 8). CN100-3 is PWM, so yellow must stay unconnected. harnesses.md H6 says 2-wire.
- Mates: NTS-400P-SPEC 2026-03-26 for TB1, CN500, CN301, CN100. Molex 39-01-2020/2040/2060/2080, 39-00-0038, JST and Anderson numbers are Active on DigiKey (2026-12-01). SXH-001T-P0.6 takes 22–28 AWG, 261G2-LPBK 10–14, SVH-21T-P1.1 18–22.
- **Not checked:** the Molex 39-00-0038 insulation-OD limit (drawing not obtained), the L-com C13, anything on a real part.

## NextPCB estimate (read 2026-12-01, nothing submitted or uploaded)
| Entered | Estimate |
|---|---|
| 39-01-2040 both ends, 39-00-0038, UL1007 22 AWG, 2 colours, 280 mm, qty 1 | **$99** |
| Same, 170 mm | **$99** |

- No lead time is shown before the request. "Final price subject to review", reply within 1 working day.
- Only two colours, and the terminal only at side A, were entered, so it is not an exact C08 quote. It matches the $99 per-design floor of 2026-11-27.
- At that floor 17 designs would be about $1,683. Grouping them as harnesses.md section 2 does (BMS low-voltage, charger DC, inverter DC, mains, fan = 5) is about $495 before review.
- The form takes at most 5 files of 15 MB each.

## Open decisions
main-battery:
1. Final lengths (these are provisional); model lengths start at the ring barrel outer end (main-battery), ring-included maxima B+ 142, LOAD+ 110, AC sense 150.
2. LED cable: 140 mm (main-battery 2026-12-01, layout A; was 240).
3. Studs: M8 everywhere (main-battery 2026-12-01, from a search summary; confirm on the part).
4. Wire gauge for CN301: 22 AWG (H3 says 20; the XH crimp stops at 22).
5. Fan lead: settled 305 mm as supplied, uncut; correct H6 to 3 leads.
6. Relay position and 90° receptacles for P1a/P1b; piggyback fit.
7. Lid inlet, outlet and button part numbers; mains sleeve; earth joints.
8. Charger screw-terminal wire range and V+/V− order.

Chris:
1. ~~C01~~: dropped, Chris already has the shunt harness (3 Dec, via ops). Harnesses stay vendor-built (W1); hand soldering applies to board parts only.
2. Consign the GV14 and the fan to NextPCB, or leave those two out of the order.

**2026-12-01 14:30 UTC:** model values final in main-battery's clean model (574152d): P1a 200, P1b 320, P3 320, LOAD+ 110 max, LED 240, A2 250 ordered. Still provisional until connectors are confirmed on parts; tall-stud cells would move the GND ring end and flex tail.

**2026-12-01, layout A:** B+ 142 max (was 150, then 147), GND 340, LED 140, GV14 275 of 380 used. LOAD+ board copper ≈ 30.3 mm along the routed track (not the filled copper). BMS layout A is not live yet, so these stay provisional.

**W3 convention (interface.md, main-battery 2026-12-01):** ordered lead + board copper along a path at least 1.4 mm wide ≤ 178: 142 + 35.0 = 177.0. Check 142 against the real M8 ring before cutting.

**2026-12-03:** C09 now the 80 mm SameSky CFM-8015CF-130-301 (D54, main-battery), 2-wire on CN100 pins 1/2, pin 3 empty; modelled lead 59 mm, 110 ordered. The Sunon 40 mm notes above are superseded.

**2026-12-03 (Chris via ops):** "I can hand solder, I am compienent and hand soldered the HVC." Hand soldering is for board parts only (not WQFN); harnesses stay vendor-built (W1). C01 dropped (he has the shunt harness). C09 is the 80 mm SameSky fan.

**2026-12-03 (main-battery review pass 11):** B+ (C02, J3-2) ordered 135 mm -0/+5 incl. ring (worst 140 + 35.0 board copper = 175 <= 178; 142 left only 1 mm on a toleranced length). Rings on Blue Sea 5191/2151 studs (C02 B+ and LOAD+, C11, C13) are 5/16" (M8) hole rings; Blue Sea "M8 (5/16\")", pitch unconfirmed (likely 5/16-18 UNC), nuts are Blue Sea's own. A3 earth (290 / 300) and H2b chassis (150) lengths unchanged: the top screw row moved only 2.0 mm (z 310.35), well inside their slack (main-battery 3 Dec).
