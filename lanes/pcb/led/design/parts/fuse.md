# LED GND fuse: Schurter SPT 5×20 pigtail 5 A, 0001.2511.PT

**Why:** Chris (relayed by main-battery, 2026-11-30): "We can solve this with a fuse on the GND, right? And follow good design principles on copper keep out around holes?" Metal standoffs stay; a fault that returns through LED GND must be broken. Fault estimate (main-battery): 330-420 A at 14.6 V.

| Candidate | DC breaking | Source | Verdict |
|---|---|---|---|
| **Schurter 0001.2511.PT** | **1500 A @ 150 VDC** (UL note 2) | maker's sheet, Farnell copy, 2014-06-16 ⚠️ older revision | ✓ 3.6× / 4.5× margin |
| Littelfuse MINI 297 5 A | 1 kA @ 32 VDC | Littelfuse series page and DigiKey, sheet not read | fallback (needs a holder) |
| Littelfuse 885 5 A | 100 A (DigiKey) | not read | ✗ |
| Bel 0679H5000 | 150 A DC @ 60 V | Bel page | ✗ |
| Chip types, 125 V class | 50 A | DigiKey | ✗ |

Rated 5 A; load 2.78 A max = 56 %. Pre-arcing: 1.5×In ≥ 60 min, 2.1×In ≤ 30 min. Melting I²t 97.5 A²s; total clearing not stated ⚠️. Lead Ø0.65 mm, body 5.4 × 22.5 mm.

Limits: protects wire and copper against a fault through LED GND only. +5 V and DATA are not covered: see review-1 / the note to main-battery. R1 is 820 Ω 1206 so a raised LED ground (14.6 V) puts ≈ 15.1 mA into the buffer (±20 mA I_OK for V_O > V_CC, TI abs max); open fuse ≈ 4.7 mA.

**Accepted limit (default, main-battery 2026-11-30; main-battery is asking Chris about covering +5 V):** a B+ to chassis fault together with LED GND to chassis raises LED GND to about 14.6 V. +5 V and DATA are then not protected by the fuse; the pixels' reverse behaviour is untested (Inolux claims protection). main-battery's argument that the BQ half (REG2) still opens the contactor on an overvolted +5 V is theirs and not verified by me. Before ordering: the current Schurter sheet, and a bend and clip drawing for the leads (Ø0.65, 31.1 mm hole pitch, body 22.5 max).

## 2026-12-01: SMD on the front (Chris: "I meant fuse on front, and why not SMD?")
The candidate table above was wrong to dismiss chip types: it only looked at 50 A class parts. **Bel Type 0680H (2410 SMD, belfuse.com ds-cp-0680h, read):** 500 mA-7 A, interrupting rating 100 A at 125 VAC, 500 A at 125 VDC, **5000 A at 72 VDC**, slow blow, 260 C reflow, cURus E506667, 100 % In >= 4 h, 200 % In <= 120 s, 6.1 x 2.54 x 2.54 mm, 0680H5000-05, melting I2t 24 A2s (DigiKey). Against our fault 330-420 A at 14.6 V: 12x. Others: 0678H5000 2 kA at 125 V DC, 9.8 x 3.05 x 3.05 (too tall for the 3.0 mm gap); Littelfuse 476 and Bel 0679 300 A at 125 V DC. Open: diffuser gap (2.54 of 3.0 tentative), JLCPCB stock, place on the front, gates. For BMS F201/F202 the same family might replace the clips (2 A and 5 A exist) but main-battery's rule is hand-replaceable with the lid off: not raised for the order.

Placement (2026-12-01): near a spacer fails (z 99.5/167.2 against J1 z 287: 120 mm of GND unprotected); at J1 the 3.0 mm gap leaves 0.46 mm (main-battery: not safe there). Asked main-battery about a clearance hole in the diffuser over the fuse at the J1 corner; else SMD on the back by J1 (second side) or the pigtail.

Front position search (helper, 2026-12-01, paused for usage; not in the live files): no position within 22 mm of J1 meets the 8 mm-to-a-pixel condition (max 7.78 by the checkerboard). Best: centre pack y -77.45, z 279.70, vertical; nearest pixels LED42 6.27, LED41 7.6, LED1 9.3 mm. Window 7.6 (z) x 5.0 (y); plate hole (31,0) shows; a 9 x 5 window would cut (30,0). Asked main-battery. JLCPCB stock 0 for 0680H5000-05 and -01.

**main-battery accepted (2026-12-01):** window y -79.95...-74.95, z 275.9...283.5, centre (-77.45, 279.70), 1.85 mm to the diffuser edge, 2.5 mm to the nearest air hole; the 8 mm condition is waived; front plate hole (31,0) shows the fuse. Cut only after the board file with the fuse is committed and (y, z) confirmed.

**State at shutdown (helper, 2026-12-01 06:42 UTC, usage limit):** live hw/ untouched (led.kicad_pcb md5 10789528…). The draft is `fuse-smd-draft.patch` (generators, gate, footprint, led.kicad_dru; apply with `git apply --directory=lanes/pcb/led`). **The board has not been generated, filled, DRC'd or gated with it**: the build never left the heavy-run queue. Checked only: patch applies, schematic netlist exact, ERC 0/0.
- Land (Bel 0680H rev Feb 2025 p 4): 1.96 x 3.15 pads, gap 2.95. Body 6.10 x 2.54 x 2.54, all ±0.25 (max 2.79 tall); caps 1.50 ±0.15. Code -05 = silver caps, 5000 reel; -01 = silver, 1000 reel.
- Centre (-77.45, 279.70), pin 1 (GND_IN) up: pads 0.975 mm from the board edge, pad 1 is **0.255 mm** from J1.4's annulus (the first note to the lead said 0.3), C1 pad 1.14, LED42 pads 1.88. z can rise 0.1 only by losing that gap: J1.4 is what sets the pixel distance.
- Scan (0.4 mm step, within 22 mm of J1): 206 positions pass the 9 x 5 window webs; 8 have pads clear by 0.3 mm of every part; 0 have a window clear of the plate holes; a grid cell has 7.78 mm to a pixel at most.
- Draft copper: GND_IN on F.Cu only (J1.3, J1.4, F1.1), F.Cu GND landing under F1.2 with 8 vias, no F.Cu under the body, GND_IN to GND >= 1.0 mm by led.kicad_dru (⚠️ not yet shown that the pcbnew filler obeys it). Gate in led_edge.py floods copper from J1.3/J1.4 by geometry and must reach F1.1 only; it has not been run or tested with planted faults.
- Electrical (Bel p 2): 26 mΩ cold, 0.30 V at 5 A, I²t 24 A²s at 10 In, 26 under 10 ms. Not for use between 100 % and 200 % of rating (p 2); load 2.78 A max.
- Left: run_led.sh via heavy-run, gates.sh, planted-fault test of the new gate, led_drop.py, intent.md/fab-notes.md/bringup.md, fab.py (it deletes fab/*.xlsx and led-gerbers.zip and does not remake them), render, PCB-7 post.

**Live 2026-12-01 (led.kicad_pcb md5 2772da7584b602987bab799038c9d42d):** GND landing narrowed to z 275.55...278.2, y -79.0...-75.45 with six vias in a row below the pad (first build cut off LED42 +5 V; second put vias in the pad; the gate caught both). Gates pass, led_drop 33 / 3 mV at 2.0 A, planted faults bypass / via / near track / missing vias / GND bridge all caught. Not independently reviewed.

**Independent review 2026-12-01 (fresh helper, no DRC run): 0 blocker, 1 major (main-battery's diffuser window not in the CAD yet), isolation holds.** Limits to know:
- Faults of 5-10 A may not clear: Bel says not for use at 100-200 % of rating (may overheat or desolder; 200 % blows in <= 120 s). A resistive chassis fault can sit there. Not covered.
- A metal sliver across the caps (reachable through the front-plate hole over F1) would bypass the fuse unseen.
- The 33 / 3 mV drop excludes the fuse: 26 mohm cold is 52 mV at 2.0 A, more warm.
- Two +5 V vias carry 1.0-1.1 A each (not from this change); double them on the next spin.
- F1 has no silk label on either side (no room); its reference is on F.Fab only.

