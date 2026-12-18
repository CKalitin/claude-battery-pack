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
| **NextPCB cable assembly** (nextpcb.com/cable-assembly-quote) | Online quote tool (estimated price) → sales review within 1 working day. **Live estimate 2026-11-27: $99 for a 300 mm Micro-Fit 2×4 ↔ 2×4, 22 AWG UL1007, the same at qty 1 and qty 5:** a per-design minimum. Service launched 2026-08-14; "Free assembly for 5 pcs" banner ⚠️ terms unread | JST, Molex, Hirose, IDC; MOQ 1 | China. Already our PCB sponsor; could ship with the front board, and may fold into the sponsorship (ask Zep) | **Alternative**, or first choice if Zep includes harnesses |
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

  Add the fan pigtail as a 5th small line, or buy a fan that already has an XH plug. That's **≈ 5 × $99 ≈ $500 at NextPCB** list (or $0 if Zep sponsors). Loombotic is unpriced until there's an account.

**Plan:**
- Order every harness below as one Loombotic order, or one NextPCB order if Zep covers it, after tower17 fixes the lengths.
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
- **Box-air NTC: no separate probe** (dropped 2026-12-16 (pcb): the production BMS board (PCBWay YD1870679) has headers J1–J8 only; Chris, 30 Nov (pcb B31): "Sensor on board taking over is good", so box air is sensed by the on-board TH1301 at the board's top edge, under the lid; firmware's thermostat reads TH1301). The TEWA TT02-10KC8-T105-1500 probe (picked 2026-12-15, cable C18 in pcb rev V) is dropped with J9. Losing options as recorded 2026-12-15 kept below for reference:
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
| **H5 AC-present sense** | Charger side of the relay (pin 30) → BMS | 1 × 18 AWG + piggyback FASTON ⚠️ | No fuse on the wire (Chris 2026-12-01): 100 kΩ on the board at J6-5; behind the 30 A MRBF only from the pack side, not from the charger | → J6-5 AC_SENSE; no return wire (ground via J3) | Model centreline **119 mm** (✓ W3) |
| **H6 Inverter fan** | Sunon MF40201VX-1000U-G99 leads → inverter CN100 | 2 or 3 × 26 AWG | **JST XHP-3 + SXH-001T** (1 +V, 2 −V, 3 PWM if the fan has a tach/PWM lead; the -G99 is 2-wire ⚠️) | fan red → CN100-1, black → CN100-2 | route 47 on the fan's own leads (length unread ⚠️) |
| H7 Antenna | ESP32-S3-WROOM-1U U.FL → **RP-SMA bulkhead jack in the rear plate** (MB-34, 2026-12-04), external antenna TE Linx ANT-2.4-LCW-RPS | coax 1.13 mm | **bought pigtail TE Linx CSI-RGFB-300-UFFR** (drawing CSI-RGFB-ccc-UFFR-p rev D: 300 ± 4.5 mm from the U.FL plug to the bulkhead hex; insertion loss 0.73 √f = 1.1 dB at 2.45 GHz) | jack at rear-plate grid node (y −54.47, z 273.44) in 2 Keystone 7687 nylon shoulder washers (coax shield = pack−; chassis floats) | route 285 + 15 rigid tail = 300 (harness17: off the U.FL toward −x, under the lid at y 14.5, over the H2b and button leads, S-loop down the rear −y column); bend R ≥ 5.9 mm (5.2 × OD) |
| — Sense flex | Flex PCB tail → J1 FPC | — | made with the flex (pcb lane) | — | — |

### DC power (105 ℃ fine-strand, tinned lugs, adhesive heat shrink)
| ID | From → to | Wire | Ends | Current / fuse | Length (route → order) |
|---|---|---|---|---|---|
| **P1a Charger + to relay** | NPB-360 TB V+ (−124, 38, 240) → relay pin 30 (−141, 59, 286) | 10 AWG red | TB: bootlace ferrule ⚠️ (DT-66 screw terminal) → 6.3 mm FASTON receptacle for 10–12 AWG ⚠️ | 20 A | 83 → **150** mm |
| **P1b Relay to fuse** | relay pin 87 (−141, 73, 286) → 2151 charger stud (45, −45, 282), straight ring (harness17 lugS, 154°) | 10 AWG red | FASTON → 5/16″ (M8) ring (2151 output stud is 5/16″, audit 2026-12-03) | 20 A; MRBF 30 A | 326 → **390** mm |
| **P2 Charger −** | NPB-360 TB V− (−124, 18, 240) → shunt node B (−80.5, −59, 256), 90° upturned lug | 10 AWG black | ferrule → M8 ring (node-B bolt M8 ✓) | 20 A | 129 → **190** mm |
| **P3 Inverter +** | NTS-400P TB1 (red 1327) (−111, −9, 290) → 2151 inverter stud (71, −45, 282), straight ring (lugS, 240°, 24 mm hole to wire) | 10 AWG red (max for 261G2) | **Anderson 1327 + 261G2-LPBK** → 5/16″ (M8) ring | 41 A at 400 W, 11 V; MRBF 50 A | 279 → **340** mm |
| **P4 Inverter −** | TB1 (black 1327G6) → node B | 10 AWG black | 1327G6 + 261G2-LPBK → M8 ring (node-B bolt M8 ✓) | 41 A | 90 → **150** mm |

**Ring shape at the M8 landings (2026-12-12, pcb asked; main-battery self-check, not a review):**
- **2151 studs (P1b = C11, P3 = C13): straight ring.** The CAD has always modelled a straight lug here (`harness17.py` `lugS`). pcb's pick: Panduit PN10-56R-D (12–10 AWG, 5/16″, hole 8.4, L 30.7, W 13.2, hole to sleeve end 24.1 mm; Panduit drawing A41186 rev 14). It sits inside the modelled envelope (ring Ø17, 24–30 mm hole to wire).
- **Node B (P2 = C12, P4 = C14): 90° upturned ring** (ring flat on the stud, tongue 17–17.5 mm, barrel turned up out of the ring plane, ≤ 24 mm tall; `lug90`).
  - Losing option, straight ring: swept 0–345° in 15° steps (PN10 body 30.7 mm, then a 10 AWG bend at R 17.4 = 3 × OD 5.8). Every angle collides:
    - 0–45°: SB175 housing or its − contact;
    - 60–150°: deck 2, only 17 mm above the bar;
    - 120–240°: the shunt PCB, 14 mm from the hole;
    - 210–345°: the wall.
  - Losing option, flag ring: same failure, because the wire still leaves horizontally.
  - Script `cad/checks/nodeb_straight_ring_sweep.py`: bounding boxes from the 11 Dec STLs, sleeve OD 8.4 assumed ⚠️.
  - **Candidate found: Klauke 41R8** (90° up-turned, M8, 10 AWG; pcb's search). Klauke's own STEP (2020-09-18) was placed in the full v17 build: P2 at 90°, P4 stacked at 47° (2 × 1.40 mm).
    - Result PASS: no interference; + copper 40.0 mm (rule ≥ 10); chassis 16.3 mm (rule ≥ 7). Script: `cad/checks/nodeb_klauke_41R8.py`.
    - P2 barrel to P4 tongue: 0.87 mm. Same − node, so touching is harmless.
    - **Adopted 2026-12-12** (pcb confirmed the MPN). `harness17.klauke41R8()` loads Klauke's STEP (`cad/makers/klauke_41R8.stp`); the node-B nut sits on a 2.8 mm stack.
    - P2 and P4 re-routed alone (`ROUTE_ONLY=w_p2,w_p4 wire_router.py`; every other spline unchanged). Route P2 167.1 → 176.1 mm, P4 164.3 → 171.4 mm; order lengths 225 / 230 are unchanged.
    - Tightest centre-line bend: P2 15.8 → 12.7 mm (2.2 × OD), P4 11.8 → 10.5 mm (1.8 × OD). That's tighter than before but not below P3 (8.3 mm, 1.4 × OD); DC leads have no bend gate ⚠️.
    - run_tower17: no interferences. clearance_v17: PASS (+ to − 10.9, chassis 7.3). assembly_v17: PASS. The rear-plate PE barrels RA2 and RB now carry DEFLECT entries for their own jumpers, as F2 already did.
    - ⚠️ Open (pcb): class 2 stranding against UL3321 fine strand; cULus file number; buy only from Cablectrix UK.
  - Fallback if the 41R8 falls through: move a landing rather than bend a bought terminal.

### Mains (UL 1015 / 105 ℃, 18 AWG, kept apart from LV, W5)
| ID | From → to | Ends | Pinout | Length (route + loop → order) |
|---|---|---|---|---|
| **A1 AC in** | Lid IEC C14 inlet (144, 0, 308) → NPB-360 C14 inlet (front, y 50) | Inlet side: Schurter 6162.0005 solder eyelets, leads stripped + tinned by the vendor, soldered and booted by Chris at lid assembly (C15 rev N+); charger side: **L-com ACPWRC-C13LR** right-angle C13 (field-term, screw terminals: the vendor terminates it) | L → L, N → N, PE → PE + PE jumper to chassis | 144 + 150 → **360** mm |
| **A2 AC out** | NTS-400P CN500 (front, +y, (110, 62, 293)) → C16 WAGO 221-412 pair at (118, 60, 312) (L, N; bottom entry face z 302.7; 17 Dec) → lid NEMA 5-15R (141, 49, 303) via its 65 mm IDC tails (pcb rev W) | CN500: **JST VHR-6N + SVH-21T-P1.1**; outlet: Qualtek 739W-X2/45 IDC, 14 AWG solid tails spliced to the stranded lead ⚠️ (outlet part TBD) | CN500-6 L → outlet brass (hot); CN500-4 N → outlet silver (neutral); CN500-1 FG → outlet ground → chassis; CN500-2, 3, 5 empty | 40 + 150 → **250** mm |
| **A3 PE bonds** | Inlet PE, outlet ground (carries inverter FG via A2) → PE splice = the M4 ring on the **front-plate FH-M4-12 PE stud** (y 75, z 324; D58, was the front +y top screw under D44), DIN 6796 M4 conical spring washer (McMaster 91477A141) + ISO 4035 M4 thin nut, zinc steel class 04 (McMaster 90695A035), 1.6 N·m (review-pebond5 M1: the spring washer keeps the clamp; history: a nyloc, a plain nut + tooth washer, then an all-metal lock nut with no elastic element); no star washer | M4 ring, one barrel, tails: inlet, outlet, charger PE, lid lead | — | see the PE bond leads table |

### PE bond leads (D58 as amended by review-pebond, 2026-12-04): 18 AWG green/yellow, 105 ℃, insulated rings both ends; home-built by Chris since 18 Dec (MB-44, C17 HOME BUILD)
Lengths from `cad/harness17_paths.json` (route of the modelled centre line); order = route + 50 mm service slack, rounded up to 10 (+150 mm loop on lid leads). Ring sizes are the stud thread: M3 ring = #4/#6 stud, M4 ring = #8 stud ⚠️ TE drawing (2-34108-2 family) not read.
| ID | Lead | From → to | Ends | Route mm | Order mm |
|---|---|---|---|---|---|
| A3 | `w_a3_pe_in` | inlet PE lug → PE splice, which is the barrel of ring `pe_ring_F1` (M4 ring) on the front-plate FH-M4-12 stud (y 75, z 324) | inlet: PE solder lug of the 6100-3 (vendor-soldered and booted); the lead leaves the lug toward +x and 36° up, toward the front plate (dressed route 2026-12-04: the old +y exit had 6 mm to the outlet body, where no 3 × OD turn fits) ⚠️ dressing note for pcb's cable drawing; splice: ring `pe_ring_F1` (M4 ring) = **TE 35605** (, yellow, 12–10 AWG, #8 / M4 stud, tongue 1.02 ± 0.05 mm (TE C-35605 rev F, read by pcb), [DigiKey 35605](https://www.digikey.ca/en/products/detail/te-connectivity-amp-connectors/35605/293063); 4 × 18 AWG = 3.3 mm² in the barrel, review-pebond2 MINOR 5), one barrel, three tails (`w_a3_pe_in`, `w_a3_pe_out`, `w_a1_pe`) + `w_a3_pe_lid` | 199 incl. loop | **250** |
| A3 | `w_a3_pe_out` | outlet ground (= inverter FG via A2) → PE splice (`pe_ring_F1`) | outlet: IDC ground; splice | 251 incl. loop | **310** |
| A3 | `w_a3_pe_lid` | PE splice → lid FH-M3-10 stud (167.5, 60) | splice; M3 ring on the lid stud, tongue toward −y | 170 incl. loop | **220** |
| A1 | `w_a1_pe` | charger C13 PE (A1 bundle breakout) → PE splice | in the A1 bundle; splice | 53 | **110** |
| H2b | `w_h2b_chassis` | BMS H201 (M3 ring, tongue toward −x since 2026-12-04, was −y) → rear plate −y S-M3-0 bond nut, first ring `pe_ring_RA1` (M3 ring), tongue toward −y (clear of the fan, review-pebond2) | M3 ring / M3 ring; 22 AWG green/yellow | 93 | **140** (was 130) |
| A3 | `w_pe_bf` | body B front wall S-M3-0 nut (x 132, z 304), ring `pe_ring_BF` (M3 ring) → front-plate FH-M4-12 stud, second ring `pe_ring_F2` (M4 ring) = **Panduit P18-8R-C, uninsulated** #8 ring (drawing A41263 rev 07: barrel end 14.0 ± 0.76 from the stud, barrel Ø3.56; no sleeve: PE potential inside the earthed shell; was the insulated PN18-8R-C, whose rigid sleeve ended 17.6 mm out over the light pipe), tongue down and **40° (35–45°)** toward −y (review-pebond3 M2, pebond4 M7); **modelled dressed route (review-pebond5 M2, MINOR 1):** 2.0 mm straight out of the barrel, then down the 4 mm gap between the NEMA outlet body and the LED board (x ≈ 163.5), under the outlet's footprint (z ≤ 298) and out to the body-B wall band, the slack as one wide loop down the wall (lowest z ≈ 271) up to the wall nut. Every bend ≥ 3 × OD (router ≈ 3.6 × OD; `bends17.py` PE gate FAILS a PE bond lead under 3 × OD); no 3 × OD turn fits above the outlet (best 2.1 × OD). Modelled 84 of the 93 mm usable, so ≤ 9 mm is undrawn. Install: bend radius ≥ 6 mm everywhere, never at the barrel mouth. **Cut 110** (was 100: the parked tether route over the body-B top tab left 0.8 mm, review-pebond4 follow-up) | M3 ring / M4 ring | 84 | **110** |
| A3 | `w_pe_la` | body A rear wall S-M3-0 nut (x −120, z 304), ring `pe_ring_AR` (M3 ring) → rear plate −y S-M3-0 nut, second ring `pe_ring_RA2` (M3 ring) | M3 ring / M3 ring | 66 | **120** |
| A3 | `w_pe_lb` | body B rear wall S-M3-0 nut (x −124, z 304), ring `pe_ring_BR` (M3 ring) → rear plate +y S-M3-0 nut, ring `pe_ring_RB` (M3 ring) | M3 ring / M3 ring | 69 | **120** |

- Torques at the rings: docs/torque.md (S-M3-0 0.4 N·m, FH-M4-12 1.6 N·m (DIN 6796 M4 + ISO 4035 thin nut), FH-M3-10 0.9 N·m total (DIN 6796 M3 + nyloc)).
- **Bend radius, every PE lead (PE bend gate, 2026-12-04):** all eight PE leads are modelled dressed routes, every bend ≥ 3.1 × OD on the routed centre line (design arcs R 9–10.5 / 6). **Since review-pebond6 MINOR 3 (2026-12-04) `bends17.py` measures the INSIDE of the bend** (centre-line R − OD/2, as IPC/WHMA-A-620 does ⚠️ table not read): `w_a3_pe_in` **2.61**, `w_a3_pe_out` **2.62**, `w_a1_pe` **2.69**, `w_h2b_chassis` **2.75**, `w_a3_pe_lid` **2.77**, `w_pe_bf` **2.94**, `w_pe_lb` 5.39, `w_pe_la` 7.01 × OD. Chris's 3 × OD rule (his post "It Must Be Beautiful", LESSONS.md 15; centre line) is met by every PE lead (3.11–3.44) and stays gated (D59); it is not met on the inside: each dressed route already sits at its single-radius limit (shortest run between two corners), and a per-corner radius search could not lift `w_h2b_chassis` past 2.90 within the time box. **The gate checks both: centre line ≥ 3 × OD (Chris) and inside ≥ 2.5 × OD (review floor for these static PE leads, team lead, 2026-12-04; D59): dressed once, never flexed; the install mandrels (≥ 9 mm A3 / A1, ≥ 6 mm H2b and bond jumpers) give 3.1 / 3.5 × OD inside. Common harness practice for static single wire is quoted as ≥ 2–3 × OD ⚠️ (A-620 is paywalled; not read). `cad/bends17.py` FAILS any PE lead under 2.5 × OD inside (positive controls: the 2336165 `w_pe_bf` and 69f08e1 `w_a3_pe_lid` routes, and a 2.9 × OD centre-line arc = 2.4 × inside, which a centre-line gate would pass). Routes (`cad/harness17.py`, `fillet`: straight runs and true arcs, kept as built by the router):
  - **Lid leads, 150 mm service loops in the model** (closed lid): from the splice down the front corridor (x 162–172, between the outlet / LED board and the front plate). `w_a3_pe_lid`: low leg (x 171, z 312) to y −17, one vertical U (R 10.5), high leg (z 333) back to the lid ring. `w_a3_pe_in` / `w_a3_pe_out`: out along x 167.5, a horizontal U each in the free zone y −20…−55 (z 327.5 / 322.5, R 9.75 / 10), back along x 163.3; the inlet lead then turns −x onto the inlet PE lug, the outlet lead drops at y 42 under the outlet (z 291) into its ground terminal. Slack over the old closed route: 159 / 152 / 151 mm (lid / in / out).
  - **Cuts unchanged:** model + 2 × 6 strip + 5 = 187 / 216 / 268 against the 220 / 250 / 310 cuts (A3); `w_a1_pe` 70 against 110; `w_h2b_chassis` 110 against 140. The spare length (33 / 34 / 42 / 40 / 30 mm) goes into the same loops, never into a tighter bend.
  - **Install rule:** form each bend over a ≥ 9 mm mandrel (6 mm for the 22 AWG H2b), never at a barrel mouth; lay the lid loops flat in their lanes (no ties: each lead has its own lane).
- ⚠️ Conductor size not checked against the upstream protective device or a named standard (review note 12).
<!-- /pe-bond-leads -->

**Not harnesses (no cable):** SB175 (busbar contacts bolted to the bay copper), all bay copper, the sense flex.

### Home build of the lid mains (MB-44, 18 Dec; pcb rev X, 5bedfe85)
Chris, 18 Dec: "crimping JSDs and minifits, I'm not going to do that … I'm completely fine with doing high voltage harnesses myself." Where the rows above say "vendor-soldered" or "vendor-built" for C15 and C17, Chris now does it; the vendor's 1500 V hipot is gone.
- **Who builds:** the vendor builds C02, C04, C06, C07, C08, C09 and C16 (C05 when the relay layout is set). Chris builds C03, C15 and C17 now, and C10–C14 later. C03 and C15 go to Chris by default; he hasn't named them.
- **C16 as shipped:** a JST VHR-6N lead, 270 mm, to three stripped ends: L and N 11 mm (for the WAGOs), FG 12.7 mm (for the JN418).
- **Outlet tails** (Qualtek 739W-X2/45 takes 14 AWG solid only): Alpha Wire 541401, L and N 65 mm, G 70 mm; Chris cuts them and presses them into the IDC slots.
- **L and N joints:** one WAGO 221-412 each (C16 lead with 14 AWG tail), strip 11 mm, side by side 0.8 mm apart at (118, 60, 312).
- **Earth joint:** one Panduit JN418-212-DN closed-end splice holds C16 FG, C17's outlet PE lead and the 14 AWG G tail.
- **Pull test:** 20 N on every crimp and solder joint Chris makes (inlet lugs, rings, the TE 35605 splice ring, the JN418).
- **Earth continuity:** inlet PE pin to the lid stud, both body walls, the rear plate, the front stud, the outlet ground and the charger C13 earth, < 0.1 Ω each, read as < 100 mV at 1 A from a bench supply.
- **Insulation test:** C13 unplugged from the charger and C16 unplugged from inverter CN500; L and N tied together against PE, 500 V DC, ≥ 100 MΩ (MEAN WELL's isolation figure, v14-design-notes.md). The devices stay unplugged: their input surge parts conduct near 500 V. ⚠️ Insulation tester not yet bought.
- **C13 length** is 340 mm in rev X (was 335): the PN10-56R-D's 24.1 mm from hole to sleeve end failed pcb's minimum-length check at 335.
- **Klauke 41R8** (C12, C14): no North American stockist or 10 AWG equivalent (18 Dec search; the 90° lugs stocked here are 8 AWG with barrels too big). Buy from Rapid Online UK, 10 pieces.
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

Regenerated 2026-11-30 for iteration 2 (D48, BMS rev B connectors). Order = model + 50 mm (+150 mm loop on lid leads), rounded up.

Regenerated 2026-11-30 for iteration 2 (D48, BMS rev B connectors). Order = model + 50 mm (+150 mm loop on lid leads), rounded up.

| ID | Run | Model mm | Order mm |
|---|---|---|---|
| P1a | charger TB V+ -> relay pin 30 | 149 | **210** |
| P1b | relay pin 87 -> 2151 charger stud | 269 | **335** |
| P2 | charger TB V- -> shunt node B | 167 | **225** |
| P3 | inverter TB1 (PP45 red) -> 2151 inverter stud | 268 | **335** |
| P4 | inverter TB1 (PP45 black) -> shunt node B | 160 | **230** |
| H1 | shunt module PCB (solder) -> J2 | 111 | **170** |
| H2 | B+: strap-top ring -> J3-2 (5 A fuse on the board) | 113 | **162 −0/+5 mating face to ring-hole centre** (pcb min-length check: route + terminal offsets + 10 slack = 160.6; W3 wire + 35.0 board copper = 174.7 at max ≤ 178) |
| H2 | LOAD+: 2151 inverter-stud ring -> J3-4 (2 A fuse on the board) | 71 | **120 −0/+5** (pcb min-length 115.6) |
| H2 | GND: node-A ring -> J3-6 | 284 | **340** |
| H2b | BMS plated hole H201 (M3 ring) -> rear −y S-M3-0 bond nut (M3 ring) | see PE bond leads | |
| H3 | GV14 flying leads (38 cm) -> J4 (GV14 lead 380 mm: not cut) | 221 | **275 of the GV14's own 380 mm** |
| H3 | J6 -> relay pin 86 | 104 | **160** |
| H3 | J6 -> relay pin 85 | 100 | **160** |
| H5 | J6-5 -> relay pin 30 piggyback (AC sense; 100 k on the board, behind the 30 A MRBF) | 119 | **175** (pcb min-length 172.6) |
| H3 | J7 -> inverter CN301 | 111 | **170** |
| H4 | lid button -> J8 | 103 + 150 | **310** |
| H4 | J5 -> LED board header | 103 | **150** (pcb min-length 148.2) |
| H6 | 80 mm fan -> inverter CN100 (fan's own leads, length unread ⚠️) | 59 | **110** |
| H7 | ESP32 U.FL -> rear-plate RP-SMA bulkhead | 285 | **300 mm bought pigtail (Linx CSI-RGFB-300-UFFR), not cut** |
| A1 | charger C13 -> lid C14 inlet | 150 + 150 | **350** |
| A2 | inverter CN500 -> C16 WAGO pair (lid outlet tails) | 65 (dressed loop, 17 Dec; the shortest path is about 30) + 150 | **270** (pcb rev W; was 255 to the outlet terminal) |
| A3 | PE leads and bond jumpers | see the PE bond leads table (§3) | |

P1b, P3 and GND run on the deck-2 shelf; ties every 50 mm. ties modelled (`cad/ties17.py`).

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
- Chris: vendor. Loombotic ≈ $2,245 vs NextPCB ≈ $495 (estimate, or $0 if Zep sponsors) vs PCBWay (unquoted).
- Lid parts chosen (2026-12-03, inlet changed to the Schurter 6100-3 screw-on in MB-23): Schurter 6100-3 inlet, Qualtek 739W-X2/45 outlet (IDC), E-Switch PV1F240SS button; PE: one splice by the lug (C17). NTC probe (TEWA TT02, picked 2026-12-15) dropped 2026-12-16: no J9 on the board, TH1301 senses box air. Antenna picked 2026-12-04 (MB-34): Linx ANT-2.4-LCW-RPS + CSI-RGFB-300-UFFR on the rear plate.
- ⚠️ Confirm: Tesla J1 housing, relay coil tab size, fan lead wires and length, NPB-360 TB wire range for 10 AWG.

## LED / J6 / J3 mis-mate rule (pcb review 3, 2026-12-01)
- **Layout A (2026-12-01): the LED plug (2×2, J205) sits 1.3 mm from the power header (2×3, J203, unfused B+).** The old argument (distance, 240 mm lead) no longer holds: the 140 mm LED lead reaches J203 easily. Chris chose A knowing the mis-plug risk (PCB-15). Whether a 2×2 housing can seat in a 2×3 is still not decidable from the drawings; if it did, B+ would land on the LED 5 V pin (pixels destroyed) or put ≈ 11 mA into DATA. **Bring-up step 12 tests it unpowered before any power.**
- Until tested: orange LED wires and labels ("LED ONLY, 2 x 2, J5"), J6 (relay) yellow, J3 power red; plug and unplug only with the Z-strap off. Colour and label are the only protection now, not distance.


- 2026-12-03 (pcb DFM min-length check): ordered lengths re-cut so route + terminal datum offsets (27–40 mm ⚠️ several estimated) + 10 mm slack ≤ ordered minimum. "Model + 50" was not enough.
- **C04 GV14 coil (2026-12-03, Chris MB-18 "Contactor coil, you own that"):** no consignment. pcb C04 rev M: J4 Mini-Fit Jr 2-pin + 2 × 22 AWG, 130 +10/−0, joined to the GV14's own leads (cut to 175 mm) with **2 × TE Raychem CWT-9002 SolderSleeve** (heat gun, no iron; CWT-9001 if the GV14 leads are 24 AWG). Splice point ≈ 80 mm from J4 along w_h3_coil (≈ 141 mm from the GV14, see model path). Buy 4 sleeves (2 spare).
- **PE splice ring (pcb rev S, 2026-12-04):** TE 35605 (M4, 5,180–13,100 CM, insulation up to 7.62 mm) replaces Molex 19073-0132: the Molex's ~6.4 mm insulation max won't take the 4 × 18 AWG bundle. ✓ Closed: TE 35605 tongue and width read from TE drawing C-35605 rev F (next bullet; RING_TS in the model); thread past the nut 2.38 mm worst case (review-pebond6).
- **TE 35605 read (pcb, TE drawing C-35605 rev F):** tongue 1.02 ± 0.05 (max 1.07; with SCS's .015″ stud raise and coat the old nyloc stack had 0.77 mm past it, so review-pebond3 M3 replaced the nyloc; review-pebond4 M1 replaced the plain nut that followed by an all-metal lock nut, and review-pebond5 M1 that by a DIN 6796 M4 spring washer under an ISO 4035 thin nut: 2.38 mm at h max and PEM L − 0.4); ring width 9.53 mm (≈ 5.6 mm to the body-B wall at 10.4 mm from the stud axis with the tongue pointing away); hole 4.34; overall length ≤ 29.77.
