# MB-22: end plates in 5052 .125, black coat: live SendCutSend price (2026-12-03)

**Bottom line:** both plates in 5052-H32 .125 with deburr and **black powder** cost **$441.92** for the pair: rear $234.23, front $207.69. All four SCS blacks cost the same. With that change and the bus merge, the full cart is **$1,908.70**: $1,927.70 with $19 shipping to Canada (under the $2,000 cap) and ≈ **$2,159** with 12 % tax added (over the cap). Black anodize saves $22.48 over powder (cart $1,886.22) but adds 7–10 days.

## How
- Guest session at app.sendcutsend.com: no sign-in, no address, no checkout. Units mm.
- Uploaded `versions/v17-option-d/scs_dxf/plate_front.dxf` and `plate_rear.dxf`. Both are 190 × 420.554 mm, qty 1, 5052 H32 Aluminum .125".
- **DFM: no warnings** on either part. Both uploaded, configured and added to the cart cleanly. The repo DFM_report gives the least web as front 2.60 mm and rear 1.68 mm, against the 1.55 mm rule used. "Includes Free Deburring" is shown with every coat.
- The old guest cart is still there. Its subtotal went from $2,081.18 to $2,523.10 = $2,081.18 + $234.23 + $207.69 ✓. That covers the earlier cart, the old `cell_tray` line, and the two new lines.

## Price per plate (each, USD, live)

| Finish | plate_rear | plate_front | Pair |
|---|---|---|---|
| Bare, no deburr | 195.27 | 168.73 | 364.00 |
| Deburr only | 197.81 | 171.27 | 369.08 |
| **Black anodize** (Class II, deburr included) | 222.99 | 196.45 | 419.44 |
| **Powder: Gloss Black** | 234.23 | 207.69 | 441.92 |
| **Powder: Matte Black** (saved in cart) | 234.23 | 207.69 | 441.92 |
| **Powder: Textured Black** | 234.23 | 207.69 | 441.92 |
| **Powder: Wrinkle Black** | 234.23 | 207.69 | 441.92 |
| Powder: Metallic Grey (closest "graphite") | 234.23 | — not read | — |

- Powder costs +$36.42 per plate over deburr only, the same as Gloss Red on 6061 earlier. It's priced by part, not by colour.
- Anodize costs +$25.18 per plate over deburr only.
- **SCS black options:**
  - Powder: Gloss, Matte, Textured, Wrinkle Black.
  - Greys: Gloss Grey (light), Metallic Grey, Textured Grey.
  - Anodize: Black.
- For the render's dark graphite (`#3E4045`, satin), **Matte Black** is the closest. Metallic Grey is lighter and sparkly.
- Lead time (SCS Canada page): powder +3–5 days, anodize +7–10 days.
- ⚠️ **Earthing:** powder and anodize both insulate. If the plates are bonded through their faces (enclosure.md F4), mask or scrape the bond points. SCS doesn't offer masking in the configurator ⚠️ not checked. A star washer or a scraped spot after coating does the job.

## Full cart

Formula: earlier total $1,982.83 − old plate lines (v17_plate_rear 6061 Gloss Red $279.67 + v17_plate_front 6061 bare $211.75) + new plate lines − $24.63 (bus_A ×3).

| Plate finish | Cart (USD) | + $19 shipping to Canada | + 12 % tax ⚠️ est. | Under $2,000? |
|---|---|---|---|---|
| Both bare, deburr | 1,835.86 | 1,854.86 | 2,077.44 | pre-tax ✓, with tax ✗ |
| Rear black powder, front bare (= decost #1+#2 $1,872.28 ✓) | 1,872.28 | 1,891.28 | 2,118.23 | pre-tax ✓, with tax ✗ |
| Both black anodize | 1,886.22 | 1,905.22 | 2,133.85 | pre-tax ✓, with tax ✗ |
| **Both black powder** | **1,908.70** | **1,927.70** | **2,159.02** | pre-tax ✓, with tax ✗ |

- Cross-check: decost #1+#2 kept the rear Gloss Red and the front bare, which gives $1,872.28. Coating the front adds $36.42, which gives $1,908.70 ✓.
- Shipping: SCS's Canada page says "Shipping as low as $19 USD to Canada" and "We collect all taxes and duties". The exact tax needs a full address ⚠️. 12 % = 5 % GST + 7 % BC PST, applied here to the goods plus shipping.
- If the sponsorship cap includes tax, every option here is over it. Getting under needs ≈ $142 more cut for black powder ($2,000 / 1.12 − 19 = $1,766.71 cart). The decost hand-drilling items #3/#4 cover that.
