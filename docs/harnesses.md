# Wire harnesses: what's needed, pinouts, lengths, and who builds them (option D, 2026-11-27)

**Owner rule (Chris, 2026-11-27): "I want to make none myself."** Every harness arrives built and tested. The vendor also terminates any purchased part that comes with flying leads (GV14 coil, fan), so nothing gets crimped at home.

**Status:** routed in CAD (`cad/harness17.py`, 2026-11-27). Lengths below are measured from the model (method in §3a); **device-end connector positions are still ⚠️**, so confirm them on the parts before ordering. BMS-side connectors follow the pcb lane's placement (`lanes/pcb/bms-area.md` §4); their pin numbers are proposals that pcb fixes in the schematic. This replaces `signal-wiring.md` (v16) for option D. Its rules (R1–R10) still apply.

## 1. Requirements
| # | Requirement | Source |
|---|---|---|
| W1 | ~~Chris builds no harness~~ (27 Nov). **Narrowed 18 Dec:** cables with Mini-Fit Jr or JST terminals are vendor-built (C02, C04–C09, C16); Chris builds C03, C10–C15 and C17 (rings, splices, 10 AWG, mains solder) | Chris 2026-11-27, 2026-12-18 (MB-44) |
| W2 | Ordered online from a vendor with a configurator or instant quote; no emailing to get a part | owner-req §2 |
| W3 | Every wire tapped off pack copper is fused within 178 mm (7 in) of the tap, **measured as ordered lead + board copper to the fuse clip** (since 2026-12-01 the fuse is on the BMS board: B+, LOAD+; AC sense sits behind the 30 A MRBF and the board's 100 kΩ) | signal-wiring R6 (ABYC E-11 ⚠️ from memory) |
| W4 | Connectors mate from above; no new holes in purchased parts. **Exception (recorded 2026-11-27):** the BMS board's right-angle Mini-Fit Jr headers (Micro-Fit until 2026-11-29) mate horizontally. The plugs drop in from above with the lid off and slide sideways; vertical headers plus a mated plug and wire bend won't fit under the lid (pcb) | CLAUDE.md, signal-wiring R2, R7 |
| W5 | Mains leads never bundled with low-voltage leads | signal-wiring R9 |
| W6 | Lid-mounted parts get a 150 mm service loop so the lid can stand beside the pack | baseline M8 |
| W7 | Wire gauge sized for current and fuse; 105 ℃ insulation | — |
| W8 | Board ground at shunt node A | tesla-shunt.md |

## 2. Who builds them
| Vendor | How you order | Range | Notes | Verdict |
|---|---|---|---|---|
| **Loombotic** (loombotic.com, YC-backed, US) | **Online harness editor + instant quote**; in practice the guest editor is view-only (2026-11-27: "Couldn't load this harness"), so a price needs a free account, which Chris would create ⚠️; add to cart; or upload a drawing PDF and AI reads it | 32 AWG–4/0, qty 1–10,000+, ~7 days; IPC/WHMA-A-620; **100 % electrically tested**; every order reviewed by an engineer | Verified catalog in the editor (read 2026-11-27): **Molex Mini-Fit Jr (62), Micro-Fit 3.0 (46), Mega-Fit, Amphenol AT/ATM/ATP, Panduit, Phoenix, Alpha Wire**. JST XH/VH, Anderson PP45 and FASTONs are **not** in the verified catalog: they'd be "new custom part" lines (engineering review) ⚠️. Shipping to Canada not stated ⚠️ | **Recommended:** one vendor for signal and power cables (4/0 covers our 10 AWG), true online ordering |
| **NextPCB cable assembly** (nextpcb.com/cable-assembly-quote) | Online quote tool (estimated price) → sales review within 1 working day. **Live estimate 2026-11-27: $99 for a 300 mm Micro-Fit 2×4 ↔ 2×4, 22 AWG UL1007, the same at qty 1 and qty 5:** a per-design minimum. Service launched 2026-08-14; "Free assembly for 5 pcs" banner ⚠️ terms unread | JST, Molex, Hirose, IDC; MOQ 1 | China. Already our PCB sponsor; could ship with the front board, and may fold into the sponsorship (ask their sponsorship contact) | **Alternative**, or first choice if the sponsorship includes harnesses |
| PCBWay | "Cable Wire Harness Assembly" as an add-on to a PCB/PCBA order; price after file review | — | Natural bundle with the BMS PCBA if it stays at PCBWay | Alternative |
| CurrentConnected (custom battery cables) | Online builder | **6 AWG–4/0 only** | Our DC leads are 10 AWG | ✗ gauge |
| Molex off-the-shelf Micro-Fit cable assemblies (Digi-Key) | Catalog | Fixed lengths, straight-through | Only fits harnesses with Micro-Fit at both ends; we have none | ✗ not useful here |
| WellPCB, OurPCB/cableharnessassembly.com, RushPCB, Miniproto | Quote by email or review | — | Fails W2, or no configurator found | ✗ |

**Live quotes 2026-11-27 (pre-CAD lengths, drawings `docs/harness-drawings/harness_*_preCAD.pdf`, each with a BOM page; qty 1):**

| Assembly | Loombotic instant quote (unit, qty 1) | qty 10+ | NextPCB tool estimate |
|---|---|---|---|
| A BMS LV harness (10 branches, GV14 consigned) | **$1,040.10** (quote #822) | $967.29 | $99 min, final after review |
| B Charger DC set (3 cables) | **$236.84** (#823) | $220.26 | $99 min |
| C Inverter DC set (2 cables, PP45) | **$277.77** (#824) | $258.33 | $99 min |
| D Mains set | **$440.30** (#825) | $409.48 | $99 min |
| E Fan pigtail (2 wires + XH) | **$249.56** (#826) | $232.09 | $99 min |
| **Total** | **$2,244.57** | | ≈ $495 + review |

- Loombotic has a floor of about $230–250 per design even for a 2-wire pigtail (E).
- The first A quote (#820, drawing without a BOM) was $1,012.35. Without a BOM page, the B quote failed ("couldn't find a Bill of Materials").
- These are instant AI quotes; Loombotic says an engineer reviews every order ⚠️.

**Price and quality (searched 2026-11-27):**
- **No independent reviews exist** for any of the three harness services (Loombotic: directory listing only; NextPCB: own pages only; PCBWay: no harness-specific reviews). All three claim IPC/WHMA-A-620, which is the quality bar to hold them to. Loombotic and NextPCB claim 100 % electrical test.
- **Price is per design, not per wire.** NextPCB's $99 minimum per harness design means **15 separate harnesses ≈ $1,400** vs ≈ $105 in docs/budget.md.
- **So consolidate into 4 multi-branch assemblies:**
  1. BMS low-voltage harness: J3–J8 branches to the taps, GV14, relay coil + AC sense, CN301, button, LED;
  2. charger DC set: P1a, P1b, P2 with the relay;
  3. inverter DC set: P3, P4 with PP45;
  4. mains set: A1, A2, A3.

  Add the fan pigtail as a 5th small line, or buy a fan that already has an XH plug. That's **≈ 5 × $99 ≈ $500 at NextPCB** list (or $0 if NextPCB sponsors). Loombotic is unpriced until there's an account.

**Plan:**
- Order every harness below as one Loombotic order, or one NextPCB order if the sponsorship covers it, after tower17 fixes the lengths.
- The vendor procures the device-side parts it terminates: GV14 (if consigned, ship it), Sunon fan, relay receptacles, PP45, JST housings, the right-angle C13.
- ⚠️ Get a live quote from the editor once lengths are final. The price is unknown today.

## 3. Harness list
Coordinates are option D (x front +, y, z up; mm). BMS connectors (pcb lane):
**One connector per destination** (Chris, 2026-11-27). **All Molex Mini-Fit Jr** (Chris, 2026-11-29: "mini fits for everything"): right-angle **5569 headers, tin, with pegs** on the board; **5557 receptacles + tin 5556 crimps 39-00-0038 (18–24 AWG)** on the cables. Never mix gold and tin. Was Micro-Fit 3.0 (43650 / 43025 / 43030) until 2026-11-29. Positions and pin maps: spec/interface.md §4, spec/requests/pcb-bms-minifit.md.

| Edge | Connector | Pins (pcb schematic, 2026-11-29) |
|---|---|---|
| −x | J1 sense-flex FPC (Hirose FH12, the flex's own tail) | — |
| −x | J2 shunt, 2×4 (39-30-0080) | **Chris, 2026-11-30:** 1 VDD (+5V), 2 PIN8 (PC4, function unknown), 3 MISO, 4 SCK, 5 VSS (GND), 6 NSS, 7 MOSI, 8 PIN7 (OC). Cable plug, mating face, latch up: top 5 6 7 8 = VSS NSS MOSI PIN7; bottom 1 2 3 4 = VDD PIN8 MISO SCK. Mating-face view confirmed by Chris 2026-11-30 ✓. Numbering ✓ Molex 55690002-SD A2 sheet 1 and KiCad 5569-08A2 pads. pcb schematic matches (B19, netlist checked 2026-11-30); routed board matches (e81f4aa, pads checked 2026-11-30 ✓). Diagrams: [j2_pinout.png](img/j2/j2_pinout.png) (cad/analysis/j2_pinout.py) |
| −y (x 82.5…97.4) | J3 power, **2×3** (39-30-0060) | rev B: 2 B+, 4 LOAD+, 6 GND (node A); 1/3/5 open |
| ~~−y (x ≈ −91) J210 chassis~~ | removed in rev B: chassis reference is H201 (interface.md) | — |
| −y (x 87.5) | J4 GV14 coil, 2×1 | 1 X1 (B+), 2 X2 |
| −y (x 18) | J5 LED board, 2×2 | 1 5V switched, 2 DATA, 3 GND, 4 GND |
| +y | J6 charger relay, **2×3 0039300060** (keyed vs the 2×2 J3/J5, pcb 2026-11-29); cable 39-01-2060 + tin 39-00-0038 | 1 coil 86 (B+), 2 spare, 3 coil 85 (kicks to ≈ 150 V; spare 2 separates it from B+), 4 spare, 5 AC_SENSE (relay pin 30, 1 A fused), 6 spare |
| +y | J7 inverter CN301, 2×1 | 1, 2 dry contact (short = inverter off) |
| +y | J8 lid button, 2×1 | 1 BTN, 2 GND |

**BMS-connector facts:**
- **Insulation OD:** Mini-Fit Jr 5556 crimps take a larger insulation OD than Micro-Fit (≤ 1.85 mm); check the 39-00-0038 drawing before choosing 18 AWG wire ⚠️. The modelled 18 AWG is thin-wall (1.85 mm).
- Mated height **13.8 mm** (55690002-SD): the board was lowered 2 mm (1 mm standoffs) so plugs clear the lid by 2.1 mm.
- **Box-air NTC: no separate probe** (dropped 2026-12-16 (pcb): the production BMS board (PCBWay) has headers J1–J8 only; Chris, 30 Nov (pcb B31): "Sensor on board taking over is good", so box air is sensed by the on-board TH1301 at the board's top edge, under the lid; firmware's thermostat reads TH1301). The TEWA TT02-10KC8-T105-1500 probe (picked 2026-12-15, cable C18 in pcb rev V) is dropped with J9. Losing options as recorded 2026-12-15 kept below for reference:
  **Box-air NTC = TEWA TT02-10KC8-T105-1500** (picked 2026-12-15; 10 k ±1 %, B25/85 3435 K ±1 %, Ø5 × 20 TPE tip, 2 × AWG24 TPE leads 1.5 m; TEWA Rev 00 24.09.2015 p. 1; DigiKey 1912-1041-ND, USD 4.75). AWG24 is in the Mini-Fit Jr 39-00-0038/0039 range (18–24 AWG, insulation Ø1.30–3.10, Molex part datasheet 09/14/2022), so no splice: cut to 200 mm, strip the jacket, crimp. ⚠️ Single-core insulation OD unpublished: measure ≥ 1.30 mm before crimping. Losing options: Vishay NTCLE413E2103F102L (AWG30, needs a splice), TE GA10K3435STM010 (AWG24 zipcord, USD 15.61, 1 m), TEWA TT0P (AWG26, needs 39-00-0047, bare copper cap inside the pack).
- **GV14 coil:** Sensata forbids an external diode (internal TVS; X2 can reach B+ + 55 V at turn-off). The board uses 100 V FETs; the harness wire must be ≥ 100 V rated (any normal hook-up wire is).

### Signal (BMS side Molex Mini-Fit Jr 5557 housings, tin 39-00-0038 crimps; 22–24 AWG unless noted)
| ID | From → to | Wires | Device-side connector | Pinout (device → BMS) | Length (CAD route → order) |
|---|---|---|---|---|---|
| H1 Shunt (old, superseded 2026-11-29 by H1 new) | Shunt pigtail receptacle → J2 | The existing harness is the module's pigtail, **soldered directly to the shunt module PCB** (Chris, 2026-11-27 ✓). Its free end is a **10-position 2×5 Mini-Fit-Jr-style receptacle, 8 loaded, non-catalog Tesla coding** (bridge between ckts 6–7, non-standard polarization). **No catalog mate known** ⚠️. H1 = a plug that mates with it → J2 ([tesla-shunt.md §3a](tesla-shunt.md)) | Candidate: Mini-Fit Jr. plug 39-01-3103 + 5558 terminals, **test fit first** ⚠️ | Receptacle ckt → signal: 1 VDD, 2 PC4, 3 MISO, 4 SCK, 5 OC_FLAG, 6 GND, 7 NSS, 8 MOSI, 9–10 empty. To J2 (proposal): VDD, GND, NSS, SCK, MISO, MOSI, OC_FLAG → J2-1…7; PC4 unused | route 121 → **190** (plug to J2); the pigtail itself routes 279 of its ≈ 300 ⚠️ and parks the mated 2×5 pair at (−90, −65, 293), over the shunt |
| **H1 new (Chris, 2026-11-28)** | Chris makes a new shunt harness: wires soldered to the shunt module PCB (replacing the Tesla pigtail) → 8-pin crimp housing that plugs into J2 | 8 wires, 22–24 AWG | **Mini-Fit Jr 2×4: cable 39-01-2080 (5557-08R) + tin crimps 39-00-0038; board J2 39-30-0080** (pcb) (Chris: "mini fits for everything", 2026-11-29). Pin map: Chris, 2026-11-30 (J2 row above). The board is lowered 2 mm for the 13.8 mm mated height; lid unchanged | Modelled route shunt solder exit (−107, −38, 263) → J2 plug face (−119, −0.5, 324): **132 mm**; **cut 200 mm** (route + 30 per end, rounded; Mini-Fit board 2026-11-29) (service slack to unplug with the BMS on its bridge) | — |
| H1 options (superseded 2026-11-29 by H1 new) | If Chris's test-fit passes: J2 = Molex 39-30-1102 right-angle Mini-Fit Jr 2×5 and the Tesla pigtail plugs straight in (no harness). Needs 13.8 mm mated height (vs 12 limit) and 2.76 mm tails, so the lid goes up 2 mm (z 333 → 335) and the bridge standoffs to 4 mm. Otherwise: J2 Micro-Fit 2×4 plus a short Mini-Fit Jr ↔ Micro-Fit adapter harness (pcb audit, 2026-11-27) | — | — | — | — |
| **H2 Power taps** | B+ (ring at the Z-strap top nut); LOAD+ (2151 inverter stud); GND (node-A nut) → J3 (x 82.5…97.4, −y edge) | 3 × 18 AWG | B+: **M8 ring** (strap-top nut, 5191 M8 stud; was M6); LOAD+: **M8 ring** (2151 inverter stud, Blue Sea: M8; was M10); GND: M8 ring. **No inline holder (Chris 2026-12-01); fuses F201 5 A and F202 2 A are on the BMS board** | B+ → J3-2; LOAD+ → J3-4; GND → J3-6 (rev B) | Model centreline **B+ 116, LOAD+ 67, GND 294 mm** (2026-12-01; unfused ≤ 178 mm ✓ W3 for B+ and LOAD+; order lengths are not set) |
| **H2b IMD chassis reference** | **H201 plated hole (M3 ring)** → first ring on the **rear-plate −y S-M3-0 bond nut** (y −49, z 324; D58 / review-pebond M2: ring, DIN 6796 M3 conical spring washer (review-pebond4 M1), ISO 7380 M3 × 5, 0.4 N·m). Final length: "PE bond leads" table below. ⚠️ Not J3: J3-4 is LOAD+ (was listed here by mistake until 2026-12-01, pass 10 B1: built as written it bolts LOAD+ to the shell) | 1 × 22 AWG green/yellow | M3 ring / M3 ring | CHASSIS ↔ H201 | see the PE bond leads table |
| **H3 Outputs** | J4 → GV14 coil; J6 → charger relay coil (+ AC sense); J7 → inverter CN301 | 4 × 20 AWG (J4, J6) + 2 × 22 AWG (J7: SXH-001T-P0.6 takes 22–28 AWG; pcb C06 REV B) | GV14: its own **38 cm flying leads**, red X1+ / black X2−, terminated by the vendor at full length (no cut; W1, R7). Relay: 2 × 6.3 mm FASTON receptacles + boots on pins 85/86 ⚠️ (coil tab size to check). CN301: **JST XHP-2 + SXH-001T** | J4: X1, X2 (plug tagged "GV14 COIL" in a distinct colour: the 2×1 group J4/J7–J9 is keyed only by labels, T6). J6 (2×3): 1 = 86, 3 = 85, 5 = AC_SENSE, 2/4/6 spare. J7: CN301-1, CN301-2 (*proposals*) | GV14 route 160 of its own 380 ✓ (≈ 220 mm slack to tie off ⚠️); J6 → relay 86 108 → **170**, 85 100 → **160**; CN301 78 → **140** mm |
| **H4 Lid + front** | J8 → lid button; J5 → LED board | 2 + 3 | Button: its own terminals (part TBD ⚠️); LED link: J5 Mini-Fit Jr 2×2 (5V, DATA, GND, GND) | J5: 5V, DATA, GND. J8: BTN, GND (*proposals*) | button 209 + 150 → **420**; LED 149 → **210** (header on the LED board back, top, y −60) |
| **H5 AC-present sense** | Charger side of the relay (pin 30) → BMS | 1 × 22 AWG Alpha 3051, 160 mm (24 Dec: 19 to 20 mm bared and folded back, so the crimp grips it); free end crimped by Chris with C10 into the pin-30 DNF10-250 (insulation 3.68 + 1.57 = 5.25 of 6.0); 20 mm Q5-3X-3/8 heat shrink over both behind the push-on; pull test 356 N (10 AWG), 36 N (22 AWG) | No fuse on the wire (Chris 2026-12-01): 100 kΩ on the board at J6-5; behind the 30 A MRBF only from the pack side, not from the charger | → J6-5 AC_SENSE; no return wire (ground via J3) | Model centreline **119 mm** (✓ W3) |
| **H6 Inverter fan** | Sunon MF40201VX-1000U-G99 leads → inverter CN100 | 2 or 3 × 26 AWG | **JST XHP-3 + SXH-001T** (1 +V, 2 −V, 3 PWM if the fan has a tach/PWM lead; the -G99 is 2-wire ⚠️) | fan red → CN100-1, black → CN100-2 | route 47 on the fan's own leads (length unread ⚠️) |
| H7 Antenna | ESP32-S3-WROOM-1U U.FL to the **RP-SMA bulkhead jack in the lid** (MB-53, 24 Dec 2026; was the rear plate), external antenna Abracon PRO-EX-348 stub (PCB-36, 19 Dec) | coax 1.13 mm | **bought pigtail TE Linx CSI-RGFB-300-UFFR** (drawing CSI-RGFB-ccc-UFFR-p rev D: 300 ± 4.5 mm from the U.FL plug to the bulkhead hex; insertion loss 0.73 √f = 1.1 dB at 2.45 GHz) | jack at (x 56, y −47) in 2 Keystone 7687 nylon shoulder washers (coax shield = pack−; chassis floats) | 285 + 15 rigid tail = 300 (harness17 `coax_path`: over the board, then 3.1 turns under the jack); bend R ≥ 8 mm (7 × OD) |
| — Sense flex | Flex PCB tail → J1 FPC | — | made with the flex (pcb lane) | — | — |

### DC power (105 ℃ fine-strand, tinned lugs, adhesive heat shrink)
| ID | From → to | Wire | Ends | Current / fuse | Length (route → cut, terminal datum to terminal datum, pcb rev AA) |
|---|---|---|---|---|---|
| **P1a Charger + to relay** | NPB-360 TB V+ (−124, 38, 240) → relay pin 30 (−132, 35, 285) | 10 AWG red | TB: bootlace ferrule ⚠️ (DT-66 screw terminal) → 6.3 mm FASTON receptacle for 10–12 AWG ⚠️, **horizontal along +y onto relay pin 30** (MB-48: the relay lies on its side on deck 2) | 20 A | route: §3b; cut length: the harness sheet |
| **P1b Relay to fuse** | relay pin 87 (−132, 35, 303) → 2151 charger stud, the outer one (71, −47, 282), straight ring (harness17 lugS, 240°) | 10 AWG red | FASTON → 5/16″ (M8) ring (2151 output stud is 5/16″, audit 2026-12-03) | 20 A; MRBF 30 A; **leaves relay pin 87** (MB-48: relay on its side) | route: §3b; cut length: the harness sheet |
| **P2 Charger −** | NPB-360 TB V− (−124, 18, 240) → shunt node B (−80.5, −59, 256), straight ring at 345° | 10 AWG black | ferrule → M8 ring (node-B bolt M8 ✓) | 20 A | route: §3b; cut length: the harness sheet |
| **P3 Inverter +** | NTS-400P TB1 (red 1327) (−111, −9, 290) → 2151 inverter stud, the inner one (45, −47, 282), two straight rings (lugS, 147° and 203°, 24 mm hole to wire) | 2 × 10 AWG red (max for 261G2) | **Anderson 1327 + 261G2-LPBK** → 5/16″ (M8) ring | 41 A at 400 W, 11 V; MRBF 50 A | route: §3b; cut length: the harness sheet |
| **P4 Inverter −** | TB1 (black 1327G6), two wires: lower → node B, 110°; upper → the − rail's M4 thread (−45.5, −66.5), −16° | 2 × 10 AWG black | 1327G6 + 261G2-LPBK → M8 ring PN10-56R-D (node B) and M4 ring PN10-8R-L (rail) | 41 A | route: §3b; cut length: the harness sheet |

**Which length to build to:** pcb's cable sheets (rev Z), measured from ring hole or terminal tip. The bold lengths above are bare cuts between barrel mouths, so they read shorter.

**Bends (20 Dec):** all five leads are straight runs joined by true arcs at 3 × OD on the centre line (R 17.4 mm). `cad/route_arcs.py` searches the corner points against the clearance map; the corners are in `cad/harness17_arcs.json`.
- Before, the elastic router left bends of 1.4 to 2.9 × OD, because it could trade radius against clearance.
- The relay stays where it is: the modelled 20 mm push-ons leave room for a 3 × OD quarter turn of the modelled 5.8 mm wire.
- **Real parts (pcb rev Z, checked 20 Dec by calculation, not in the CAD):** the push-ons are longer and the wire is thinner (CNC Tech 1332-10, OD 3.68 mm ⚠️ DigiKey parameter, measure on arrival).
  - Pin 30, Molex 19013-0033, 26.16 mm max: a 3 × OD turn ends 4.3 mm inside the footprint limit and 11.0 mm from the wall.
  - Pin 87, Panduit DNF10-250FIB-D, 25.2 mm max: 5.2 mm and 11.9 mm.
  - The extra length hits no part. With a 4.45 mm wire the margins to the footprint limit are 1.6 and 2.5 mm.
  - **Side clearance (20 Dec, by calculation, makers' maximum sizes from pcb message 258):** the Molex piggyback does not fit. It overlaps the pin 85 push-on by 0.40 mm (height 8.5) to 0.65 mm (height 9.0; the maker gives no height ⚠️ pcb's estimate).
  - A plain Panduit DNF10-250FIB-D on pin 30 clears pin 85 by 0.70 mm; pins 87 / 86 clear by 0.80 mm.
  - **Decision (with pcb, 20 Dec): delete the piggyback.** C10 and a 22 AWG AC-sense wire are crimped together in the plain DNF10-250FIB-D on pin 30. By size they fit: 5.25 + 0.33 = 5.58 mm² in a 4.0 to 6.0 mm² barrel; insulation 3.68 + 1.62 = 5.30 of 6.0 mm. No bare tab, no new part, and the sense wire keeps its short route (107.9 mm today).
  - ⚠️ Panduit approves only pairs of 14, 16 or 18 AWG in this part (A41196 note 6), so it needs sample crimps with a pull test on each wire (pcb puts it on the sheet).
  - Limit for the unfused sense wire (W3): at most 172.8 mm crimp to crimp at maximum tolerance, because 5.2 mm of board copper counts towards the 178 mm.
  - Losing options: join at the charger V+ terminal (about 195 mm of unfused wire, over the W3 limit; two wires in the FSD82-12-C ferrule not approved either); keep the piggyback (clash); swap pins 30 and 87 so the piggyback sits on 87 (fits by 0.58 mm, but keeps the bare tab and re-routes both 10 AWG wires).
  - ⚠️ The CAD still has 20 mm push-ons, 5.8 mm wire and an 18 AWG sense wire.
- Losing option, right-angle push-on (Molex 0190060019): its wire leaves in the plane of the tab, into deck 2 or the next pin.

**Ring shape at the M8 landings (2026-12-12, pcb asked; main-battery self-check, not a review):**
- **2151 studs (P1b = C11, P3 = C13): straight ring.** The CAD has always modelled a straight lug here (`harness17.py` `lugS`). pcb's pick: Panduit PN10-56R-D (12–10 AWG, 5/16″, hole 8.4, L 30.7, W 13.2, hole to sleeve end 24.1 mm; Panduit drawing A41186 rev 14). It sits inside the modelled envelope (ring Ø17, 24–30 mm hole to wire).
- **Node B (P2 = C12, P4 = C14): two straight Panduit PN10-56R-D rings** (19 Dec, MB-44). C12 points at 345°, C14 lies on top at 103°, runs level under deck 2's shelf and rises round the shelf's rear end.
  - Why: the Klauke 41R8 upturned ring (adopted 12 Dec) had no North American stockist, was rated for coarser strand and needed its own crimper. Straight rings deleted all three problems; no part was added. A notch cut in deck 2 for C14 on 19 Dec was deleted again on 20 Dec.
  - Checks: full run p, 20 Dec: no interference, clearance and assembly PASS.
  - Earlier sweep (`cad/checks/nodeb_straight_ring_sweep.py`) found every angle blocked: SB175 (0–45°), deck 2 (60–150°), shunt PCB (120–240°), wall (210–345°). It assumed an uncut deck 2 and a bend straight after the sleeve.
  - Losing option, flag ring: the wire still leaves horizontally.
  - ⚠️ PN10 thickness 1.3 and sleeve OD 8.4 are assumed, not on the drawing.

### Mains (UL 1015 / 105 ℃, 18 AWG, kept apart from LV, W5)
| ID | From → to | Ends | Pinout | Length (route + loop → order) |
|---|---|---|---|---|
| **A1 AC in** | Lid IEC C14 inlet (144, 0, 308) → NPB-360 C14 inlet (front, y 50) | Inlet side: Schurter 6100-3 3-144-633 (screw-on, solder terminals; replaced the 6162.0005 in MB-23), leads soldered and booted on the bench, before the C13 end goes into the charger (C15); charger side: **L-com ACPWRC-C13LR** right-angle C13 (field-term, screw terminals: the vendor terminates it) | L → L, N → N; PE carried in A1 all the way into the lid, its tail (`w_a1_pe`) with its own ring on the lid's earth stud | 144 + 150 → **360** mm |
| **A2 AC out** | NTS-400P CN500 (top entry on the inverter's board, (94.8, 56.5); leaves upward, turns out under the cover's edge) → over A1 at z 293.5 → up under the lid NEMA 5-15R (148.5, 57.5) → tie `w_a2_lugs` at z 300.8 → L, N and FG **soldered straight onto the Qualtek 738W-X2/35 solder lugs** (MB-47, 19 Dec: no WAGO, no splice, no tails; Chris: "Why do you need Wagos or butt splices in the first place? Delete the fucking part") | CN500: **JST VHR-6N + SVH-21T-P1.1**; outlet end: three leads stripped 6 mm and tinned, each wrapped through its lug hole and soldered; L and N lugs under Qualtek Q2-F3X-1/4 heat-shrink (3:1, 600 V), 15 mm over lug and lead | CN500-6 L → outlet L lug (brass, x 142.5); CN500-4 N → N lug (x 152.5); CN500-1 FG → G lug (x 147.5, −y side), soldered together with the outlet PE lead `w_a3_pe_out`; CN500-2, 3, 5 empty | 43 to the tie + 17 / 16 / 25 (L / N / FG) to the lugs + 150 → **270** overall, unchanged (pcb rev W/X value; slack in the loop) |
| **A3 PE bonds** | **The lid's PEM FH-M4-12 stud** at (123, 39): four Panduit PN18-8R-C rings, one per lead (24 Dec), from the lid outlet, inlet, charger (A1's own earth wire), chassis; DIN 6796 M4 conical spring washer (McMaster 91477A141) + ISO 4035 M4 thin nut, zinc steel class 04 (McMaster 90695A035), 1.6 N·m. The chassis lead goes on to the front-plate FH-M4-12 stud (y 75, z 324; ring `pe_ring_F1`) | PN18-8R-C on every end that sits on an M4 stud | — | see the PE bond leads table |

### PE bond leads (D58 as amended by review-pebond, 2026-12-04): 18 AWG green/yellow, 105 ℃, insulated rings both ends; home-built by Chris since 18 Dec (MB-44, C17 HOME BUILD)
Lengths from `cad/harness17_paths.json` (route of the modelled centre line); order = route + 50 mm service slack, rounded up to 10 (+150 mm loop on lid leads). Ring sizes are the stud thread: M3 ring = #4/#6 stud, M4 ring = #8 stud Rings are Panduit PN18 (22-18 AWG, insulated); sleeve ends at most 18.5 (#6), 19.3 (#8) and 23.3 mm (5/16") from the stud (Panduit drawing A41543 rev 15A, read 24 Dec 2026).
| ID | Lead | From → to | Ends | Route mm | Order mm |
|---|---|---|---|---|---|
| A3 | `w_a3_pe_in` | inlet PE lug → lid earth stud, second ring `lid_pe_ring_in` (M4 ring) = Panduit PN18-8R-C at 69° | PE solder lug of the 6100-3, lead leaves toward +x and 36° up, along the outlet's front side and round its converter-side corner | 86 | **130** ring hole to stripped tip |
| A3 | `w_a3_pe_out` | outlet G lug (soldered together with C16 FG) → lid earth stud, first ring `lid_pe_ring_out` (M4 ring) = Panduit PN18-8R-C at 238° | down, under the inlet's rear edge, up to the ring | 90 | **130** ring hole to stripped tip |
| A1 | `w_a1_pe` | tail of A1's own PE conductor (C15): leaves the A1 bundle 24 mm before the inlet (146, 36.6, 297) → lid earth stud, third ring `lid_pe_ring_chg` (M4 ring) = Panduit PN18-8R-C at 291° | A1 carries it from the charger C13 into the lid; under the inlet's rear edge, up to the ring | 67 past the bundle, 190 in all | **460** ring hole to stripped tip, unchanged |
| A3 | `w_a3_pe_ch` | **chassis lead, the only lid-to-body earth lead**: lid earth stud, last ring `lid_pe_ring_ch` (M4 ring) at 121° → front-plate FH-M4-12 stud, first ring `pe_ring_F1` (M4 ring), tongue −y; both Panduit PN18-8R-C, insulated (drawing A41543 rev 15A) | tied to A1 (tie `w_a3_pe_ch`, 14 mm of contact), then under the C16 bundle and up behind the outlet; it leaves the pack with A1. Its slack is 27 mm more than C15's L and N, so earth is never the first lead to go taut | 145 + 2 × 19.3 (ring sleeves), the rest is loop | **400** hole to hole (370 before the stud moved, 24 Dec) |
| H2b | `w_h2b_chassis` | BMS H201 (M3 ring, tongue toward −x since 2026-12-04, was −y) → rear plate −y S-M3-0 bond nut, first ring `pe_ring_RA1` (M3 ring), tongue toward −y, straight at the side wall (24 Dec 2026: toward +y its sleeve sat in the fan's way at step 9) | M3 ring / M3 ring; 22 AWG green/yellow | 90 | **140** (was 130) |
| A3 | `w_pe_bf` | body B front wall S-M3-0 nut (x 132, z 304), ring `pe_ring_BF` (M3 ring) → front-plate FH-M4-12 stud, second ring `pe_ring_F2` (M4 ring) = **Panduit PN18-8R-C**, insulated (drawing A41543 rev 15A: sleeve ends 17.8 ± 1.5 from the stud), tongue down and **46° (44–48°)** toward −y, its sleeve beside F1's; dressed route (24 Dec 2026): down along the wall, under the NEMA outlet, toward the middle and up to the ring in one curve, R 9.5 = 3.4 × OD (`bends17.py` fails a PE lead under 3 × OD). Never bend at the sleeve's mouth. Cut length hole to hole: 18.5 + 19.3 of rings, 82 of parked route while the front plate stands 32.55 mm out (step 0b to 4), 5 for bends = 125 | M3 ring / M4 ring | 72 | **125** |
| A3 | `w_pe_la` | body A rear wall S-M3-0 nut (x −120, z 304), ring `pe_ring_AR` (M3 ring) → rear plate −y S-M3-0 nut, second ring `pe_ring_RA2` (M3 ring) | M3 ring / M3 ring | 66 | **120** |
| A3 | `w_pe_lb` | body B rear wall S-M3-0 nut (x −124, z 304), ring `pe_ring_BR` (M3 ring) → rear plate +y S-M3-0 nut, ring `pe_ring_RB` (M3 ring) | M3 ring / M3 ring | 69 | **120** |

- Torques at the rings: docs/torque.md (S-M3-0 0.4 N·m; both FH-M4-12 studs, front and lid, 1.6 N·m with DIN 6796 M4 + ISO 4035 thin nut).
- **Bend radius, every PE lead (PE bend gate, 2026-12-04; numbers re-read 19 Dec after MB-47):** every PE lead is a modelled dressed route. `bends17.py` measures the stored path, centre line / inside of the bend: `w_a3_pe_in` 3.30 / 2.80, `w_a3_pe_out` 3.39 / 2.89, `w_a1_pe` 3.34 / 2.84, `w_a3_pe_ch` 3.27 / 2.77 (these four re-read 24 Dec), `w_a2_fg` (C16 FG, on the G lug) 3.16 / 2.66, `w_h2b_chassis` 3.25 / 2.75, `w_pe_bf` 4.47 / 3.97, `w_pe_lb` 5.89 / 5.39, `w_pe_la` 7.63 / 7.13 × OD. The gate checks both: centre line ≥ 3 × OD (Chris's rule, his post "It Must Be Beautiful", LESSONS.md 15) and inside ≥ 2.5 × OD (review floor for static PE leads, D59). Common harness practice for static single wire is quoted as ≥ 2–3 × OD ⚠️ (A-620 is paywalled; not read). Positive controls: the 2336165 `w_pe_bf` and 69f08e1 `w_a3_pe_lid` routes, and a 2.9 × OD centre-line arc. Routes (`cad/harness17.py`, `fillet`: straight runs and true arcs):
  - **Lid earth leads (24 Dec):** one ring per lead on the lid stud. The inlet, outlet and A1 PE leads stay on the lid or ride with A1, no service loop of their own (86 / 90 / 67 mm routes, every arc R 10.5 = 3.6 × OD). Only `w_a3_pe_ch` crosses lid to body: it rides with A1 and carries A1's loop + 20 mm. History: until MB-47 the splice was on the front-plate stud and three lid leads (`w_a3_pe_in` 199, `w_a3_pe_out` 251, `w_a3_pe_lid` 170 mm, each with a modelled 150 mm loop) hung in the front corridor; Chris, 19 Dec: "it'll be a horrible, horrible assembly nightmare for me to take the lid on and off with all of these ground wires floating around … You have so much wire there. I don't think you need that much wire. It's so ugly."
  - **Cuts (24 Dec, four rings):** outlet and inlet lead 130 each: route + 19.3 ring sleeve = 109 / 106, the rest for the solder end and dressing. C15's earth wire 460: 41 beside the post + 82 bundle + 67 tail + 19 sleeve = 209, the rest is loop. Chassis lead 400: 145 + 2 × 19.3 = 184, so 216 mm of loop against 189 on C15's L and N; it stows in the front bay (127 cm³ was more than 6 mm from every part before the stud moved; ⚠️ not measured again).
  - **Lid upside down beside the pack, converter side** (lid 5 mm off the wall, box 370 mm above the bench; shortest line over the wall and the lid's turned-up edge, no bends): chassis lead needs 136 of 361 mm free, C15 L and N 227 of 295, C15 earth 223 of 386, C16 143 of 280, button 235 of 300, antenna coax 240 of 300. On a 420 mm box C15 has 17 mm left. The chassis lead is far from taut in each case; C15's L and N go first.
  - `w_h2b_chassis` 140 hole to hole (24 Dec): it needs 137 = 90 route + 2 × 18.5 ring sleeves + 10 slack, so the route may grow by 3 mm at most.
  - **Install rule:** form each bend over a ≥ 9 mm mandrel (6 mm for the 22 AWG H2b), never at a barrel mouth; the chassis lead is tied to A1 once (tie `w_a3_pe_ch`), the other lid leads need no ties (each ≤ 90 mm).
- ⚠️ Conductor size not checked against the upstream protective device or a named standard (review note 12).
<!-- /pe-bond-leads -->

**Not harnesses (no cable):** SB175 (busbar contacts bolted to the bay copper), all bay copper, the sense flex.

### Home build of the lid mains (MB-44, 18 Dec; pcb rev X, 5bedfe85)
Chris, 18 Dec: "crimping JSDs and minifits, I'm not going to do that … I'm completely fine with doing high voltage harnesses myself." Where the rows above say "vendor-soldered" or "vendor-built" for C15 and C17, Chris now does it; the vendor's 1500 V hipot is gone.
- **Who builds:** the vendor builds C02, C04, C06, C07, C08, C09 and C16 (C05 when the relay layout is set). Chris builds C03, C15 and C17 now, and C10–C14 later. C03 and C15 go to Chris by default; he hasn't named them.
- **C16 as shipped (MB-47):** a JST VHR-6N lead, L and N 280 mm, FG 300 mm so that earth goes taut last (24 Dec), to three ends stripped 6 mm and tinned, for soldering straight onto the Qualtek 738W-X2/35 lugs.
- **Outlet:** Qualtek 738W-X2/35, snap-in, solder lugs (drawing R. Nuti 11-03-16, p. 1: panel 0.8–2.0 mm, cut-out 24.5 × 24.5 +0.2/0, brass t 0.6 tin-plated lugs, 15 A 125 VAC, UL / cUL, tamper-resistant). **On the bench:** C16 is soldered to it first, its plug and the earth ring go through the hole from outside, then the outlet is pressed in (README 17 (a), since 24 Dec); the coated lid is 1.70–1.97 mm against the 2.0 maximum. If it won't latch, scrape the coat locally under the latches (bare aluminium there is earthed through the lid stud), then press it in.
- **Joints:** none. C16 L, N, FG are soldered onto the lugs; the outlet PE lead `w_a3_pe_out` is soldered on the G lug beside C16 FG (⚠️ two 18 AWG on one G lug: lug 4.8 wide, hole size not dimensioned on the drawing; trial-fit both before soldering). Heat-shrink (Qualtek Q2-F3X-1/4, 15 mm) over L and N, slid on before soldering, shrunk after. One tie (`w_a2_lugs`) holds the three leads within 20 mm of the lugs.
- **Dropped (MB-47):** the two WAGO 221-412, the three 14 AWG solid tails (Alpha Wire 541401), the Panduit JN418 closed-end splice and the IDC outlet 739W-X2/45.
- **Pull test:** 20 N on every crimp and solder joint Chris makes (inlet lugs, outlet lugs, rings).
- **Earth continuity:** inlet PE pin to the lid stud, the outlet G contact, both body walls, the rear plate, the front stud, the outlet ground and the charger C13 earth, < 0.1 Ω each, read as < 0.50 V at 5 A from a bench supply.
- **Mains to earth,** L and N tied together against PE, multimeter on 20 MΩ or higher, both ways round: open. Cable C15 alone before its C13 goes into the charger (v17 README step 0a), C16 on the outlet, then the inlet and the outlet of the built pack with CN500 unplugged (step 17 (i)). No 500 V tester (Chris, 29 Dec 2026), so the pack's inlet goes only into a GFCI outlet.
- ⚠️ **C13 and C14 are wrong as drawn (24 Dec review):** the inverter's DC input is two Powerpole pairs, each behind its own internal 40 A fuse, so each cable needs two 10 AWG wires. Confirmed on the real inverter (Chris, 24 Dec): red to red and black to black beep, so each pole's two contacts are joined inside. Modelled 24 Dec, full check still to run; don't cut either cable. Pack end (24 Dec, fit-tested on the model, routes not proven): two PN10-56R-D per stud, upright, one wire each; 2151 inverter stud at 147° and 203° on the inner stud (24 Dec: fuse positions swapped, so that each fuse lifts out alone; was 237° and 147° on the outer stud); node B at 110° with C12 at 345° (57° withdrawn, see the next point). Limits at node B: from about 115° up the sleeve hits the shunt's PCB, below about 55° it hits the SB175 housing. ⚠️ At 53° apart the two sleeves clear only up to about 9.2 mm OD (sleeve starting 9.2 mm from the hole centre): measure the first ring before cutting C14; a bigger sleeve needs another answer at node B. Ring from Panduit A41186 rev 14: tongue 1.02 thick, width 13.2 ±0.3, hole centre to sleeve end 24.1 ±1.0; sleeve OD not given ⚠️ (8.4 was our assumption), measure one. Blue Sea allows stacked terminals on the 2151, nut 8.47 N·m maximum; about 6.3 mm of thread left past the nut ⚠️. Rejected: one ring for both wires (TE 31808: 0.3 % area margin, the pair may not enter the barrel, about USD 1,554 tool); a ring turned over under the first (hits the fuse body and the shunt bar).
- **C14's second wire gets its own screw (24 Dec, MB-52; full model check clean 24 Dec 11:19):** an M4 thread at (−45.5, −66.5) in a 12 mm wide ear of the − rail, in front of the SB175, load side of the shunt like node B. **Replaces the 57° ring at node B.**
  - Joint: Panduit PN10-8R-L ring, DIN 6796 M4 washer (S19), M4 × 6 button head (S1) into the copper, 0.8 mm past it. **No bolt, nut or hex pocket;** screw and washer are already on the hardware BOM. The bay plate gets a plain Ø5 hole under the tip. ⚠️ Torque not set: about 1.2 N·m is my estimate for 3.2 mm of copper thread.
  - Ring (Panduit A41186 rev 14, read 24 Dec): hole 4.3 ±0.3, width 9.4 ±0.3, tongue 1.02, hole centre to sleeve end 22.3 ±1.0, wire insulation 3.05 to 5.72, brass sleeve grips the insulation. Same family and tools as PN10-56R-D. DigiKey.ca 24 Dec: CAD 2.89, in stock.
  - Rejected: PN10-10R-D (hole 4.8 at the smallest, M5 may not enter; pcb); PMV6-5R-L (fits M5, but no insulation grip, and needs the bolt, nut and pocket); TE 35605 (insulation 4.32 minimum, our wire is about 3.7); M6 (no room for a socket).
  - Gap to the + rail: the ring turns to −10°, away from it. By hand calculation bare metal may then reach about 13 mm from the hole centre before the gap drops under 10 mm (about 11 at 0°). ⚠️ The drawing gives no sleeve start or OD: measure the first ring before cutting.
  - Why not at node B: a ring needs 24.1 mm to its sleeve end, then a 13.4 mm bend. Rising wires fit only below about 35° or above about 145°; those run into the SB175 or the shunt's PCB. C14's first wire uses 110° and C12 345°. Two routing runs failed at 57° (bends 4.7 and 5.7 mm short).
  - Not possible instead: the SB175's own − stud (its nut is under the plate); a hole in the shunt bar (bought part); a bolt behind the SB175 (deck 2 covers it).
  - Checked with the earlier M5 version, ring at 0°: route 193 mm at full bend radius, 1.12 mm to parts, 0.58 mm to other wires (targets 1.2 and 0.6); ear to + rail 11.9 mm; ear to the nylon plate screw 1.2 mm. **Repeat all of it for M4 at −10°.**
- **C13's two wires and the charger wire C11 share the slot between the SB175 and the inverter** (12.8 mm wide): stacked at y −27, z 283.8 (C13 lower), 288.9 (C13 upper) and 294.0 (C11). C13's lower wire, C11, C12 and C14's first wire are routed (24 Dec). ⚠️ C13's upper wire and C14's second wire are still being routed: as first tried they cut 3.3 and 3.4 mm into the SB175 housing. The fuses were swapped the same day (50 A inverter fuse on the inner stud, 30 A charger fuse on the outer one), because the inverter ring at 147° lay over the charger fuse and it couldn't lift out. Tried and dropped: rings at 305° and 315°, no 3 × OD route past the contactor.
- **C13 length** is 340 mm in rev X (was 335): the PN10-56R-D's 24.1 mm from hole to sleeve end failed pcb's minimum-length check at 335.
- **Panduit PN10-56R-D** ends all four 10 AWG pack leads (C11 to C14): one part number, one tool.
- Build order and tests: versions/v17-option-d/README.md, "Lid mains wiring, Chris-built".
- **Charger DC terminals (C10, C12), read 18 Dec:** MEAN WELL NPB-360-SPEC (file 2026-07-06, Plug Assignment) names the block only: "DT-66-B11W-02 or equivalent", 300 V 40 A. It gives no wire range, strip length or torque. From Dinkle's sheet for the sibling DT-66-C11W (v1.1, 2025-03-08, pp. 2–3): 18–8 AWG solid or stranded (UL), 0.75–6 mm² (VDE), strip 12–13 mm, M4 screw, 1.2–1.7 N·m. ⚠️ B11W assumed the same as C11W. ⚠️ Ferrules aren't mentioned by either maker, so the FSD82-12-C (6 mm², 12 mm pin) fit is unconfirmed: test-fit one on the real block. Fallback: bare 10 AWG stranded, which is inside the rated range (never tinned under a screw clamp).

## 3a. How the lengths were measured (tower17, 2026-11-27)
> **2026-11-30:** lengths in §3 and §3a are superseded by §3b.
- **Route:** centre line of the modelled tube, connector exit to connector exit (ring ends: from the ring barrel; B+ and LOAD+ include the 39.6 mm holder). Routed top-down, clear of every fuse lift-out prism, mains ≥ 7 mm from LV wiring and pack copper (`cad/clearance_v17.py`).
- **Order length** = route + 30 mm per end (termination + tolerance) + 150 mm service loop for lid parts, rounded up to 10 mm. ⚠️ Vendors differ on where length is measured (housing face vs crimp): state "end of connector to end of connector" on the drawing.
- Re-run: `~/.venvs/cad/bin/python cad/harness17.py` prints every route. The pre-CAD drawing set (`docs/harness-drawings/`) and its quotes used the old lengths ⚠️: regenerate before ordering.

**CAD findings for the harness vendor and the pcb lane:**
- J2, J4–J8 mate **horizontally** (right-angle Mini-Fit Jr into the plug room), not from above (W4); every one is reachable with the lid off ✓ (assembly check).
- J3 (1×4, 15.9 mm wide) sits at x −88.5: it ends 3 mm outside the claimed −y plug room (x −105…−84) to clear the BMS M3 screw at (−100, −10) ⚠️ pcb.
- GV14 coil lead has ≈ 190 mm of slack and H1 none beyond its 60 mm.

## 3b. Spline-routed lengths (D47, 2026-11-30): these replace the model lengths above
Routes are now true splines (`cad/wire_router.py`: minimum bending energy, straight leads at every connector, ≥ 0.9 mm to parts, mains ≥ 6 mm to copper and LV). Order length = model + 50 mm service slack, rounded up to 10 (lid ends + 150 mm loop as well). ⚠️ The LOAD+ holder moved 14 mm toward +x and the BMS connectors moved (160 × 65 board, final rev A 2026-11-30): lengths below are final for that board. Tie every 50 mm, nibs up, first tie ≤ 25 mm from a connector.

**Current routes, 24 Dec 2026** (real ring sleeves from Panduit A41543 rev 15A, 18 AWG drawn at 2.8 mm). Each length is the centre line from sleeve or push-on mouth to connector housing or the next mouth; add the ring, the crimp and the slack. **Order lengths are on harness's cable sheets, not here.** Older lengths elsewhere in this document are history.

| Cable | ID | Run | Route mm | Note |
|---|---|---|---|---|
| C10 | P1a | charger V+ terminal → relay pin 30 (push-on mouth) | 78 |  |
| C11 | P1b | relay pin 87 (push-on mouth) → 2151 charger stud ring, 240° | 321 |  |
| C12 | P2 | charger V− terminal → node B ring, 345° | 227 | passes 1.0 mm outside the 18 mm socket on the node B nut |
| C13 | P3 | inverter red, lower → 2151 inverter stud ring, 147° | 272 |  |
| C13 | P3b | inverter red, upper → same stud, 203° | 211 |  |
| C14 | P4 | inverter black, lower → node B ring, 110° | 95 |  |
| C14 | P4b | inverter black, upper → − rail M4 screw (ring PN10-8R-L), −16° | 218 |  |
| C01 | H1 | shunt board → J2 | 110 |  |
| C02 | B+ | Z-strap top nut ring, −90° → J3-2 | 110 | M8 ring: hole centre to sleeve mouth 23.3 mm at most, so 133 from the hole. Unfused, limit 178 mm with the board copper |
| C02 | LOAD+ | 2151 inverter stud ring, **52°** (was 90°) → J3-4 | 95 | 118 from the hole. Unfused, limit 178 mm: with the 10 mm slack and +5 tolerance the route may be at most 119 mm |
| C02 | GND | node A ring, 90° → J3-6 | 321 | 344 from the hole. New lane along the −y side, over node B and beside the contactor coil wires (was beside the inverter, no room for 2.8 mm wire there) |
| C03 | H2b | BMS H201 ring, 180° → rear plate −y nut, ring RA1, tongue toward **−y** | 90 | both rings M3, 18.5 mm at most from the hole |
| C04 | H3 coil | GV14 leads → J4 | 221 | of the GV14's own 380 mm, not cut |
| C05 | H3 86 | J6 → relay pin 86 | 85 |  |
| C05 | H3 85 | J6 → relay pin 85 | 112 |  |
| C05 | H5 | J6-5 → relay pin 30, crimped with C10 | 101 | unfused, limit 172.8 mm crimp to crimp |
| C06 | H3 CN301 | J7 → inverter CN301 | 123 |  |
| C07 | H4 button | J8 → lid button | 93 | plus the 150 mm lid loop |
| C08 | H4 LED | J5 → LED board | 103 |  |
| C09 | H6 | fan → inverter CN100 | 84 |  |
|  | H7 | antenna pigtail, bought at 300 mm | 285 | held to the board beside the ESP32 with Kapton, within 40 mm of the U.FL |
| C15 | A1 | C13 plug on the charger → lid inlet | 147 | 41 mm of it side by side past the post (106 to there; corrected 24 Dec, found by harness); plus the 150 mm lid loop |
| C16 | A2 | inverter CN500 → outlet lugs | 65 | plus 17 (L), 16 (N) and 25 (FG) at the lugs, plus the 150 mm lid loop |
| C17 | PE in | inlet earth lug → lid stud, 69° | 86 | M4 ring 19.3 mm at most from the hole |
| C17 | PE out | outlet G lug → lid stud, 238° | 90 | M4 ring |
| C15 | PE A1 | A1's own earth tail → lid stud, 291° | 67 | past the bundle, which it leaves 24 mm before the inlet; 190 in all; M4 ring |
| C17 | PE chassis | lid stud, 121° → front plate stud, ring F1, −y | 145 | both rings M4; plus the lid loop and 20 mm |
| C17 | PE BF | body B front nut, 315° → front plate stud, ring F2, **46°**, sleeve beside F1's (was 40°) | 72 | M3 ring 18.5, M4 ring 19.3 mm at most from the hole |
| C17 | PE LA | body A rear nut, 225° → rear plate −y nut, ring RA2, down | 63 | both rings M3 |
| C17 | PE LB | body B rear nut, 225° → rear plate +y nut, ring RB, down | 63 | both rings M3 |

P1b and P3 run on the deck-2 shelf; ties every 50 mm. ties modelled (`cad/ties17.py`).

## 4. Findings for the pcb lane (sent 2026-11-27)
- ✓ **Resolved:** one connector per destination, J1–J9 (Chris approved, 2026-11-27; J9 box-air NTC later cut, pcb B31 30 Nov: J1–J8 on the production board); every branch has its own GND.
- The G6S precharge relay is gone (two P-FETs), so the board no longer has a relay coil for precharge. **H3 still carries the charger-relay coil.**
- **NTS-400P CN50** is a UART (GND/RX/TX, CHYAO SHIUNN JS-2001). The inverter could report its status to the ESP32 over it. Not in scope; noted as an option ⚠️ (protocol not published in the datasheet).

## 5. Traps
| # | Trap | Rule |
|---|---|---|
| T1 | Purchased parts with flying leads (GV14 38 cm, fan) can't be "harnessed" without the part | The vendor procures or receives the part and terminates its leads at full length; no cutting at home (W1, R7) |
| T2 | v16's "GV14 leads cut and crimped" (signal-wiring §2) means cutting a purchased part's leads | Terminate at full length, or have the vendor cut. Never DIY |
| T3 | Loombotic's verified catalog is Molex/Amphenol-heavy: JST XH/VH, PP45 and FASTONs are custom lines | Prefer Micro-Fit/Mini-Fit on our side; accept custom lines for fixed device-side connectors |
| T4 | The NPB-450's DF11 CAN connector disappeared with the NPB-360 | No charger signal harness. Charger stop = relay; AC sense = H5 |
| T5 | H5 tapped relay pin 30 with no fuse, but pin 30 is pack + through 87 whenever the relay is closed (found 2026-11-29) | Any tap on a node that can become pack copper counts as a pack tap (W3): fuse it at the source |
| T6 | J3 (B+, LOAD+, GND, CHASSIS), J5 (LED) and J6 (relay + AC_SENSE) were identical Mini-Fit 2×2s. J6's harness reaches J3 in the pack (124 of 140 mm), and in J3 it puts AC_SENSE (pack + via pin 30) on node-A GND: a pack short through 22 AWG (pcb review 2026-11-29) | Headers that carry or can receive a source get a unique pin count; routing only separates low-risk pairs. Fixed by pcb 2026-11-29: J6 is a 2×3 (Chris's rule is one connector per destination, so no J6+J7 merge). The 2×1 group (J4, J7–J9) stays silk + harness labels: worst swap puts B+ across a button/NTC/CN301 lead when the GV14 FETs turn on (cleared by the 5 A ATM; CN301 levels unpublished ⚠️ bench) |
| T-fan (24 Dec) | The rear chassis ring pointed at the middle. With its real 18.5 mm sleeve it stood 10 mm inside the fan's way down with deck 2; the finished position was clear, so only the assembly sweep saw it | After any ring or sleeve length change, run the assembly sweep, not only the interference check |
| T-sweep (24 Dec) | Cables drawn by sweeping a circle along a spline came out torn (open meshes, 109,000 triangles); one boolean on A1 took minutes and OCC read 0.00 mm between solids 17 mm apart | `spline_tube` lofts through circles square to the path and checks each cable: valid, closed, at most 0.25 mm too thick |

## 6. Sources
- Loombotic home page and harness editor catalog, read 2026-11-27 ✓
- NextPCB cable-assembly quote page; PCBWay quote page (web search, 2026-11-27) ⚠️ not opened in the browser
- NTS-400P-SPEC 2026-03-26 p.6–7: TB1, CN500, CN301, CN100, CN50 pinouts and mates ✓
- Sensata GV14 datasheet: coil termination A = flying leads 38 cm, red X1+ / black X2− ✓
- TE F4 relay datasheet (Rev 0217) ✓; NPB-360-SPEC (TB terminal DT-66-B11W-02, 40 A) ✓
- Tesla J1 pinout: tesla-shunt.md §3 (Mini-Fit type unconfirmed) ⚠️

## 7. Open items
- ✓ **PE leads under 3 × OD (found by the review-pebond5 bend gate, 2026-12-04): closed 2026-12-04.** All five re-routed as dressed routes ≥ 3.1 × OD (3.11–3.27) with the lid loops modelled; cuts unchanged; the gate now FAILS every PE lead (§3 "Bend radius, every PE lead"). Review-pebond6 MINOR 3: measured to the inside of the bend these are 2.61–2.94 × OD; the gate is now inside-radius with a 2.5 × OD floor for static PE leads (team lead, 2026-12-04; same section). ⚠️ Open for pcb's drawing: inlet PE lead exit direction at the lug (+x, 36° up) and the H201 ring tongue (−x).
- ✓ tower17 routed every harness (2026-11-27). Next: regenerate the vendor drawings with the CAD lengths, then re-quote.
- ✓ Cable ties modelled (`cad/ties17.py`, 20): 3 loops through deck-2 hole pairs, the rest bundle ties. Single leads (H2b, H5, PE) carry none.
- Chris: the existing shunt harness, its far-end connector and length (H1).
- Chris: vendor. Loombotic ≈ $2,245 vs NextPCB ≈ $495 (estimate, or $0 if NextPCB sponsors) vs PCBWay (unquoted).
- **H7 antenna is on the lid** (Chris, 24 Dec, MB-53; in the CAD since 24 Dec): jack at (x 56, y −47). Route 285 mm from the U.FL: over the board to a coil of 3.1 turns, R 9 mm, hanging straight under the jack; at least 2.3 mm to every part, 11 mm to the nearest pack+ metal (2151 stud). One cable tie (C5) holds the coil; it is snipped when the lid comes off. Conditions, agreed with pcb:
  - The coax shield is pack-. Tie the slack so no loop can reach pack+ metal (2151, contactor) or the hot fuse body, lid on or off. Coil R 7.5 mm or more.
  - Tie point on the board side near the ESP32, so a pull never reaches the U.FL (about 30 matings ⚠️). Tie to jack: long enough to lay the lid beside the pack or stand it on edge; if 300 mm is not enough, take the outer nut off and leave the jack on its cable.
  - Heat shrink over the jack's hex and ferrule tail, flange face left bare: a loose jack is bare pack- metal over pack+.
  - Coat stays round the hole (no masking): the two Keystone 7687 shoulders total 1.62 mm, the coated lid is 1.70 to 1.97, a bare one 1.60.
  - Free thread for the stub about 5.5 mm (was 4.2): check it seats before it bottoms (thread 5.8 deep by scale ⚠️).
  - After fitting: jack to lid must measure open-circuit.
- Lid parts chosen (2026-12-03, inlet changed to the Schurter 6100-3 screw-on in MB-23): Schurter 6100-3 inlet, Qualtek outlet (since MB-47 the 738W-X2/35 with solder lugs; was the 739W-X2/45 IDC), E-Switch PV1F240SS button; PE: four rings on the lid stud (C17, C15). NTC probe (TEWA TT02, picked 2026-12-15) dropped 2026-12-16: no J9 on the board, TH1301 senses box air. Antenna picked 2026-12-04 (MB-34): Linx ANT-2.4-LCW-RPS + CSI-RGFB-300-UFFR on the rear plate.
- ⚠️ Confirm: Tesla J1 housing, relay coil tab size, fan lead wires and length, NPB-360 TB wire range for 10 AWG.

## LED / J6 / J3 mis-mate rule (pcb review 3, 2026-12-01)
- **Layout A (2026-12-01): the LED plug (2×2, J205) sits 1.3 mm from the power header (2×3, J203, unfused B+).** The old argument (distance, 240 mm lead) no longer holds: the 140 mm LED lead reaches J203 easily. Chris chose A knowing the mis-plug risk (PCB-15). Whether a 2×2 housing can seat in a 2×3 is still not decidable from the drawings; if it did, B+ would land on the LED 5 V pin (pixels destroyed) or put ≈ 11 mA into DATA. **Bring-up step 12 tests it unpowered before any power.**
- Until tested: orange LED wires and labels ("LED ONLY, 2 x 2, J5"), J6 (relay) yellow, J3 power red; plug and unplug only with the Z-strap off. Colour and label are the only protection now, not distance.


- 2026-12-03 (pcb DFM min-length check): ordered lengths re-cut so route + terminal datum offsets (27–40 mm ⚠️ several estimated) + 10 mm slack ≤ ordered minimum. "Model + 50" was not enough.
- **C04 GV14 coil (2026-12-03, Chris MB-18 "Contactor coil, you own that"):** no consignment. pcb C04 rev M: J4 Mini-Fit Jr 2-pin + 2 × 22 AWG, 130 +10/−0, joined to the GV14's own leads (cut to 175 mm) with **2 × TE Raychem CWT-9002 SolderSleeve** (heat gun, no iron; CWT-9001 if the GV14 leads are 24 AWG). Splice point ≈ 80 mm from J4 along w_h3_coil (≈ 141 mm from the GV14, see model path). Buy 4 sleeves (2 spare).
- ✓ Closed 24 Dec: no four-wire earth ring any more. The lid stud takes four PN18-8R-C rings; thread past the nut 2.48 mm worst case (`fasteners17.py`). History: rejected were Molex 19073-0132 (its insulation entry is too small for four 18 AWG wires) and TE 35605 (it could only be crimped over the live pack).

## Inverter leads: how much slack is really there (24 Dec, harness 1936)
- **The model's route starts at the back of the Powerpole housing** (x −111; mating face x −86), so housing face to ring hole = route + 25 mm housing + ring (24.1 mm PN10-56R-D, 22.3 mm PN10-8R-L).

| Wire | Cut | Slack at the cut length | At +10 mm |
|---|---|---|---|
| C13 lower | 340 mm | 19 mm | 29 mm |
| C13 upper | 280 mm | 20 mm | 30 mm |
| C14 lower | 170 mm | 26 mm | 36 mm |
| C14 upper | 290 mm | 25 mm | 35 mm |

- **Longest C13 lower: 350 mm as made, so 340 +10/-0 stays.** A bulge of 12 mm on its front loop takes up 16 mm and stays 2.9 mm from every part; a second one takes 26 mm more (point-sampled check on the route, not a full check run). More length would gather beside the double fuse block, whose fuses must lift out past these leads with 1.3 to 2.8 mm to spare, and that isn't checked for a longer wire.
- ⚠️ The housing's depth on the real inverter isn't measured: its rear face is a model position.
