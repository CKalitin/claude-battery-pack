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
