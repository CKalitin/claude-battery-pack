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

Limits: protects wire and copper against a fault through LED GND only. +5 V and DATA are not covered: see review-1 / the note to main-battery. R1 is 680 Ω 1206 so a raised LED ground (14.6 V) puts ≤ 17.8 mA into the buffer (25 mA abs max); open fuse 5.5 mA.
