# SendCutSend live guest-cart quote, v17 full SCS order (2026-12-03, ~10:45–11:10 UTC)

**Result: $1,982.83 USD in the cart for all 24 parts, with every option the uploader accepted selected. That's $17.17 under the $2,000 cap, before shipping and Canadian tax.**
Shipping shows FREE (US default, no address entered). For Canada SCS lists "from $19 USD" and collects duties and taxes at checkout (sendcutsend.com/shipping, /canada). With $19 shipping the total is **$2,001.83, $1.83 over the cap.** BC GST/PST at checkout, if the sponsorship counts it, adds about 5–12 % more ⚠️ not quoted (needs a full address). Shipping to a US address (e.g. Blaine WA) is free → $1,982.83.

DXFs: `versions/v17-option-d/scs_dxf/*.dxf`, exported 10:40 and uploaded then. The 10:50 run (OVERALL: PASS) re-exported them, and they are byte-identical apart from the DXF header timestamps/GUIDs (checked with diff). So this quote covers the 10:50 geometry.
How: guest session at app.sendcutsend.com, no sign-in, no address, no checkout. Units mm. The cart also held an old `cell_tray.dxf` line ($98.35) from an earlier session. It's excluded here: the cart subtotal of $2,081.18 minus $98.35 = $1,982.83, which matches the per-line sum.

## Per part (live cart prices)
| Part | Qty | Material | Options selected | Each | Line | BOM had |
|---|---|---|---|---|---|---|
| body_half_A | 1 | 5052 .063 | 12 bends, 8 × M4 tap (Ø3.41), 3 × M3 nut (Ø4.30, SCS "Nut, M3x0.5"), deburr, Gloss Red | 174.03 | 174.03 | 150.89 |
| body_half_B | 1 | 5052 .063 | 10 bends, 6 × M4 tap, 3 × M3 nut, deburr, Gloss Red | 156.33 | 156.33 | 141.45 |
| lid | 1 | 5052 .063 | 6 bends, 4 × M3 nut (Ø4.30), deburr, Gloss Red | 109.01 | 109.01 | 106.96 |
| plate_rear | 1 | 6061 .125 | deburr, Gloss Red | 279.67 | 279.67 | 243.56 |
| plate_front | 1 | 6061 .125 | deburr, **no coat** (BOM doesn't list it as coated; Gloss Red would be 248.17, +36.42) | 211.75 | 211.75 | 211.58 |
| module_endplate | 2 | 6061 .313 | 4 × M3 tap (Ø2.5), deburr. M3 tap in .313 accepted | 61.97 | 123.94 | 109.66 |
| chg_bracket | 2 | 5052 .063 | 1 bend, bare (SCS first read it as inches; changed to mm) | 8.14 | 16.28 | 30.66 |
| deck1 | 1 | G10 .250 (SCS lists it as "G10 Black fiberglass") | — | 236.25 | 236.25 | 192.44 |
| deck2 | 1 | G10 .125 | — | 111.58 | 111.58 | 108.41 |
| g10_bay | 1 | G10 .125 | — | 87.47 | 87.47 | 84.58 |
| g10_floor | 1 | G10 .125 | — | 86.49 | 86.49 | 86.49 |
| bus_A | 1 | Cu .125 | **M3 tap REFUSED** (see below) | 33.19 | 33.19 | 25.47 |
| bus_B | 1 | Cu .125 | **M3 tap REFUSED** | 33.19 | 33.19 | 25.47 |
| bus_C | 1 | Cu .125 | **M3 tap REFUSED** | 33.19 | 33.19 | 25.47 |
| bus_pack_pos | 1 | Cu .125 | 2 bends, 1 × M3 tap (Ø2.6), deburr | 56.23 | 56.23 | 57.80 |
| bus_pack_neg | 1 | Cu .125 | 2 bends, 1 × M3 tap, deburr | 61.94 | 61.94 | 49.15 |
| strap_main | 1 | Cu .125 | 2 bends, deburr | 33.11 | 33.11 | 25.41 |
| bus_mod_pos | 1 | Cu .125 | deburr (added by SCS) | 34.62 | 34.62 | 45.29 |
| bus_mod_neg | 1 | Cu .125 | — | 14.96 | 14.96 | 15.72 |
| bus_mod_in | 1 | Cu .125 | — | 12.63 | 12.63 | 13.79 |
| mylar_cap | 1 | Mylar clear .010 | — | 17.24 | 17.24 | 17.28 |
| mylar_spacer | 9 | Mylar clear .010 | — | 4.57 | 41.13 | 41.13 |
| diffuser_f | 1 | Acrylic white .118 | — | 16.60 | 16.60 | 28.61 |
| pipe_f | 1 | Acrylic clear .118 | — | 2.00 | 2.00 | 2.00 |
| **Subtotal** | | | | | **1,982.83** | 1,839 |

What the options cost, measured step by step on the live configurator:
- Bends: about $2.45 each in 5052 .063 (body A went 53.59 → 82.99 for 12 bends). The angle doesn't change the price (30° and 90° both gave 82.99).
- M4 taps in 5052: about $1.44 each.
- M3 clinch nuts: about $2.42 each fitted.
- Gloss Red powder: body A +72.25, body B +63.65, lid +38.00, plate_rear +36.42.
- Copper bends: pack_pos 35.61 → 49.38, pack_neg 41.32 → 55.09, strap 19.34 → 33.11. That's about $6.90 per bend.
- Copper M3 tap: about $6.85 each.
- Quantity breaks: endplate 92.31 → 61.97 each at qty 2; chg_bracket 15.33 → 8.14 each at qty 2.

## Refused or flagged by the uploader
1. **Copper M3 tap on bus_A/B/C was refused.** The hint reads "This design does not meet our minimum width for this operation. The minimum width for this operation is 1 in." The bars are 25.0 mm wide, 0.4 mm short of 25.4. Two ways out: widen the bars to ≥ 25.4 mm (re-quote; the three taps add about 3 × $6.85 = +$20.55, which pushes the total over $2,000), or tap them by hand. The other two of the five copper taps (pack_pos, pack_neg) were accepted.
2. No DFM warnings or collision flags on any part. Bends were all accepted in 5052 .063 and copper .125. A 90° setting on every bend of body_half_A gave "Flange Collision (8.218 mm)" because the facet bends aren't 90°. With 30° there was no collision, and the price is the same.
3. ⚠️ **Bend angles and directions were not set to the real geometry.** Price doesn't depend on them, but the order must. Before ordering, set each bend's true angle and up/down direction (the Z parts pack_pos, pack_neg and strap need opposite directions), or upload the bent STEPs (docs/bom.md §3).
4. ⚠️ The G10 sheet SCS offers is listed as "G10 Black fiberglass". The BOM says natural G10. Check that the colour is acceptable.
5. plate_rear has no tapped holes in the DXF (only Ø4.8), so no fan taps were priced. The README line about "M3 taps on the rear plate" is stale.

## Against the cap
| Case | Total |
|---|---|
| As quoted, US ship (free) | 1,982.83 ✓ |
| + Canada shipping $19 | 2,001.83 ✗ (+1.83) |
| + plate_front Gloss Red | 2,019.25 ✗ |
| + copper bars widened to 1 in and SCS-tapped | ≈ 2,003.4 ✗ (approximate) |

The cheapest ways back under: ship to a US address, or hand-tap bus_A/B/C. If shipping to Canada, trim ≥ $2: for example, deck1 at .250 ($236.25) is the largest G10 line.

Sources: SCS shipping https://sendcutsend.com/shipping/ , https://sendcutsend.com/canada/ (read via search 2026-12-03).
