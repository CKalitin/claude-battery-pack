# Torque table (2026-12-01, first version)

Not assembled, nothing measured. **Max** is a maker's limit; **Use** is what to set on the wrench. Where there is no maker value, Use is a calculation and marked ⚠️.
Formula for calculated rows: T = K·F·d, K = 0.2 (dry ⚠️; plated or greased threads need less).

| Joint | Thread | Max | Use | Source / status |
|---|---|---|---|---|
| Cell terminal nuts on Docan's welded M6 studs (8 × 2; D56; replaced the M4 pole screws) | M6 nut (Docan supplies) | none published by Docan ⚠️ (asked once, not answered) | 8 N·m anti-torsion on the pole (EVE 105 Ah spec, search summary: other versions say 6; not a tightening value) | **1.5 N·m dry** (was 2.0; v14) | pass 10 [calc]: thread strip at 4.0 mm in soft aluminium ≈ 2.1–3.0 kN against 1.7–2.5 kN preload at 2.0 N·m, no grease; test one cell first. v14 design review; 4.0 mm engagement. ⚠️ EVE gives no tightening torque; confirm thread on the first cell |
| Tap screw (5) | M3 × 6 into the bar tap | – | **0.6 N·m, no threadlocker** | The thread carries the sense current, so locker would insulate it: use a serrated plated M3 or Nord-Lock, retorque at 24 h (pass 10 M5) ⚠️ pcb to agree |
| Module rods (4 × M6 A4-70) | M6 | proof 36 kN (4 rods) | **by stack length, not torque** (0.9 N·m would be the friction-only figure for 736 N) | the nyloc / all-metal nuts probably run at 1–3 N·m (from memory, ISO 2320 not read), so a 0.9 N·m click comes before preload: snug, measure, close to a stated length; greased rod, one nut type; re-torque after one cycle; assemble at 30–40 % SOC. The v14 doc says 0.74 N·m for M5: superseded |
| GV14 studs (A1, A2) | M8 × 1.25 | **10 N·m** (Sensata p.3) | **8 N·m** ⚠️ est. below max | G10 in the clamp: re-torque at 24 h and after the first hot run (contactor-mounting.md) |
| Blue Sea 5191 / 2151 terminal studs (fuse nuts, cable lugs) | "M8 (5/16\")" per Blue Sea; thread pitch unconfirmed (likely 5/16-18 UNC ⚠️): **use the nuts supplied with the blocks**, rings 5/16"/M8 | **8.47 N·m (75 in-lb)** (bluesea.com product pages) | **7.5 N·m** | Blue Sea gives one maximum, no separate figure for the mounting nut |
| 5191 / 2151 mounting (M10 flange bolt / hex bolt, thin nut) | M10 | none published | **8.47 N·m, not more** ⚠️ | Treat Blue Sea's single maximum as the block's limit. M10 thin nut (DIN 439) has few threads |
| MRBF fuse tabs (30 / 50 / 250 A) | on the M8 studs | 12 N·m (Eaton, from earlier notes; not re-read) | as the Blue Sea stud, 7.5 N·m | Conflict settled: the weaker part (Blue Sea stud) governs |
| Z-strap foot nut (copper; **the B+ ring is under the strap-top nut**, M8) | M6 hex in G10 pocket, DIN 6796 disc spring | – | **8 N·m** ⚠️ (matches the strap-foot joint note below; was 5) | [calc] generic M6; no maker value; service disconnect, use a paint mark |
| Node A (−) / shunt joint | M8 flange bolt, nut on the GND ring | none | **8 N·m** ⚠️ | M8 both ends (Chris, 2026-11-28) |
| SB175 studs | ¼-20 | none read | **unknown** ⚠️ | No value taken; read Anderson's sheet before assembly |
| Strap-top nut (5191 M8 stud, B+ ring under it) | M8 | 8.47 N·m (Blue Sea) | **7.5 N·m** | same limit as the other Blue Sea studs; live with the strap out until the ring is off |
| Node B (P2 + P4 lugs on the shunt) | M8 hex, both sides | none | **8 N·m** ⚠️ | [calc] generic M8; Tesla shunt is the limit and unread |
| PE bond: wall + rear-plate clinch nuts (**PEM S-M3-0**, 5 joints: body A rear, body B front + rear, rear plate −y + y), ISO 7380 M3 × 4 / × 5 A2 from the head side, ring + DIN 6797 J on the nut head (D58, review-pebond M1) | M3 | torque-out 0.9 N·m in 5052-H34 (PEM S/CLS datasheet); the head-side stack puts all the torque on the knurl | **0.4 N·m**, torque driver, dry; re-torque at 24 h | ≤ 0.6 × torque-out (0.54); preload ≈ 670 N (k 0.2, d 3) ⚠️ axial rating for code 0 not published. A hand-tight hex key easily exceeds 0.9 N·m and spins the nut in the coated wall: never without the driver. `fasteners17.py` checks this row |
| PE stud, front plate (**PEM FH-M4-12**) + 2 rings + DIN 6797 J M4 + DIN 985 M4 nyloc | M4 | rec. 2.1, torque-out 2.9 N·m in 1.6 mm aluminium (PEM FH-M4-12 page) | **1.5 N·m total as read on the driver** (includes the nyloc's running torque) | ≤ min(2.1, 0.6 × 2.9 = 1.74). Re-torque at 24 h. `fasteners17.py` checks this row |
| Lid PE stud (**PEM FH-M3-10**) + ring + DIN 6797 J M3 + M3 nyloc | M3 | ⚠️ PEM FH-M3 values not read; S-M3-0 torque-out 0.9 taken as the floor | **0.5 N·m total** ⚠️ | re-torque at 24 h |
| Charger terminal block | screw type unread | – | **unknown** ⚠️ | MEAN WELL sheet to read before assembly |
| C13 cord clamps, relay bracket screw | – | – | **unknown** ⚠️ | not read |
| MEAN WELL case screws (charger, inverter) | M3 / M4 | – | **hand-snug, and max penetration unread** ⚠️ | a long screw can hit the electronics: read the sheet |
| Fan: 4 × #12 × 3/8" (or M5 × 10) thread-forming pan head from outside into the fan's Ø4.5 holes (MB-24 S9) | M5 class | 0.74 N·m (SameSky CFM-80CF rev 1.04 p.5) | **0.7 N·m** | plastic frame: snug, don't strip |
| LED standoffs, decks, posts | nylon M3 / M4 | – | **finger tight + ¼ turn** | nylon; no torque tool |
| BMS H202–H204 | nylon M3 × 10 | – | **finger tight + ¼ turn** | H201 metal with the chassis ring: 0.5 N·m ⚠️ |
| Lid screws (M3 into the wall clinch nuts, **PEM S-M3-0**, load pulls the nut into the wall) | M3 | torque-out 0.9 N·m (PEM S/CLS) | **0.4 N·m** | was 0.5 "generic"; same limit as the bond nuts. `fasteners17.py` checks this row |
| Plate screws (M4 into the tapped body tabs) | M4 | – | **1.0 N·m** ⚠️ | see the 2026-12-03 audit note below (was 1.2) |

**Order:** snug all nuts of a joint first, then torque; paint-mark; re-torque every copper joint after 24 h and after the first hot run. **PE bond joints:** re-torque at 24 h (powder coat creeps under the ring stacks, review-pebond MINOR 5), then do the bond test (enclosure.md).
**Unknowns that stop assembly:** SB175 studs, Eaton MRBF sheet re-read. Rows marked unknown are in the table.

Sources: [Blue Sea 5191](https://www.bluesea.com/products/5191), [Blue Sea 2151](https://www.bluesea.com/products/2151), [EVE 105 Ah spec](https://cdn.shopify.com/s/files/1/0603/8283/8841/files/EVE-105Ah-Lithium-Iron-PhosphateLiFePO4-LFP-Battery-Cell-Product-Specification.pdf), GV14 Sensata p.3 and contactor-mounting.md. Web values came from search summaries, pages not opened ⚠️.

- 2026-12-03 (review pass 11): pole-screw row replaced by Docan stud nuts; fan row updated; Blue Sea studs: use the supplied nuts (thread pitch unconfirmed). ⚠️ Docan nut torque still unknown: hand-tight plus a quarter turn with a calibrated driver once Docan or EVE gives a value.

## Overnight audit 2026-12-03 (docs/reviews/audit-assembly.md, audit-sheet.md)
- **Body-tab M4 taps (14, 1.6 mm 5052, powder coated):** SCS does not plug taps before coating. Chase every thread by hand with an M4 tap after coating. Torque **1.0 N·m max** ⚠️ (≈ 2.3 threads; strip estimate 1.4–1.7 kN). Plate holes are now Ø5.5 with an M4 washer under each button head.
- **Re-torque at 24 h:** not possible in the built pack for the cell terminal nuts, the GV14 and SB175 nuts and the 2151 M10. Do the 24 h re-torque on the bench sub-assemblies (module with bars; bay with GV14 and 2151) before they go in. Where G10 is in the clamp (GV14, SB175), add a disc spring (DIN 6796) under the nut ⚠️ not yet modelled.
- **Cell terminal nuts (Docan M6 studs):** the 1.5 N·m figure was for the old M4 pole screws. For an M6 stud welded to the terminal, Docan's/EVE's value is unknown ⚠️. Interim: 4 N·m with a flanged serrated nut or lock washer, pending Docan; do not exceed it.
- **PE lug** (superseded by D58, 2026-12-04): the PE ring sits on the front-plate FH-M4-12 stud (y 75, z 324); no plate screw carries earth and no star washer is used. See docs/enclosure.md "bonded design".
- **Z-strap foot joint (M6, bare C110, ≈ 225 mm² contact at 215 A ≈ 0.96 A/mm², ≈ 3× the usual bolted-joint guide ⚠️ from memory; adversarial A6):** clean both faces (Scotch-Brite), thin contact grease, M6 with a DIN 6796 disc spring under the nut, 8 N·m ⚠️. Bench test before first use: 175 A for 30 min, IR camera on the foot joint and the strap; stop if the joint runs > 30 K above the bar.
