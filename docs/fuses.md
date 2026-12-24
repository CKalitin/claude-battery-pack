# Fuses: why MRBF terminal fuses (main 250 A, branches 50 A / 30 A)

Written 2026-12-05 for Chris's question on MB-29 ("Why'd we choose those? small form factor? Is this answer recorded somewhere?"). Follows the exploration template in CLAUDE.md. Short answer: **partly size, mostly fault current.** MRBF is the smallest fuse that can break the pack's dead-short current at 14.6 V, and it bolts straight onto a stud.

## 1. Requirements

| # | Requirement | Source | ✓/⚠️ |
|---|---|---|---|
| R1 | Interrupt rating ≥ prospective short-circuit current, **about 7.0 kA at the SB175, 11.6 kA right behind the fuse; range 6.8–16 kA** (4S2P LF105, 24 Dec; the earlier 5.0–6.9 kA was the old 8S pack's) | review of 24 Dec from the bar geometry and the cells' 0.32 mΩ AC resistance; docs/cells.md | ✓ calc; ⚠️ loop resistance estimated |
| R2 | Main fuse as close to the cells as possible (unfused copper is an unprotected fault zone) | power-train.md P1 | ✓ |
| R3 | Main rating clears the continuous load, carries bursts without stress; fuse is for short circuits, firmware handles overload | v14-design-review C2, owner-requirements (burst is a firmware rating) | ✓ |
| R4 | Branches protect their own wire: inverter 50 A (two 10 AWG in parallel each way, 24 Dec), charger 30 A (10 AWG) | v14-design-review M1 / branch table | ✓ |
| R5 | Fits the power bay inside the cell top-face footprint; bolted to copper, busbars on top | owner rules (CLAUDE.md), D41 | ✓ |
| R6 | Catalog part, buyable retail, real datasheet; no vendor email needed | owner rule | ✓ |
| R7 | Replaceable from the top as a service disconnect | contactor-mounting.md §assembly ("MRBF last") | ✓ |

## 2. Candidates

| Fuse class | Interrupt rating | Size / mounting | Verdict |
|---|---|---|---|
| **MRBF terminal fuse** (Blue Sea / Eaton) | **10 kA at 14 VDC** (Eaton) | 27.8 × 23 × 16.3 mm ⚠️, stacks on an M8/M10 stud in a Blue Sea 5191 (single) or 2151 (dual) block | **Chosen**: 10 kA covers a short at the SB175 or beyond (about 7.0 kA). A short in the first bars behind the fuse (up to about 11.6 kA) is above its rating ⚠️, so that stretch is insulated: sleeved Z-strap, taped in-bar (README step 15). Smallest bolted option |
| Class T (Bussmann JJN, Littelfuse JLLN, Mersen A3T, OptiFuse F3T) | 20–50 kA at 160 VDC | 250 A size ≈ 70–78 mm long with bolted blades; needs a ≈ 70+ mm holder (OptiFuse BLT3-400 "considerably larger") | Rating ✓✓, **doesn't fit the 4S bay** (R5). Was the v14 choice |
| ANL | ≈ 1–6 kA (maker-dependent) ⚠️ | 81 mm stud centres | ✗ R1 |
| MEGA / AMI | ≈ 2–5 kA ⚠️ | 50 mm stud centres | ✗ R1 |
| MIDI / MIDA | 1–2 kA (OptiFuse family page) | 30 mm centres | ✗ R1 |
| Blade / ATO on a PCB | ≈ 1 kA | board-mounted | ✗ R1 for the main; v14 M1 used them for branches, superseded (copper branches) |
| Pyro fuse / pyro disconnect | high | needs a trigger circuit | **Not tried**: overkill and not retail for a 1 kWh pack |
| Breaker (e.g. Blue Sea 187/285 series) | ≈ 3–5 kA at 12 V ⚠️ | large | **Not tried in depth**: rating below R1 for the main; size |

## 3. Path taken

- **v14 (8S, 25.6 V nominal): Class T.** Review C2 computed 5–7 kA prospective and found MRBF quoted at "5 kA at 32 VDC" (Eaton figures via DIY Solar Forum): too low at 8S voltage. Class T (JJN-300, later JJN-500 for the 500 A DC output) chosen: 20 kA at 160 VDC.
- **v14 branches:** first ATO on the PCB (M1), then MRBF on the load bus (inverter 50 A, charger 30 A), since MRBF is rated 10 kA at 14 V and the branch side was argued at the lower voltage.
- **v15–v16 (4S2P, 12.8 V nominal, ≤ 14.6 V): MRBF main.** Dropping to 4S brought the pack voltage inside MRBF's 14 V rating. The "500 A DC out" was re-asked (power-train.md): at ≤ 215 A total, an MRBF 250 A main, 1/0 cable and one Anderson SB175 cover it, and the Class T + EV200 + risers stack went away.
- **C1 power module (v16):** main MRBF 250 in a Blue Sea 5191 on the + riser flange; 50 A and 30 A in a Blue Sea 2151 dual block on the load bar. Real block geometry modelled (contactor-mounting.md §11).
- **2026-11-30 sponsorship (OptiFuse):** no OptiFuse part drops in; their Class T F3T-250A + BLT3-400 and its block are both larger than the bay allows (fuse-optifuse.md). Kept MRBF, bought retail.
- **2026-12-04:** spares ordered (MB-29, Fisheries Supply #5220088).

## 4. Sources

| Value | Source | ✓/⚠️ |
|---|---|---|
| MRBF 10 kA at 14 VDC | Eaton MRBF product page (cited in fuse-optifuse.md) | ✓ |
| MRBF "5 kA at 32 VDC" (v14) | Eaton figures quoted on DIY Solar Forum | ⚠️ secondary; superseded by the 14 V figure for 4S |
| Prospective fault 5.0–6.9 kA (old 8S pack; superseded, see §7) | docs/cells.md (EVE spec, measured IR), v14-design-review C2 method | ✓ calc / ⚠️ loop R estimated |
| Class T F3T 50 kA at 160 VDC, sizes | OptiFuse F3T sheet Rev B 08/2024 | ✓ |
| MRBF body 27.8 × 23.0 × 16.3 mm | reseller drawings (12voltplanet, Solar4RVs) | ⚠️ |
| "Terminal Fuses must be used only with a Terminal Fuse Block" | Blue Sea resources/640 | ✓ |
| ANL / MEGA ratings | typical maker figures | ⚠️ not read per maker |

## 5. Traps found

- **T6:** an MRBF can't bridge two bars: its output is on top of the fuse, ≈ 27 mm above the copper. Rule: model the stack fuse with its block and the lug on top (contactor-mounting.md).
- **T7:** no bare MRBF on a stud (Blue Sea): always in a 5191 / 2151 block.
- **Interrupt ratings are voltage-specific.** The same MRBF is 10 kA at 14 V but much lower at 32 V. Rule: re-check every fuse's AIC whenever the series count changes.
- **The fuse is for shorts, not overload.** Sizing the main to the burst current (not below it) avoids nuisance stress; the firmware I²t limit handles overload.

## 6. Buy links (prices dated)

| Part | Where | Price |
|---|---|---|
| Blue Sea 5189 MRBF 250 A | [Fisheries Supply SKU 198566](https://www.fisheriessupply.com/blue-sea-systems-battery-terminal-fuses/5185) | USD 22.08 (2026-12-04) |
| Blue Sea 5177 MRBF 50 A | Fisheries Supply SKU 198554 | USD 22.08 (2026-12-04) |
| Blue Sea 5175 MRBF 30 A | Fisheries Supply SKU 198555 | USD 22.08 (2026-12-04) |
| Blue Sea 5191 block | Defender | USD 31.99 (2026-11-25) |
| Blue Sea 2151 dual block | Defender | USD 46.99 (2026-11-24) |

Why Fisheries Supply: MRBF is a marine part (Blue Sea Systems, boat battery banks); Fisheries is a Seattle chandlery and Blue Sea dealer with all three sizes in stock at the lowest price found on 2026-11-25, shipping to Canada.

## 7. Open items

- ⚠️ Short-circuit current, estimated 24 Dec 2026 from 0.64 mΩ of cells at 13.6 V: about 7.4 kA at the SB175 (inside the 10 kA rating at 14 V) and about 11.9 kA right behind the main fuse (above it). The copper behind the fuse is therefore insulated, nuts included (v17 README step 15).
- ⚠️ Contactor survival for the MRBF clearing time at 7.4 kA (contactor-mounting.md E3): fuse I²t vs GV14 short-circuit carry, not yet closed.
- ⚠️ MRBF contact-face sizes and body dimensions from a maker drawing, not resellers.
