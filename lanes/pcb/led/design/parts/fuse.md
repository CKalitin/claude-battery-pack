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
