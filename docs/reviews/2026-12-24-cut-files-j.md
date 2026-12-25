Verdict: RELEASABLE (0 BLOCKER, 0 MAJOR open, 1 MINOR open, in a document). Order `v17j_deck1` and `v17k_bus_pack_neg` (slot 8.6 × 9.8). MAJOR 1 is closed; see "Recheck" at the end. Everything between here and the recheck is the first pass, on the 10.0 slot.

# `bus_pack_neg` and `deck1`: independent mechanical review
24 Dec 2026, 22:35 Vancouver. DXFs of the working tree against git HEAD, and the STLs exported 22:26 to 22:30 that evening. The uploads `out/scs_upload_1224j/v17j_*` are identical to these files. All in mm. **23 judged: 22 PASS, 1 FAIL.** Three questions added later are answered under "Node A in numbers"; they change no verdict.

## MAJOR 1. The slot takes the shunt under the 3.0 worst-case gap to the wall, and the check doesn't see it
- **Where:** shunt corner (−149, −76.5, 256.2), pack −, to the strip-side wall (`body_half_A`). Nominal 8.90, passes the 7 rule.
- **Cause:** the node A bolt limits how far the shunt can turn about node B. `cad/worst_gaps17.py` line 44 still has the round hole's ±0.3 for `PNEG`/`BNA`, so its PASS is for the old part.
- **Its own model with the real play:**

| Hole at node A | Worst gap | Floor 3.0 | Play in y at node A (need ±0.9) |
|---|---|---|---|
| Ø8.6 | 3.80 | PASS | ±1.05 |
| 8.6 × 9.8 | 3.02 | PASS | ±1.65 |
| **8.6 × 10.0** | **2.89** | **FAIL by 0.11** | ±1.75 |

- **Effect:** small. It needs all play used up in one direction, and the build plan (11-assembly, "Pack copper to metal") measures this gap with a limit of 7. But the floor is the project's own rule.
- **Fix:** `NODE_A_SL = 0.6` in `cad/bay17.py`; export and upload again.
- **Check:** make line 44's `PNEG`/`BNA` joint ±0.3 in x and ±(0.3 + `NODE_A_SL`) in y, read from `bay17`. It must fail at 0.7 and pass at 0.6. I ran all pairs both ways: at 0.7 only this pair fails, at 0.6 none.
- **Same script:** `check()` skips pairs more than 1.0 above their nominal limit, so it returns "none" even at 0.7. `main()` (margin 8) does see it. Use 8 in both.

## MINOR 1. `cad/bom_v17.py` names the old upload
Line 69 says `v17f_deck1`; the `bus_pack_neg` line names no version. Someone could order the old shapes. Update both after the swap.

## What passed

| Check | Measured | Limit |
|---|---|---|
| **(a)** `bus_pack_neg`, changes | circle Ø8.6 out, slot 8.6 × 10.0 in, same centre; nothing else | |
| Slot direction | along y in the flat; both bend lines run along y, so also when folded: STL hole x 8.6, y 10.0 | y |
| `deck1`, changes | window edge y 10.0 to 11.0; nothing else | |
| DXF against STL | flange 0.05 mm², deck 0.18 mm² different | same part |
| **(b)** Copper: slot width | 8.6 | ≥ 1.02 |
| slot to edge | 5.5 | ≥ 0.97 |
| slot to bend line | 10.83 | ≥ 8.0 (half die) |
| G10: window to edge / nearest hole | 20.5 / 16.8 | ≥ 1.91 / 6.35 |
| deck 1, least web anywhere (− window to rear slot) | 1.92, unchanged | ≥ 1.91 to an edge |
| **(c)** Head on copper, flange Ø17.9 | 182 mm² (was 194) | |
| Pressure at 8 N·m (5.0 kN, K 0.2 assumed) | 27 to 29 MPa; 42 with the smallest bearing face (Ø15.8 ⚠️) and the bolt at the slot's end | copper yields at 276 |
| Head covers the slot, bolt at its end | rim all round, 1.9 at the narrowest | > 0 |
| Copper beside the slot | 39.7 mm², 4.41 A/mm² if it carried all 175 A (was 3.97) | see Notes |
| Head turning while the nut is tightened | grip 6.5 N·m at friction 0.2, without counting serrations; thread puts in about 3.9 | grip > thread |
| Joint slipping along the slot | holds about 1.0 kN; the 4.6 kg unit at 5 g pulls 0.23 kN | |
| **(d)** Parts on the removed strip | none; nearest above is the bay plate, 25 higher | none |
| Charger screws / bay standoff (86, −25) / deck-2 post (115, 74) to the window | 71 / 16.8 / 60.8 to hole edge | |
| Deck 1 section across the window | 120.5 of 158 wide, was 121.5: stress up 0.8 % | |
| M10 head to the window | 2.1 in y (was 1.1), 1.6 at the front in x | clear |
| **(e)** + to −, the joint's parts and the + bar with its block | more than 16 | ≥ 10 |
| Pack − to chassis | 8.38 (bar to end plate), 8.90 (shunt to wall) | ≥ 7 |
| Pack + to chassis | 7.64 (bar to deck-1 standoff), unchanged | ≥ 7 |

## Node A in numbers (added on request)
y travel of the bolt from the slot's centre: 0.3 in the round hole, 0.9 at 9.8, 1.0 at 10.0. The areas are at full travel, with the shunt's own 0.3 on top.

| | Ø8.6 | 8.6 × 9.8 | 8.6 × 10.0 |
|---|---|---|---|
| Bar on shunt, all that overlaps, mm² | 446 | 436 | 434 |
| of that, pressed by the bolt (30° spread from the nut-side ring, Ø11.8), mm² | 125 | 115 | 113 |
| pressure there, MPa | 40 | 43 | 44 |
| Bolt head on the bar, mm² (smallest bearing face ⚠️) | 194 (138) | 183 (128) | 182 (126) |
| Joint resistance, µΩ, if the round hole gives 10 (5 to 30) | 10 (5 to 30) | 11.2 (5.8 to 33) | 11.4 (5.9 to 34) |
| Heat at 175 A continuous, W | 0.31 (0.15 to 0.92) | 0.34 (0.18 to 1.01) | 0.35 (0.18 to 1.03) |
| Heat at 300 A, W | 0.90 (0.45 to 2.7) | 1.01 (0.52 to 3.0) | 1.03 (0.53 to 3.0) |
| **Least overlap past the slot's end:** head | 4.35 (3.3) | 3.15 (2.1) | **2.95 (1.9)** |
| nut side, spread through the shunt | 3.15 | 1.95 | **1.75** |

- **Contact resistance is a guess.** 10 µΩ, 5 to 30, is the project's own unmeasured value (`docs/power-train.md`). For scale: a [2012 test](https://doaj.org/article/718a948710a7402c843c46c3007867c2) (abstract only, overlap area not seen) got 16 to 11 µΩ from 6 to 30 MPa on 3 × 30 bars. The step from hole to slot is firmer: resistance goes as 1 / area (Copper Development Association Cu0171, read in a [copy](https://mypostinger.blogspot.com/2014/04)), plus at most 0.4 µΩ for the narrower copper. The same guide sees little gain above 30 MPa.
- **Heat is no concern:** the slot adds about 0.04 W at 175 A. A 30 s burst at 300 A puts in 31 J (at worst 91), 2 K (at worst 6) in the roughly 41 g of copper at the joint.
- **Under the nut nothing changes.** The nut presses its washer (Ø16), then the ring (Ø11.8, about 51 mm²), onto the shunt's round hole; none of them touches the slot. The shunt itself covers the slot everywhere.
- **Distance to + parts at the worst sideways travel, all play used up** (10.0 slot; the round hole gives the same within 0.2):

| From | To | Nominal | Worst |
|---|---|---|---|
| Shunt | nearest + part, the + rail | 39.0 | 36.2 |
| Pack − bar | nearest + part, an SB175 stud | 63.6 | 60.6 |
| Node A bolt | the + rail | 98.6 | 96.8 |
| Pack − bar / shunt | pack + bar | 158.0 / 156.2 | 148.9 / 149.4 |
| Pack − bar / shunt | in-bar | 210.3 / 191.5 | 204.9 / 187.6 |

The slot's edge lies inside the bar's outline, so it is never nearer than the bar. The only gap the slot spoils is the shunt to the wall (MAJOR 1).

## Notes
- **The slot adds no part.**
- **Current beside the slot:** most of it enters the shunt before the slot, on the riser side, so the real figure is well under 4.41 A/mm². At 9.8 it is 4.34. The stepped current run settles the temperature.

## Sources (read 24 Dec 2026)
SendCutSend's per-material data, as its [copper](https://sendcutsend.com/materials/copper/) and [G10](https://sendcutsend.com/materials/g10-fr4/) pages load it: copper .125 least hole .040 in, bridge .037, hole to edge .038, die .630, yield 40 ksi; G10 .250 least hole .070, bridge .250, hole to edge .075.

## Not verified
- Real bolt: bearing face and serrations (Ø15.8 is from memory of DIN 6921). A caliper settles it.
- Shunt: hole size and thickness ⚠️; measure the part.
- Deck 1 strength: section ratio only, no new FE.
- Assembly sweeps (full run still going) and the cart (not opened).

## Recheck of the 9.8 slot (24 Dec 2026, 22:46 Vancouver, same reviewer)
Measured from the DXFs. The STLs are still the 10.0 export; that changes none of the gaps below, because only the slot differs.

| Point | Measured | Result |
|---|---|---|
| `bus_pack_neg.dxf` against the 10.0 version | only the slot's two arcs and two sides moved, now 8.6 × 9.8, same centre; the other 23 DXFs are identical | PASS |
| `v17k_bus_pack_neg.dxf`, `v17j_deck1.dxf` against the repo's files | identical | PASS |
| Slot to edge / to bend line | 5.6 / 10.83 (limits 0.97 / 8.0) | PASS |
| `worst_gaps17.py`, shunt to wall, run by me | round 3.80, 9.8: 3.02, 10.0: 2.89; `check()` now fails 10.0 and passes 9.8 | PASS |
| the same, all pairs at 9.8 | none under its floor | PASS |
| `cad/bom_v17.py` | names both new uploads; its lines add up to 23 lines, 38 parts, USD 1,913.99 (cart not opened by me) | PASS |

- **Margin to the floor is only 0.02.** The build plan's look at this gap (at least 7) stays needed.
- **Flange at full travel (0.9):** yes, it still covers the slot, by at least 3.15, or 2.1 with the smallest bearing face ⚠️.
- **Slot's edge to the nearest + part:** 93.5 to the charger relay's tab 30, 90.6 at worst. To the pack + bar: 216.9, 210.5 at worst.
- **Slot's edge to the in-bar:** 256.3, 253.0 at worst.
- **Heat in the joint, checked:** 5 / 10 / 30 µΩ (a guess, `docs/power-train.md`) gives 0.15 / 0.31 / 0.92 W at 175 A and 0.45 / 0.90 / 2.7 W at 300 A.
- **What the slot adds:** about 0.04 W at 175 A and 0.11 W at 300 A, at 10 µΩ. The ops figures (0.03 and 0.09 W) are close enough, but the narrow copper is 40.3 mm² over 8.6 mm, not 39.9 over 9.8: the current crosses the slot's short side. That copper alone adds 0.01 and 0.03 W over the round hole; the rest is the smaller pressed area.

**MINOR 1, half closed:** `versions/v17-option-d/bom.md` is still the old print: `v17f_deck1`, and no version for `bus_pack_neg`. Regenerate it with `bom_v17.py`.

**Not verified:** the full check on this geometry (still running), the cart, and the real bolt and shunt as listed above.
