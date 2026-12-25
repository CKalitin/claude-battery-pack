# Power train: fuse, contactor, shunt, conductors, DC output

**Status 2026-11-24 (11:40):** v14 power train rejected. **Owner baselined 175 A DC out (SB175).** Owner prefers busbars to cables for assembly effort. Concept D in CAD as **v15** (`versions/v15-concept-d/`). ⚠️ marks unconfirmed values.

---

## 1. Requirements (first principles), each with its source

### Electrical function
| # | Requirement | Source |
|---|---|---|
| E1 | Carry 210 A continuous, 500 A for 30 s (DC out) | Review D2 ⚠️ cell burst rating unconfirmed (cells.md T4) |
| E2 | Every load and the charger pass through one fuse, one disconnect and one shunt | Protection + coulomb counting |
| E3 | Branch protection for the 6 AWG converter leads (inverter 50 A, charger 30 A) | Wire ampacity |
| E4 | Few series bolted joints (each ≈ 10–30 µΩ ⚠️, ≈ 2.5–7.5 W at 500 A) | Heat, failure points |
| E5 | Precharge before closing onto the inverter's input capacitors | Contactor contact life |

### Protection and failure
| # | Requirement | Source |
|---|---|---|
| P1 | Main fuse as close to the cell as possible: unfused copper is an unprotected fault zone | First principles |
| P2 | Fuse interrupt rating ≥ prospective short-circuit current (about 7.0 kA at the SB175, 11.6 kA right behind the fuse; docs/fuses.md R1, 24 Dec) | Review C2 |
| P3 | Disconnect opens on loss of control power (fail-safe) and on BQ76952 fault independent of firmware | Review M4 |
| P4 | Disconnect hold power small vs. pack self-discharge | EV200 1.66 W = 40 Wh/day = 1.5 %/day |
| P5 | A service disconnect: one part removed = output dead. Install it last, remove it first | Assembly safety |

### Clearance and shorts
| # | Requirement | Source |
|---|---|---|
| C1 | Separate + and − by distance, not by insulation. Plastic is a second barrier, never the first | Owner, 2026-11-24 |
| C2 | No pack conductor passes through a closed hole in chassis metal | Owner (v14 tray slots) |
| C3 | Nothing at pack potential mounts to chassis metal; pack floats (IMD sees the first fault) | N §2 |
| C4 | No single chassis part can touch both + and − copper (that turns two faults into one) | v14 trap T1 |
| C5 | Clearance > the tolerance stack, with margin. 1 mm is less than the stack of 7 cell thicknesses + spacers + bends | v14 trap T2 |
| C6 | Exposed + and − farther apart than a dropped tool can bridge, or shrouded | Assembly safety |

Note on arcing: at ≤ 14.6 V a 1 mm air gap cannot break down (Paschen minimum ≈ 330 V in air). The v14 risk is **mechanical contact** (tolerance, vibration, a burr, chipped powder coat), giving a bolted short of ≈ 6 kA. Arcing matters only when a high current is interrupted.

### Assembly and service
| # | Requirement | Source |
|---|---|---|
| A1 | Top-down assembly: every part drops in vertically, nothing is threaded through a hole | Owner |
| A2 | Every bolt reachable from above with a straight socket after the parts around it are in | Owner |
| A3 | Rigid copper only between points on the same rigid body. Between bodies (module ↔ deck ↔ lid): flexible cable | Over-constraint |
| A4 | Lid removable without unbolting the power path (service loop) | Service |
| A5 | Supplier-made parts only: SendCutSend copper/G10, catalog fuses/contactors, cables crimped to length by a vendor | Owner |
| A6 | Torque on output studs reacted by a plate, never by the M4 cell poles (2 N·m) | Cell terminal strength |

### Measurement and controls
| # | Requirement | Source |
|---|---|---|
| M1 | Tesla shunt in pack−, all load current through it, board ground at node A | tesla-shunt.md, D3 |
| M2 | Short signal harnesses; board gets coil, precharge, shunt SPI, fuse/contactor NTC | — |

## 2. Requirements questioned

| Requirement | What it costs | Question for the owner |
|---|---|---|
| **500 A DC out** (D2) | Class T fuse, EV200, COP-250 risers, M10 studs, boots, G10 plates. Rests on a reseller "3C / 30 s" figure ⚠️ | What actually draws 500 A? (jump-start?) At ≤ 215 A total: MRBF main fuse (10 kA at 14 V), 1/0 cable, Anderson SB175 |
| **DC studs on the lid** | Copper must climb past both converter decks | Keep, or accept a connector? |
| **EV200** | 1.66 W hold (1.5 %/day), needs precharge | Blue Sea ML-RBS 7713: 13 mA when on (0.17 W), auto-release (fail-open), manual LOCKED-OFF knob = service disconnect; but 0.94 kg vs 0.43 kg ⚠️ size |
| **Cell count / config** | — | No change. The lever is current, not cells; 8S1P would halve it but D1 fixed 12 V |

## 3. Candidates

| | v14 (rejected) | A: one bay on the module | B: two bays, poles apart | C: B, downsized to 175 A |
|---|---|---|---|---|
| Idea | Both poles converge in the front bay on tray 1 | Same bay, but mounted to the module on G10; − returns as a cable | Rear bay holds only − (shunt), front bay only + (fuse, contactor); converters in the middle | B with MRBF main fuse and one Anderson SB175 |
| + to − separation | 10 mm (risers), through one Al tray | ≈ 75 mm | **≈ 290 mm** | in one shrouded connector |
| Pass-throughs of chassis metal | 2 tray + 2 lid | 0 | 0 | 0 |
| Module ↔ lid link | Rigid COP-250 | Cable | Cable | Cable |
| Series joints after the cells | 8 | 7 | 6 | 6 |
| Cost | — | Long − cable along the cells | Charger moves ≈ 44 mm forward; rear service bay shrinks ⚠️ check converter connector ends | Gives up the 500 A spec |

## 4. Traps found in v14
| # | Trap | Rule now |
|---|---|---|
| T1 | Both risers in slots of the same Al tray, 10 mm apart, 1 mm clearance: one tray shift = + to − short through the tray | C2, C4 |
| T2 | 1 mm clearance set below the tolerance stack | C5 |
| T3 | Z-strap flanges wider than the slots; the cell screws under the tray can't be reached after the tray is in → unassemblable. The interference check passed because touching-with-1-mm is not an interference | A1, A2. Add an assembly-sequence check and a min-clearance check between opposite potentials and chassis |
| T4 | pack− dragged 300 mm to sit next to pack+, 10 mm from busbar B, 7 mm under an Al tray with only Mylar | C1, C3 |
| T5 | Rigid risers from a tray-mounted contactor through the lid: over-constrained | A3 |
| T6 | Root cause: the original "one PCB for all contactors and shunt" requirement fixed the location; deleting it didn't move the parts | Re-derive layout when a requirement is deleted |

## 5. Sources
- TE EV200 datasheet (catalog 5-1773450-5): 0.13 A hold at 12 V, 1.7 W, M8 studs ✓
- Blue Sea 7713 product page: 500 A continuous, 13 mA on, auto-release, 0.94 kg, 3/8" studs ✓
- Blue Sea / Eaton MRBF: 30–300 A, 10 kA at 14 VDC ✓; must use a terminal fuse block, ring ≥ 3/8" ✓
- Anderson SB175: 175 A, wire up to 1/0 ✓; panel/flange mounting part ⚠️ not yet found
- Cable heating, adiabatic, 500 A for 30 s: 2/0 (67.4 mm²) ΔT = 8.2 K; 1/0 (53.5 mm²) 13.1 K

## 6. Open items
- Owner decisions: 500 A or not; A/B/C; EV200 vs ML-RBS.
- ⚠️ Converter connector ends (B moves the charger forward).
- ⚠️ ML-RBS outline drawing; Anderson SB175 panel mount.
- Add coded checks to `run_tower14.py`: min clearance between opposite-potential copper and to chassis; assembly order.

## 7. Update 2026-11-24: 175 A baselined → Concept D

### Owner inputs
- DC out **175 A** (Anderson SB175). 500 A dropped.
- **Busbars preferred over cables** (assembly effort).
- The control PCB must have a defined zone (v14 left it floating in the middle of the power copper).
- Converter cable runs must be supported.

### Why D replaces B
- The SB175 brings + and − together at one shrouded connector anyway, so B's 290 mm pole separation buys little.
- B needed 3 long cables: SB175 −, inverter −, charger −. D needs one long rigid − bar, with both ends on the module.

### Concept D
| Item | D |
|---|---|
| Decks | Tray 1 → G10 .187, ends at the charger (x ≈ 50). The front bay floor is a G10 power deck on the module. No metal plate over any pack copper. |
| − path | P1 collector → COP-187 bar, 20 mm wide, along the −y cell-top edge (y −60…−80: 14 mm to busbar B, 13 mm to the wall) → rises in the bay → shunt node A; node B → − bus → SB175 − contact + converter − stud |
| + path | P4 collector extended to a tab at the front end (x 147–152), rising at the bay centre → MRBF 250 A (5191 block) → contactor line stud; load stud → + bus → SB175 + contact + dual MRBF 2151 (inverter 50 A, charger 30 A) |
| Polarity zoning | Bay −y half = − (shunt, − bus); +y half = + (contactor, MRBFs). ≥ 25 mm between opposite potentials everywhere ⚠️ verify in CAD |
| Output | SB175 mounted on a G10 bracket on the power deck with Anderson 924 bracket kit; busbar contacts bolted to the + and − buses; the face pokes through a lid opening. **No cables in the main path. Lid carries no power copper.** |
| Control PCB | Vertical, on the −y body wall beside the charger: x −150…+45, z 230–312 (≈ 195 × 82 mm, 3.3× v14's 68 × 72 mm). ≥ 20 mm above the − bar; + hardware ≥ 100 mm away. Short runs: flex tail (−y taps), shunt SPI, charger CAN and inverter remote (DC ends face front), fan (rear), LED board and antenna (front). ⚠️ mounting: PEM standoffs in the body wall vs a G10 bracket, depends on body assembly order |
| Converters | **Both DC ends face the front bay** (checked: the NPB-450 and NTS-400P each have DC and AC on opposite ends). Leads ≤ 150 mm, tied through slots cut in the G10 decks (no added parts). Inverter: Anderson Powerpole PP45 (1327/1327G6, PP15-45 housings; corrected 2026-11-24, was mislabelled PP75) on the unit, so it unplugs. Charger: screw terminal block. AC ends face the rear: charger IEC C14 inlet + fan; inverter CN500 |
| Joints after the cells | 7 |

### MEAN WELL connector check (datasheet photos, 2026-11-24)
| Unit | DC end | Other end | Source |
|---|---|---|---|
| NPB-450-12 | "DC output side": screw terminal block V+/V−, DIP switch, LEDs, DF11-14 signal connector | "AC input side": IEC 320-C14 inlet, on/off switch, fan | MEAN WELL NPB-450-SPEC (2023) p.1 photos ✓ |
| NTS-400P-112 | "DC input side": TB1 Anderson 1327 (red) / 1327G6 (black), contact 261G2-LPBK; CN301 remote on/off | "AC output side": CN500 JST B6P-VH, DIP switch, CN50 TX/RX | NTS-400P-SPEC (2026-03-26) p.1 photos ✓ |

### Main fuse: Class T vs MRBF (prices checked 2026-11-24, USD)
| | Class T (JJN / JLLN) | MRBF + 5191 block |
|---|---|---|
| Price at 200–250 A | JLLN-200 $40 (Zoro), JJN-200 $88–145 | fuse ≈ $22 + block ≈ $27–32 |
| Price at 500 A | JJN-500 $185 (Zoro) to $445 | not available (max 300 A) |
| Interrupt rating | 20 kA at 160 VDC | 10 kA at 14 VDC (5 kA at 32 V) vs about 7.0 kA at the SB175 (1.4×); right behind the fuse about 11.6 kA, above the rating, so that stretch is insulated (docs/fuses.md) ⚠️ pack max 14.6 V is just above the 14 V rating point |
| Current limiting | Yes: clears in under ½ cycle, low let-through I²t (protects contactor contacts from welding) | Not marketed as current-limiting ⚠️ |
| Mounting | Bolted blades: needs 2 bars + 2 joints | Stacks on a 3/8" stud; ring ≥ 3/8"; must use the terminal block |
| Size | JJN-200: 0.88" × 2.44" | ≈ 25 × 25 × 13 mm |
- **Choice for 175 A: MRBF 250 A.** Max discharge = 175 A out + ≈ 40 A inverter = 215 A. Cheaper by ~$15–120, one bar and one joint fewer, adequate AIC. What you give up is current limiting.

### Contactor on both poles?
No. Two-pole switching is for HV packs (> 60 V DC), where a stuck pole must not leave a lethal touch voltage. At ≤ 14.6 V the pack is SELV, and it floats, so opening + alone breaks every load loop. A second contactor would add a part, a coil, precharge logic and a failure mode, to protect against a single welded contact. That case is covered by the fuse plus the charger and inverter remote-off.

## 8. Control PCB placement: merged into the front LED PCB (proposed 2026-11-24)

| Option | Result |
|---|---|
| Vertical board on the −y wall (§7) | Works, but it's a separate PCB, needs mounting that depends on body assembly order, and needs a harness to the LED board and antenna |
| **Integrated into the front LED PCB** | **Recommended.** One PCB fewer, no LED harness, antenna already at the front light pipe. LED/air-hole side faces out; control components on the back |
| Mezzanine slotted onto the LED PCB | Rejected: the gap from the LED board's back face to the module front end plate is **8.0 mm** (`XL0` − end-plate face in `tower14.py`). A stacked board plus board-to-board connector needs ≈ 15–18 mm ⚠️, so the front plate would move forward ≈ 10 mm (dead length) |

- Board: 187 × 246 mm (±93.4 mm wide, z ≈ 36–282).
- Control zone on the back, z 40–190: in front of the aluminium module end plate, away from the bay copper (bay starts at z 218). That is ≈ 187 × 150 mm vs v14's 68 × 72 mm.
- Back-side height limit: 8.0 mm minus clearance → components ≤ 5 mm ⚠️. ESP32-S3-WROOM-1U is 3.2 mm thick ⚠️ (check the datasheet). Harness connectors must be low-profile right-angle at the board's top edge.
- Air holes: the checkerboard has Ø6 holes on a 7.78 mm pitch. Routing the BQ76952 + ESP32 cluster between them is impractical, so a solid zone of ≈ 60 × 80 mm loses ≈ 40 of ≈ 287 air holes (≈ −14 % inlet area) ⚠️. Re-run the cooling check (N §11).
- Board ground = pack−. Mounting holes into the end-plate standoffs are non-plated, with a ≥ 2 mm copper keep-out (floating pack, IMD).
- Harness lengths: flex tail over the end-plate top into an FPC connector on the back (≈ 40 mm); shunt SPI ≈ 80 mm; contactor coil ≈ 100 mm; converter CAN/remote ≈ 150 mm; fan (rear) ≈ 350 mm; lid button ≈ 150 mm.

## 9. v15 CAD (2026-11-24): what changed from the §7 concept
- **Contactor → Gigavac GX12** (225 A continuous, M10 studs, dual-coil economizer, $125 at Waytek ⚠️ outline not fetched). The EV200 (81 × 66) left no room for the SB175 and both fuses. The M10 studs also take Blue Sea MRBF blocks directly.
- **Shunt stands vertical**, bolted to the − riser tab with horizontal bolts. That lets the riser stand outside the tray outline, so the tray can be lowered after it (the v14 Z-flange trap).
- **+ tab flange sits in a tray notch open to the front edge**, for the same reason.
- **Control circuit on the front PCB's back, facing the bay** (owner, 2026-11-24), not facing the module end plate. The bay side has ≥ 18 mm depth, versus 8 mm in front of the end plate.
- Measured: + to − ≥ 13.7 mm; pack to chassis ≥ 7.4 mm; 0 pass-throughs (`clearance_v15.py`).

## Converter plug room: pack +42 mm at the rear (option A, 2026-11-24)

![DC ends](img/contactor/terms_dc_front.jpg)
![AC ends](img/contactor/terms_ac_rear.jpg)

**Problem.** C1 left too little room in front of the converters' DC ends:
- **Charger:** 3.2 mm to tray 1, the shunt and the plate.
- **Inverter:** 23.8 mm to the SB175 cheek.

The rear had 18 mm to the fan, which is too little for a right-angle C13 (~30 mm ⚠️).

**Requirements** (plug depth + cable bend, ⚠️ estimates):

| Lead | Room needed |
|---|---|
| Charger DC: 8 AWG into a screw terminal + bend | 27 mm |
| Inverter DC: PP45 plug (housing 24.6 mm) + 10 AWG bend | 42 mm |
| Charger AC: right-angle C13 | 30 mm |
| Inverter AC: CN500 VH plug + wires | 20 mm |

**Options:**
- **A. +40 mm, pass-throughs to the rear: chosen.**
- B. +30 mm at the front only: the rear C13 still doesn't fit, and the 300 mm AC run stays.
- C. No growth, pigtails pre-wired on the bench: the bend room is still needed right at the converter.
- D. Shorter converters: not searched.

**What changed (`tower15.py`):**
- `L_IN` 375 → 417 and `REAR_EXTRA` 10 → 52. The front plate and everything in the bay stay where they were.
- Converters at `XR + 58`: they move 27 mm toward the rear, relative to the cells.
- Gap from the converter rear ends to the fan: 33 mm.
- Room in front of the DC ends: charger 30.2 mm, inverter 50.8 mm.
- AC pass-throughs moved to the rear of the lid, in the 33 mm column between the fan and the converter rear ends:
  - NEMA 5-15 outlet at y −40;
  - IEC C14 inlet at y +45;
  - both clear of the CN500 plug, with clinch nuts along y so they stay off the inverter top.
- AC wiring is now about 60 mm, down from ~300.
- AC is at the rear and DC at the front.

**New parts:**
- `converter_terminals()` adds `term_*` markers (positions on each face ⚠️; the charger DC block is in the +y half per the v14 note) and `keepout_*` volumes.
- C1 treats the keep-outs as obstacles.
- The C1 + leads now end at the charger terminal block and the inverter PP45.

**Checks:**
- `run_tower15`: 0 interferences.
- `clearance_v15`: pack to chassis 7.4 mm.
- C1, all 3 variants: 0 interferences, keep-outs clear, + to − 10.5 mm, pack to chassis 7.3 mm, all fuses lift out.

**Open:**
- ⚠️ Exact terminal positions from the MEAN WELL mechanical drawings.
- ✓ PP45 mated length: 41.2 mm (resolved below).
- ⚠️ Right-angle C13 depth (pick a part).
- − leads for both converters not placed.
- Every shell part (body halves, lid, tray 1, G10 floor) gets longer: re-check the SendCutSend sheet limits ⚠️.
- Rear plate fan grid unchanged.
- The pack mass estimate rises slightly.

### Confirmations (2026-11-24, later)

**1. Terminal positions** (✓ drawing / ⚠️ inferred). Read from the MEAN WELL mechanical drawings. Chrome screenshots of the PDFs froze, so I parsed the vector text and outlines with pdf.js on meanwell.com.
- **NPB-450 (NPB-450-SPEC p.15, case 284A), DC end:**
  - The V+/V− screw terminal block sits just +y of centre: about +5 to +21 mm, at about mid-height.
  - The DF11-14 signal connector, DIP switch, Io adj. and status LED are at the −y end.
  - The AC end has the IEC C14 inlet with an ON/OFF switch.
  - ⚠️ Which terminal is V+ and which is V− isn't confirmed.
- **NTS-400P (NTS-400P-SPEC p.6, 2026-03-26), DC end:**
  - TB1 is a red + black pair at y about +25 to +41.
  - CN100 is at about y −3 and the CN301 remote at about y −20.
  - The AC end has CN500 (JST B6P-VH), the DIP switch and CN50.
  - ⚠️ Assumes the drawing's top view is seen from above. If it's the bottom view, mirror these in y.
- Model: `tower15.converter_terminals()`.

**2. The inverter connector is Powerpole PP45, not PP75.**
- Anderson part 1327 (red) / 1327G6 (black) belongs to the PP15-45 family: housing 7.9 × 7.9 × 24.6 mm, mated length 41.2 mm, wire #20 to #10 AWG (Anderson PP datasheet; drawing 1-9597S1).
- Consequences:
  - The inverter lead is **10 AWG max**: lug and cable changed. The 2151 fuse for it stays 50 A.
  - At 400 W / 12 V / 0.91 ≈ 37 A continuous, PP45 (45 A) is within rating. ⚠️ 10 s peak: 800 W ≈ 73 A.
  - Keep-out stays 42 mm: 24.6 mm plug + 10 AWG bend.

**3. Right-angle C13: L-com ACPWRC-C13LR** (rewireable, screw terminals, 14–18 AWG; Digi-Key).
- Its drawing's largest dimensions are 41.9, 37.9 and 35.6 mm. Labels didn't extract, so I assume the depth from the mating face is ≤ 35.6 mm ⚠️.
- Rear gap raised to **36 mm**: `L_IN` 417 → **420**, converters at `XR + 61`.
- Alternative: Quail 3514.024S, a snap-in C14 inlet to right-angle C13 jumper, which would replace the lid inlet with one part.

**4. SendCutSend limits** (sendcutsend.com/materials/processing-min-max, read in Chrome 2026-11-24): all ✓ with margin for the longer shell.

| Item | Limit | Ours |
|---|---|---|
| 5052 .063" bending: flat size | 30" × 44" | body half ≈ 434 mm long (17.1") × ~450 mm flat (~17.7") ⚠️ flat estimated |
| 5052 .063" bending: max bend length | 44" | 17.1" |
| 5052 .063" bending: effective bend radius | .035" | |
| 5052 .063" bending: min flange (after bend) | .303" | |
| Powder coat (5052) | 30" × 36" | fits |
| Copper .125" (Z-strap) | radius .050", min flange .368" flat / .471" (12.0 mm) bent | leg 30.5 mm ✓; foot 12.0 mm, exactly at the limit |

**5. − leads placed.**
- Two M8 carriage bolts through the shunt bar beyond node B: charger at (62, 1), inverter at (82, 1). Both converters' current goes through the shunt.
- 90° lugs: charger barrel toward −x, inverter barrel toward −y (offset 10 mm, 1 mm short of the sense board).
- Leads run to the converter DC terminals.
- Checks, all 3 variants: 0 interferences; + to − 10.5 mm; pack to chassis 7.3 mm; all fuses lift out.

**Still open:**
- ⚠️ V+/V− order on the charger terminal block.
- ⚠️ NTS drawing view orientation.
- ACPWRC-C13LR: 41.9 mm deep behind its flange (L-com drawing rev C, read 24 Dec 2026). It is pushed in before the deck-2 posts and stays in.
- ⚠️ Inverter − lug is 1 mm from the shunt board.

## 10. v16.1 updates (2026-11-25)
- **NTS-400P-112 ratings** (MEAN WELL NTS-400P-SPEC 2026-03-26): 400 W continuous, 460 W for 3 min, 600 W for 10 s, 800 W for 30 cycles; DC current 40 A typ; input 10–16.5 V; no internal fan: CN100 drives an optional 12 V 0.4 A PWM fan.
- **Derating:** forced air (10 CFM fan, 5 cm from the DC end) 100 % to 40 °C → 40 % at 70 °C; natural convection ≈ 60 % to ≈ 55 °C. The pack fan delivers 0.2–0.6× of that condition: see [cooling.md](cooling.md).
- **Inverter 10 AWG lead: resolved.** 33 CFR 183.425 table 5 / ABYC E-11, 105 °C, single conductor: 60 A at 30 °C, 51 A at 50 °C, vs 40 A = 1.28×. Peaks: 46 A for 3 min, 60 A for 10 s, 80 A for 0.5 s, all inside the 50 A MRBF's curve (Bussmann: >100 h at 100 %, ≤900 s at 135 %, ≤60 s at 200 %).
- **NPB-450-12:** 25 A max, 420 W max power, efficiency 92 % typ (MEAN WELL NPB-450-SPEC 2026-07-06) — the v14 assumption is confirmed.
- **Right-angle C13** (L-com ACPWRC-C13LR): $28.09 at L-com, 2026-11-25 (37 in stock); depth 41.9 mm behind the flange (drawing rev C, 24 Dec 2026).

## 9. Precharge resistor (2026-11-27)
**Path.** B+ tap (in-bar, after the main fuse) → 18 AWG lead, 2 A ATM fuse at the copper end → BMS board connector → PCB trace → precharge relay contact → resistor → PCB trace → board connector → 18 AWG lead, 2 A ATM fuse → LOAD+ tap (2151 inverter-fuse stud). **The precharge current does cross the PCB.** It is the only pack-sourced current that does: ≤ 1.5 A for ≈ 0.14 s, which a 1 mm trace carries easily. It is a deliberate exception to "no power current on the PCB".

**Sizing at 4S.** The v14-review numbers (2.9 A, 2.0 J) were for 8S.

| Case | Value |
|---|---|
| Normal: C ≤ 4.7 mF ⚠️ (inverter input, unpublished), V 14.6 V | I_peak = 1.46 A; resistor energy ½CV² = **0.50 J**; 3RC = 0.14 s to 95 % |
| Fault: load bus shorted, firmware 0.5 s timeout | 14.6² / 10 = 21.3 W for 0.5 s = **10.7 J** |

**Candidates.**

| Resistor | Size | Rating that matters | Verdict |
|---|---|---|---|
| **Vishay Draloric AC05, 10 Ω 5 %, cemented wirewound, axial (AC05000001009JAC00)** | Ø7.5 × 18 mm body, 1.9 g | 5 W at 40 ℃. Short-time overload **10 × P for 5 s** (50 W, 250 J ≫ 10.7 J); single-pulse capability at 10 Ω ≈ 3 J ⚠️ (read from the log chart; the axis label says Ws/Ω, the caption says Ws) ≥ 0.5 J | **✓ picked.** Through-hole on the BMS board, lying flat, ≈ 10 mm tall with lead lift, inside the 12 mm height claim. CAD 1.27 qty 1, 6,977 in stock (Newark via [Octopart](https://octopart.com/search?q=AC05000001009JAC00), 2026-11-27) |
| Vishay AC10, 10 W | Ø8 × 44 mm | 10 W | ✗ 2.4× longer for energy that isn't needed |
| Vishay AC03, 3 W | Ø4.8 × 13 mm | overload 30 W for 5 s | Would work on energy; the AC05 gives margin for repeated retries at the same price |
| Chassis-mount aluminium-housed, 10 W (e.g. Vishay RH-10, TE HSA10) | ≈ 30 × 28 × 15 mm + a heatsink plate | 10 W **on a heatsink** | ✗ sized for continuous power; precharge is a pulse. Adds a mounting point and two wires |

**Rules from this:**
- Firmware may retry precharge at most once per button press; a second failure latches a fault. This bounds the resistor's energy to 2 × 10.7 J.
- The charger relay closes only after the GV14 is closed (D39).

Source: Vishay Draloric "AC.. Series, Cemented Wirewound Resistors", doc 28730 rev 13-Jan-14 (pp. 1, 2, 6) ✓. Figures: `docs/img/precharge/`.

## Heat in the main fuse path over time (24 Dec 2026, model)

**Answer: the narrowed copper is fine. The fuse (about 8 W) and the contactor (about 13 W) make the heat, not the bars: the in-bar itself makes 0.4 W at 175 A.** Going from 18.7 to 15.5 mm costs under 1 K. Scripts: `cad/analysis/heat_path/`.

**How long each current can last.** The shunt reads the net pack current, so the inverter counts inside the 175 A. The firmware opens after 114 s at 215 A, 56 s at 250 A, 30 s at 300 A. Today it still caps at 157 A with no burst, because the charge state is passed as unknown.

Temperatures in °C at the end of a full discharge (71 min at 175 A). Bay air: 38 °C in a 25 °C room, 53 °C in a 40 °C room (8 K box rise and 5 K local ⚠️ assumed).

| Piece | 175 A, room 25 / 40 | then 300 A for 30 s, room 25 / 40 | 215 A steady, room 25 (firmware prevents it) | Limit |
|---|---|---|---|---|
| Fuse, top | 87 / 103 | 111 / 128 | 117 | none published ⚠️ |
| Strap, 15 mm | 87 / 103 | 107 / 124 | 115 | heat-shrink 125, so Kapton |
| In-bar, 15.5 mm | 86 / 102 | 92 / 108 | 110 | G10 glass transition 130 to 140 |
| GV14 stud A1 | 87 / 103 | 93 / 109 | 111 | 85 K rise, ours 49 K |
| 5191 block | 74 / 90 | 88 / 105 | 97 | none published ⚠️ |
| SB175 | 65 / 81 | 74 / 89 | 73 | 105 |
| Cells | 45 / 61 | 46 / 61 | 51 | EVE 65; firmware opens at 60 |

- 250 A for 56 s from hot: strap 104, in-bar 93. Fan failed, 175 A, 25 °C room: strap 108, in-bar 110.
- **Candidates for more copper, 175 A, room 25:** strap 18 mm wide 85 °C, strap doubled 83 °C, against 87 °C. Not worth the 2 mm gap across the fuse.
- **Fuse derating:** no Eaton or Blue Sea temperature curve found. Littelfuse's CF8, the same style, allows 0.8 × rating at 23 °C (200 A). Littelfuse's 250 A MEGA allows 175 A at 65 °C and 158 A at 85 °C. By those, 175 A is fine with the fan running and has no margin with it failed ⚠️.
- **Traps found:** a burst budget that resets when the contactor closes would let 300 A repeat with 5 s pauses, about 200 °C at the fuse (firmware). C02's red ring sits on the fuse's top nut, and its PVC wire is rated 105 °C (harness). 5-minute epoxy at the foot bolt is rated 93 °C; the hex pocket holds the head if it softens.
- **What moves the answer:** joint resistance (5 to 30 µΩ each, strap 84 to 98 °C), cooling on the air side (82 to 92), contactor resistance (0.13 to 0.4 mΩ, 81 to 91). All good to all bad: 70 to 113 °C.
- **To prove on the bench:** thermocouples on the strap's fuse end and on A1 during the 175 A run.
- Sources: [Blue Sea 5189 with its curve](https://www.bluesea.com/products/5189) ✓, [Littelfuse CF8](https://static.rapidonline.com/pdf/10-3178_v1.pdf) ✓, [Littelfuse MEGA 32 V](https://static6.arrow.com/aropdfconversion/4bf988a6de07e0fc52b65bd4ac67039124e3e126/littelfusedatasheet298mega32vr40.pdf), [GV14](https://assets.rs-online.com/v1678788940/Datasheets/4a0bae0e7fd498f7fa40bdf0da3a02c0.pdf), [5-minute epoxy](https://itwperformancepolymers.com/wp-content/uploads/5-Minute-Epoxy-TDS-v3-.pdf).

### Without airflow, and with repeated bursts (24 Dec 2026, asked by firmware)

**Without airflow 175 A is too much, and that is probably the normal case.** The fan hangs on the inverter's CN100. The inverter's manual (NTS/NTU, 5.1.2) says the fan stops in saving mode, and SW4 puts it in saving mode below 10 W. ⚠️ Not measured on this model; the bench check is build plan 8.3 step 13. Script: `nofan.py`. ⚠️ Box air 42 K over the room at 175 A, scaled with current squared, is an assumption.

| No airflow, end of a full discharge | Hottest joint, room 25 °C | Hottest joint, room 40 °C |
|---|---|---|
| 120 A | 68 °C | 83 °C |
| 140 A | 82 °C | 97 °C |
| 150 A | 89 °C | 105 °C |
| 157 A (today's firmware cap) | 95 °C | 111 °C |
| 175 A | 112 °C | 127 °C |

- With 30 °C rise instead of 42: 175 A gives 102 and 117 °C, 157 A gives 87 and 103 °C.
- **A flat limit that needs no fan: 140 A** (under 100 °C in a 40 °C room). A 300 A, 30 s burst from there peaks at 103 °C (room 25) and 120 °C (room 40) at the fuse.
- **Keeping the inverter awake** instead costs about 10 W all the time and leaves 120 V on the outlet. A fan sensor adds a part and doesn't cool anything.
- Decided by the temperature run (build plan 13.11), done with the inverter idle. Any new limit is Chris's decision: he asked for 175 A.

**Repeated bursts inside the firmware's budget are safe for the joints as far as the model goes** (`duty.py`, 30 min from hot, fan running). The budget keeps the rms current at 175 A.

| Pattern | Strap / fuse peak, room 25 °C | Room 40 °C |
|---|---|---|
| One burst, then 175 A | 108 / 111 °C | 125 / 128 °C |
| 300 A 30 s, 0 A 58 s, repeated | 108 / 112 °C | 125 / 129 °C |
| 300 A 30 s, 170 A until refilled (1,033 s) | 108 / 111 °C | 125 / 128 °C |
| 300 A 30 s, 174 A 58 s: more than the budget allows | 140 / 144 °C | 157 / 161 °C |

With every joint bad, the first repeated pattern reaches 141 / 147 °C in a 25 °C room. The fuse's own ageing under repeated 120 % pulses isn't covered: no maker data.

### How fast the burst's heat leaves, and the budget rule (24 Dec 2026, asked by firmware and ops)

**Keep today's rule: the budget changes by (I² − 175²) × time, up and down.** It holds the rms current at 175 A, so repeats can't pile up heat. A rule that recovers at the metal's own cooling rate would allow more, not less. Scripts: `recover.py`, `recover2.py`. Model, not measured.

A 300 A, 30 s burst adds 23 K at the fuse's top, 20 K at the strap and 39 K inside the fuse (room 25 °C; 1 to 2 K more at 40 °C). Seconds until only a part of that is left above the steady 175 A temperature, room 25 °C:

| Load after the burst | Fuse top: 50 / 25 / 10 % | Strap: 50 / 25 / 10 % |
|---|---|---|
| 0 A | 21 / 34 / 44 | 25 / 38 / 49 |
| 40 A | 22 / 35 / 46 | 26 / 40 / 51 |
| 100 A | 26 / 44 / 58 | 31 / 49 / 63 |
| 175 A | 67 / 170 / 420 | 84 / 195 / 542 |

The burst's own share, against the same load without a burst, fades about equally at every load. Fuse top: 41 s and 200 s, about half each (error 2 % of the rise). Strap: 95 s (92 %) and 680 s (13 %), error 3 %. One time constant is off by 6 %: 105 s fuse top, 135 s strap.

One hour of repeated bursts, fan running, room 40 °C:

| Budget rule and pattern | Starts after | Peak, fuse top / strap |
|---|---|---|
| Steady 175 A, no bursts | full discharge | 110 / 109 °C |
| Today's, 300 A 30 s and 0 A 58 s | full discharge (not possible: the pack is empty) | 132 / 128 °C |
| Today's, same | 30 min at 175 A | **128 / 124 °C** |
| Today's, 100 A between, at half budget | 30 min at 175 A | 122 / 118 °C |
| Today's plus a 300 s decay, 0 A between | 30 min at 175 A | 134 / 130 °C |
| Decay only, 60 s, a new burst as soon as a tenth of the budget is back | full discharge | 176 / 173 °C |

- **Accepted short peak: 130 °C at the fuse's top and the strap** ⚠️ ours. The lowest limit known beside them is the G10's glass transition, 130 °C. It fits the temperature run: 100 °C steady plus 24 K is 124 °C. The fuse and the 5191 plastic have no published limit (MB-59).
- It isn't met with bad joints (145 / 139 °C in a 25 °C room; the temperature run finds those), nor from a steady 175 A without airflow in a 40 °C room (about 145 °C).
- C02's ring sits on the fuse's top nut: its wire must be rated above 130 °C, not 105.

### 140 A with 30 s bursts to 157 A (24 Dec 2026, asked by firmware)

Proposed for the first pack release, not settled and not built: 140 A continuous, with at most 157 A for 30 s (ops, 24 Dec). Chris decides on MB-60, where a 40 A first-use limit is now the recommended option. Hottest joint, no airflow, one hour of repeats after a full discharge at 140 A (`cad/analysis/heat_path/cap157.py`, calculated):

| Load | Room 25 °C | Room 40 °C | Room 40 °C, bad joints |
|---|---|---|---|
| 140 A steady | 83 °C | 99 °C | 105 °C |
| one 157 A burst, 30 s | 82 °C | 98 °C | 104 °C |
| 157 A 30 s, then 140 A 300 s | 84 °C | 100 °C | 106 °C |
| 157 A non-stop | 97 °C | 112 °C | 120 °C |

- The single burst starts at the end of the discharge, not an hour later, so it reads 1 °C below steady.
- The bursts add 1 °C. **The budget must count against 140 A.** Counted against 175 A, 157 A never uses any budget and runs non-stop.

### Before any release allows 300 A bursts (24 Dec 2026, asked by ops)

Rule (ops): the budget's reference current is the approved continuous limit, not 175 A, and the peak stays under the 100 °C stop in a 40 °C room. Hottest metal part at the end of one 300 A, 30 s burst after a full discharge (`cad/analysis/heat_path/burst300.py`, calculated, nominal joints):

| Current before | 25 °C, fan | 25 °C, no airflow | 40 °C, fan | 40 °C, no airflow |
|---|---|---|---|---|
| 20 A | 56 °C | 56 °C | 72 °C | 72 °C |
| 100 A | 74 °C | 80 °C | 90 °C | 96 °C |
| 140 A | 91 °C | 103 °C | 107 °C | 120 °C |
| 175 A | 111 °C | 130 °C | 128 °C | 147 °C |
| Highest current that keeps the peak at 100 °C | 157 A | 135 A | 124 A | 107 A |

One hour of the fastest repeats a 140 A budget allows, after a full 140 A discharge (`hour140.py`), highest joint:

| Pattern | 25 °C, fan / no airflow | 40 °C, fan / no airflow | 40 °C, bad joints, fan / no airflow |
|---|---|---|---|
| 157 A 30 s, 0 A 8 s (first release) | 70 / 83 °C | 86 / 99 °C | 93 / 105 °C |
| 300 A 30 s, 0 A 108 s | 91 / 103 °C | 107 / 120 °C | 119 / 131 °C |

The peaks don't climb from one burst to the next, so the budget's refill rate is right at 140 A; the first peak decides.

**With a 140 A reference, a full 300 A, 30 s burst doesn't meet the rule at 40 °C.** A lower reference isn't the way out (firmware, 24 Dec): with 107 A against a 140 A cap, a steady 140 A would use up the budget in about 5 min, so 107 A would become the continuous limit. **Better: one constant, reference = cap, and a smaller burst.** Largest burst straight after a full 140 A discharge that stays at 100 °C (`burst_size.py`, calculated, nominal joints):

| Room | Air | 30 s burst up to | 300 A for up to |
|---|---|---|---|
| 25 °C | fan | 339 A (the main fuse and MB-21 end it at 300 A) | 44 s (MB-21: 30 s) |
| 25 °C | no airflow | 290 A | 26 s |
| 40 °C | fan | 271 A | 20 s |
| 40 °C | no airflow | **207 A** | **8 s** |

From rest, 300 A for 30 s passes everywhere (72 °C at most). 300 A for 30 s is Chris's choice (MB-21), so a change goes to Chris, with the temperature run's numbers.

### One limit that holds without airflow (24 Dec 2026, asked by ops)

**Recommended: 140 A continuous until the temperature run, then the highest step that passed, 175 A at most** (question to Chris: MB-60). Script: `limit.py`. Limits used: 100 °C on fuse top, strap, in-bar, GV14 stud and SB175, 85 °C on the 5191's plastic ⚠️ (all ours), 60 °C on a cell.

Highest continuous current without airflow, end of a full discharge:

| Joints | Room 25 °C | Room 40 °C |
|---|---|---|
| Expected (10 µΩ each, 5191 40 µΩ) | 162 A | **143 A** |
| Good (5 and 16 µΩ) | 166 A | 147 A |
| Bad (25 and 70 µΩ) | 153 A | 135 A |
| Everything at its bad end | 142 A | 125 A |

- The contactor's stud A1 reaches its limit first, with bad joints in a hot room the 5191.
- **300 A for 30 s from rest** (all at room temperature): fuse top 52 °C, strap 48 °C, 5191 41 °C in a 25 °C room; 68, 65, 57 °C in a 40 °C room. All fine, also with bad joints (76 °C at most). Straight after a long 140 A in a 40 °C room: 120, 116, 98 °C, under the 130 °C short peak on the metal, but no maker's number covers the 5191's plastic.
- **Every number rests on assumed joint resistances** (nothing measured), the contactor's 0.30 mΩ and the box air: 42 K over the room at 175 A. A hand check of the box air (about 25 W from the main path, 0.4 m² of wall, 7 W/m²K) gives 9 K average and maybe 20 K in the upper half, so 42 K is probably on the safe side. With 30 K: 172 and 153 A.
- **CN100, from MEAN WELL's papers:** the manual says "Fan stops at power saving mode" (5.1.2), which is any load under 10 W with SW4 on. The data sheet gives 12 V, 0.4 A and a speed signal on pin 3, nothing about when it runs. Nothing is stated for remote off, or a light load above 10 W. Our two-wire fan ignores pin 3. Bench check 8.3 step 13.
- **Inverter outside the pack:** nothing drives the fan at all, so the same limit applies there.

### The other rings (24 Dec 2026, asked by harness)

**Only C02's red ring and wire need a higher rating. The rest stay under 105 °C.** Script: `rings.py`; fuse resistances from Littelfuse's CF8 (50 A: 2.0 mΩ hot), the 30 A one assumed at 3 mΩ ⚠️. Nothing measured.

| Case, room 40 °C, expected / bad joints | 50 A stud: C13, C02 orange | 30 A stud: C11 | Node A: C02 black | Node B: C12, C14 |
|---|---|---|---|---|
| 175 A with 41 A of it in the inverter, fan on | 82 / 89 | 70 / 69 | 68 / 70 | 70 / 72 |
| Same, after 300 A for 30 s | 84 / 90 | 73 / 71 | 72 / 74 | 76 / 78 |
| 140 A, inverter idle, no airflow | 74 / 73 | 75 / 74 | 70 / 72 | 74 / 75 |
| 175 A, inverter idle, no airflow (only if MB-60 allows it) | 93 / 90 | 94 / 92 | 85 / 87 | 91 / 93 |
| Charging at 20 A, no airflow | 55 / 55 | 62 / 65 | 51 / 51 | 51 / 51 |

- Ring rating 105 °C (Panduit nylon). Smallest margin 11 K, and only at 175 A without airflow.
- C11's push-on end at the charger relay isn't in this model; it is watched by hand in the first charge (build plan 13.8).

### 175 A only above 20 % charge (24 Dec 2026, firmware 1846)

EVE's 30 s pulse table, as the firmware reads it, allows 1.5C at 20 % charge and 0 °C or warmer, but 0.75C (157 A for the pair) below 20 % or when the charge level is unknown. So 175 A runs from full to 20 %: 168 Ah, 58 min; then the limit falls to 157 A and the contactor opens. 40 to 150 A isn't affected. EVE's table for continuous current is below; the firmware doesn't use it yet.

The temperature run may therefore stop at about 25 % (54 min). Calculated hottest joint, no airflow (`run175.py`):

| Room | 30 min | 54 min | 58 min | 71 min (empty) | Warmest cell, 54 against 71 min |
|---|---|---|---|---|---|
| 25 °C | 108.0 °C | 110.8 °C | 111.0 °C | 111.7 °C | 44 against 49 °C |
| 40 °C | 123.8 °C | 126.6 °C | 126.8 °C | 127.5 °C | 59 against 64 °C |

At 175 A in a 40 °C room the cells themselves pass the board's 60 °C limit at about 20 % charge. With EVE's continuous table in the firmware (below) the limit there is 56.7 °C, reached after about 46 min with 36 % charge left. At 140 A it is 58.3 °C, reached only at about 2 %. In a 25 °C room neither is reached. All calculated, even with perfect joints.

**EVE's continuous discharge table,** in C per cell; the pair is 210 A at 1C. Source: PBRI-LF105-D06-01 **version D**, table 12, p. 21 ([copy](https://www.rcscomponents.kiev.ua/datasheets/PBRI-LF105-D06-01-2022-1.pdf), read 24 Dec). ⚠️ Rev E, the governing one, couldn't be opened again (its address now gives 404), so check it before the values go into firmware.

| Cell temperature | Charge 5 % | 10 % | 20 % | 30 % and more |
|---|---|---|---|---|
| −20 °C | 0.06 | 0.12 | 0.25 | 0.5 |
| 0 °C | 0.25 | 0.5 | 0.56 | 0.56 |
| 25 to 55 °C | 0.38 | 0.75 | 1 | 1 |
| 65 °C | 0 | 0 | 0 | 0 |

What that means for the pair, straight lines between EVE's points (ours):

| Current | Coldest cell at least | Warmest cell at most | Charge at least (25 °C) |
|---|---|---|---|
| 120 A | 1 °C | 59 °C | 7.6 % |
| 140 A | 6 °C | 58 °C | 8.9 % |
| 150 A | 9 °C | 57 °C | 9.6 % |
| 157 A | 11 °C | 57 °C | 10 % |
| 175 A | 16 °C | 56 °C | 13.4 % |

So a warm room and a charged pack allow 175 A continuous, but **a fixed 140 A limit is above EVE's table when the cells are colder than about 6 °C or almost empty.** The proposed 40 A first-use limit (0.19C) is inside it down to −20 °C at 20 % charge or more, and in a warm room down to about 2.5 %.

**How the firmware would use it** (agreed with firmware, 24 Dec, 1876; needs Chris's answer on MB-60): straight lines between EVE's points, coldest and warmest sensor; the charge part only down to the 5 % row (0.38C, 80 A), because a charge count that has drifted would otherwise cut small loads, and below that the cell voltage decides (2.90 V for 5 s), which departs from EVE's table; charge level unknown: temperature part only; the page shows the present limit and warns before it is reached.

### Up to 1 s without firmware watching the current (24 Dec 2026, asked by pcb)
If the ESP32 hangs, the contactor stays as it was until the watchdog acts: about 1.0 s for a hung loop, 0.3 s for blocked interrupts (firmware's figures, not measured). **Fine for the pack**, calculated and from datasheets, not tested:
- The 300 A, 30 s design burst puts in as much heat as about 1,640 A for 1 s. The Z-strap (47.6 mm²) warms by about 3 °C at 1,000 A and 7 °C at 1,600 A in 1 s.
- GV14 closed: about 25 s at 2,000 A (Sensata datasheet, 28 Apr 2022, p. 2). Its switching curve ends at 400 A, so opening above that is unproven ⚠️, after a hang as after a normal trip.
- SB175 contacts: no short-time rating found ⚠️.
- Precharge resistor: 21 J in 1 s against 250 J.
- Two conditions, sent to pcb for bench check 9 (limits there 1.0 s and 0.3 s, plus 10 % for the watchdog's own timing, which changes nothing here): contactor and charger relay stay open after a watchdog reset until the button is pressed; the hang is also tried during precharge.
