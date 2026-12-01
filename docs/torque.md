# Torque table (2026-12-01, first version)

Not assembled, nothing measured. **Max** is a maker's limit; **Use** is what to set on the wrench. Where there is no maker value, Use is a calculation and marked ⚠️.
Formula for calculated rows: T = K·F·d, K = 0.2 (dry ⚠️; plated or greased threads need less).

| Joint | Thread | Max | Use | Source / status |
|---|---|---|---|---|
| Cell pole screw (8 × 2) | M4 × 8 flange | 8 N·m anti-torsion on the pole (EVE 105 Ah spec, search summary: other versions say 6; not a tightening value) | **2.0 N·m** | v14 design review; 4.0 mm engagement. ⚠️ EVE gives no tightening torque; confirm thread on the first cell |
| Tap screw (5) | M3 × 6 into the bar tap | – | **0.6 N·m** | pcb flex design §4 ⚠️; threadlocker |
| Module rods (4 × M6 A4-70) | M6 | proof 36 kN (4 rods) | **0.9 N·m** for 736 N each | [calc] K 0.2; re-torque after one cycle; assemble at 30–40 % SOC. The v14 doc says 0.74 N·m for M5: superseded |
| GV14 studs (A1, A2) | M8 × 1.25 | **10 N·m** (Sensata p.3) | **8 N·m** ⚠️ est. below max | G10 in the clamp: re-torque at 24 h and after the first hot run (contactor-mounting.md) |
| Blue Sea 5191 / 2151 terminal studs (M8 fuse nuts, and cable lugs) | M8 | **8.47 N·m (75 in-lb)** (bluesea.com product pages) | **7.5 N·m** | Blue Sea gives one maximum, no separate figure for the mounting nut |
| 5191 / 2151 mounting (M10 flange bolt / hex bolt, thin nut) | M10 | none published | **8.47 N·m, not more** ⚠️ | Treat Blue Sea's single maximum as the block's limit. M10 thin nut (DIN 439) has few threads |
| MRBF fuse tabs (30 / 50 / 250 A) | on the M8 studs | 12 N·m (Eaton, from earlier notes; not re-read) | as the Blue Sea stud, 7.5 N·m | Conflict settled: the weaker part (Blue Sea stud) governs |
| Z-strap foot nut (copper, B+ ring) | M6 hex in G10 pocket | – | **5 N·m** ⚠️ | [calc] generic M6; no maker value; service disconnect, use a paint mark |
| Node A (−) / shunt joint | M8 flange bolt, nut on the GND ring | none | **8 N·m** ⚠️ | Tesla shunt thread unconfirmed |
| SB175 studs | ¼-20 | none read | **unknown** ⚠️ | No value taken; read Anderson's sheet before assembly |
| LED standoffs, decks, posts | nylon M3 / M4 | – | **finger tight + ¼ turn** | nylon; no torque tool |
| BMS H202–H204 | nylon M3 × 10 | – | **finger tight + ¼ turn** | H201 metal with the chassis ring: 0.5 N·m ⚠️ |
| Lid, plates (M3 / M4 into tapped or clinch nuts) | M3 / M4 | – | **0.5 / 1.2 N·m** ⚠️ | generic for steel into aluminium, not from SCS |

**Order:** snug all nuts of a joint first, then torque; paint-mark; re-torque every copper joint after 24 h and after the first hot run.
**Unknowns that stop assembly:** SB175 studs, Tesla shunt thread, Eaton MRBF sheet re-read.

Sources: [Blue Sea 5191](https://www.bluesea.com/products/5191), [Blue Sea 2151](https://www.bluesea.com/products/2151), [EVE 105 Ah spec](https://cdn.shopify.com/s/files/1/0603/8283/8841/files/EVE-105Ah-Lithium-Iron-PhosphateLiFePO4-LFP-Battery-Cell-Product-Specification.pdf), GV14 Sensata p.3 and contactor-mounting.md. Web values came from search summaries, pages not opened ⚠️.
