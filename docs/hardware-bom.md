# Hardware BOM: fuses, fasteners, standoffs, consumables (v17, 2026-12-03)

**What this is:** the orderable list of every small part the build needs that SendCutSend, the harness vendor, the board houses and the catalog lines in [bom.md](bom.md) §2 don't already cover. **Nothing here is bought. Quotes only.** Chris places every order.

**Grand total, what Chris pays (MB-24 carts, 2026-12-04, CAD at 0.701 USD/CAD):**

| Ship to | Orders incl. shipping and collected tax | Import / border GST + PST ⚠️ est. | **Total** | Not in it |
|---|---|---|---|---|
| **BC (V5H)** | **USD 367.04** | ≈ USD 22 (12 % on Bolt Depot + Fisheries incl. shipping) + ≈ USD 8 on McMaster (DHL bills GST + PST ⚠️) + Canada Post handling ≈ USD 7 | **≈ USD 405** | RobotShop shipping ⚠️ unread; tax on the Amazon / Home Depot / local buys ⚠️ |
| **Blaine WA (98230)** for Bolt Depot + Fisheries | **USD 330.54** (incl. WA sales tax) | ≈ USD 18 at the border (≈ CAD 210 > CAD 200 exemption) + ≈ USD 8 on McMaster | **≈ USD 357** | as above |

| Order | To BC | To Blaine | |
|---|---|---|---|
| DigiKey.ca | CAD 113.86 = USD 79.82 (free shipping, GST + PST incl.) | same | [cart](https://digikey.ca/short/3v75f4jd) |
| Bolt Depot | USD 85.80 (40.29 + 45.51 USPS Intl ⚠️ shipping not re-read after the fan screws left the cart) | USD 61.67 (40.29 + 16.36 + 5.02 WA tax, recomputed at the cart's 8.87 %) | host Chromium guest cart |
| Fisheries Supply | USD 98.02 (66.24 + 31.78) | USD 85.65 (66.24 + 12.85 + 6.56 WA tax) | host Chromium guest cart |
| McMaster | USD 69.69 (47.05 + 22.64 Standard shipping, read on the order page 2026-12-04) | same (ships to BC) | host Chromium order page (signed in) |
| RobotShop (S14) | CAD 1.95 = USD 1.37 + shipping ⚠️ | same | not built |
| Amazon.ca (C2) | CAD 17.95 = USD 12.58, free delivery | same | not built |
| Home Depot (C7) | CAD 5.37 = USD 3.76, free delivery | same | not built |
| Local (C8 epoxy, C9) | ≈ USD 16 est. ⚠️ | same | |

**Parts at BOM prices (no shipping or tax): USD 186.04** (182.51 before MB-47, 2026-12-19: +1.36 S18, +2.44 C11; the DigiKey cart above is not rebuilt for it ⚠️; 248.75 before the 3 Fisheries fuses were booked as the pack's own P9 fuses and the spares dropped, MB-40, 2026-12-16; 249.25 before D14 was dropped, 2026-12-07; 238.67 before S9 became the maker's M5 thread-former, McMaster 99461A977 pack of 25, 2026-12-04; 238.41 before S9b 4 → 6, review-pebond7 MINOR 1; 238.13 before the S9 swap to #10 + #12 fallback, review-pebond6 M1; 252.94 before the cart re-total). Tools T*/F* are not in it (the F2–F4 build-stand parts in the carts are USD 3.89).

| Section | USD |
|---|---|
| Fuses: none here (the Fisheries cart, MB-29, buys the pack's own 3 fuses, bom.md P9; spares dropped 16 Dec, MB-40) | 0.00 |
| Power-joint hardware | 25.23 |
| Module | 22.85 |
| Decks, bay, BMS, converters | 31.02 |
| Shell, lid, front | 38.18 |
| Bench consumables | 69.03 |
| **Total** | **186.04** (186.31 before MB-48, 19 Dec: M7 −0.09, D13 −0.16, D3 −0.20, new D15 +0.18 ⚠️ price assumed; 182.51 before MB-47, 19 Dec: S18 need 1 → 2 (+1.36), C11 heat-shrink (+2.44); 248.75 until 16 Dec: the 3 fuses moved to bom.md P9, same MB-29 order) |

**What changed in the cart re-total (2026-12-04), 252.94 → 238.13:** C8 epoxy 30.49 (DigiKey, not sold to Canada) → ≈ 8.00 est. local (−22.49); C1 solder sleeves bought, 10 × CAD 1.034 = USD 7.25 (+7.25; it clears DigiKey's free-shipping line and makes that order CAD 5.22 cheaper); C3 Kapton on hand and C1 were already out; S9 read 0.78 (was 0.60 est.); D7 10 not 9 (+0.26); the C5 / C9 / C10 values unchanged. Only C8 and C9 (16.00) are still estimated.

**What changed in the MB-24 re-total (2026-12-04), from 257.36:** PE rows S2, S15, S17, S18, S19 (+0.59 and the review-pebond5 M1 swaps) now counted; S16 M3 × 5 from Aspen's 300-bag (45.14) to Bolt Depot #18787, the same part as D10 (0.12); C3 Kapton on hand (−13.95); C1 optional (−3.24, not counted); J12 dropped (Sensata ships the flanged nuts, −1.32); J5 now read (10.82, was 8.00 est.); M6 read (6.34, was 5.00 est.); C2 read on Amazon.ca (12.58, was 12.00 est.); C7 read at Home Depot Canada (3.76, was 10.00 est.).

## Ordering plan (MB-24, 2026-12-04): fewest orders, cheapest exact parts
Chris (MB-24): "I have a way to get from mcmaster, though I'd prefer altnerative cheaper local suppliers." Every McMaster line was checked against a cheaper or more local exact source; McMaster stays only where it is the cheapest exact source once shipping is counted.

**Carts built 2026-12-04 (MB-24), read live in the host Chromium, nothing paid or ordered.** Canadian shipping was estimated to Burnaby, BC. Blaine WA (98230) is shown as well because US-domestic shipping is far cheaper; it needs a US receiving address, and none is on file yet.

| Order | Cart | Lines | Subtotal | Shipping to BC | Tax / duty | Total to BC | To Blaine WA 98230 | Delivery |
|---|---|---|---|---|---|---|---|---|
| **Bolt Depot** | guest cart in the host Chromium (boltdepot.com/ShoppingCart, 34 items; #7128 (D14) removed 2026-12-07, subtotal re-read 40.29); "Save Cart" needs an account, so the paste list is below | 34 (33 BOM part numbers after D14 left, D10 + S16 merged as #18787 × 18; + tools F3 #6630 × 4, F4 merged into #4514 → 31; the #9870 / #9872 fan screws removed 2026-12-04, S9 is now McMaster) | **USD 40.29** (cart re-read 2026-12-07 after removing #7128 × 10; 40.79 on 2026-12-04 after removing #9870 × 6 and #9872 × 6; was 42.11) | USD 45.51 (USPS International, 1.9 lb) | none collected; "Taxes and duty fees are the responsibility of the customer upon delivery" ⚠️ GST 5 % + PST 7 % ≈ CAD 7 plus a Canada Post handling fee likely | **USD 85.80** + import taxes | USD 16.36 Economy + 5.02 WA tax = **USD 61.67** (UPS Ground 17.96) | BC 6–12 days; WA 3–7 business days |
| **DigiKey** (digikey.ca, signed in, CAD), rebuilt 2026-12-24 | **[digikey.ca/short/vf79c82w](https://digikey.ca/short/vf79c82w)** (share link: opens a copy of the cart; replaces zpndr7hd and 3v75f4jd; M5 is now the 24 mm standoff) | 24: hardware M5, D1, D4, D6, D7 × 10, S7, S8 (now Bivar 9908-3MM), C5, F2, C1; 12 lines of hand-solder parts (`lanes/pcb/sourcing/hand-fit-digikey.md`); SB175 contacts 180BBS × 2; fan CFM-8015CF-130-301 × 1. S17 and S18 left out: on the home-build buy list | **CAD 256.76** | **free** (FedEx International Priority) | GST 12.84 + PST 17.97, collected at checkout | **CAD 287.57** | — | all 24 lines "Immediate" on 24 Dec 03:50 UTC. DMN61D8L-7: nearly sold out, 4 in this cart, 2 needed |
| **McMaster** | order page in the host Chromium (mcmaster.com/order, signed in, 8 lines); paste list below | 8: J5, J13, J14, M6, S2, S15, S19, S9 | **USD 47.05** (matches the BOM; was 35.15 before S9) | **USD 22.64** Standard (read on the order page 2026-12-04, signed in; earlier as a guest it showed only after payment details) | DHL clears customs; GST/PST billed by the carrier ⚠️ | **USD 69.69** | — | 1–4 days international (McMaster page) |
| **Fisheries Supply** | guest cart in the host Chromium (fisheriessupply.com/order/cart) | 3: Blue Sea 5189 (250 A), 5177 (50 A), 5175 (30 A), 1 each, all in stock; **USD 22.08 each, re-read 2026-12-04** | **USD 66.24** | USD 31.78 (estimate, postal code only) | none collected ⚠️ GST/PST on import ≈ CAD 11 | **USD 98.02** + import taxes | USD 12.85 + 6.56 WA tax = **USD 85.65** | ships immediately |
| RobotShop Canada | not built | S14 | CAD 1.95 | ships in Canada ⚠️ not read | | | | |
| Amazon.ca | not built | C2 Loctite 243 | CAD 17.95 | free (listing) | | | | |
| Home Depot Canada | not built | C7 Ox-Gard | CAD 5.37 | free (listing) | | | | |
| Local (Canadian Tire / London Drugs) | — | C9, and now **C8 epoxy** | ≈ USD 8 est. + any 5-min epoxy ⚠️ price not read | — | | | | |

**What changed while building the carts:**
- **C8 MG Chemicals 8332 epoxy cannot be bought on digikey.ca** ("Due to restrictions, we are unable to add this item to your order"; the CA API returns no such product). Any 5-minute epoxy from a local store works (C8 note). Moved to the local buy; −USD 30.49 from DigiKey.
- **C1 solder sleeves bought after all (10, CAD 10.34):** without them the DigiKey cart was CAD 91.32, CAD 8.68 short of free shipping, so it cost CAD 15.00 FedEx (total CAD 119.08). With them the total is CAD 113.86: **CAD 5.22 less, and the sleeves come free in effect.** Remove them if Chris prefers; then re-add CAD 15 shipping.
- **D7 bought as 10, not 9:** 10 × 0.38 = CAD 3.80 vs 9 × 0.41 = 3.69 at the 1-piece price; DigiKey refused 9 with "a lower unit price is available".
- **S9 fan screw:** the maker's own size, an **M5 × 10 thread-forming screw for plastic**, McMaster 99461A977 (18-8, Phillips pan, 2.24 mm pitch, pack of 25, USD 11.90, read 2026-12-04; team lead). Replaces Bolt Depot #9870 #10 × 3/8" (S9) and #9872 #12 × 3/8" (S9b) with their 4.4 mm gauge rule: neither imperial size matches the maker (the #10 under-bites, review-pebond7 MINOR 1; the #12 is ≈ 2 × the M5's bite, review-pebond6 M1). The Ø6.0 plate holes stay (coated 5.74 passes the M5's 5.00).
- **Tools F2–F4 put in the carts** (F2 DigiKey 36-435-ND × 6, CAD 3.84; F3 Bolt Depot #6630 M4 × 40 button head × 4, USD 1.00; F4 4 more #4514 M4 washers, USD 0.20).
- **Bolt Depot shipping (USD 45.51) is more than its subtotal (40.29).** Moving its 34 lines elsewhere would mean re-specifying every fastener; not done. The fix is the delivery address: to Blaine WA it is USD 16.36.
- **Blaine vs BC, for the two US carts that charge for shipping:** Bolt Depot + Fisheries to BC = USD 184.88 + import GST/PST and handling (⚠️ ≈ USD 20–30); to Blaine = USD 148.47 incl. WA sales tax. **Blaine saves ≈ USD 36 in shipping plus the Canada Post handling fee**; Canadian GST/PST still applies at the border, since ≈ USD 149 (≈ CAD 210) is over the CAD 200 personal exemption for trips of 48 h or less ⚠️ (and anything is taxable on a same-day trip). Only worth it if Chris has a US receiving address (his contact file has a slot for a Blaine address, empty as of 2026-12-04). DigiKey ships free to Canada either way.

**Paste lists (if a cart is lost):**
- Bolt Depot: the cart of 24 Dec (33 lines, MB-32) replaces the old "Quick Add" list. #7219 is 8, #18787 11, #6620 20, #4513 12, #4516 23; #4793 is gone.
- McMaster (part qty; disc springs, shims, nuts and washers are packs, so J13 / J14 / M6 / S2 / S15 / S19 are 1 pack each): 93810A523 2, 91477A161 1, 91477A181 1, 98055A088 1, 90695A035 1, 91477A121 1, 91477A141 1, 99461A977 1, 95495K24 1, 95495K65 1, 8507K43 1, 92095A471 1, 98055A086 1, 7195A42 1, 5543A28 1, 4233A18 1 (16 lines, 24 Dec).
- DigiKey: the whole order is the list in [orders-2026-12-24/digikey.md](orders-2026-12-24/digikey.md). Hardware lines only, for reference (qty, DigiKey #, ref): 5, 1772-4204-ND, M5; 6, 36-25535-ND, D1; 5, 1722-1457-ND, D4; 5, RPC3623-ND, D6; 10, 732-13705-ND, D7; 5, 732-12919-ND, S7; 10, 9908-3MM-ND, S8; 50, 298-1020-ND, C5; 6, 36-435-ND, F2; 10, CWT-9002-ND, C1; 2, 2243-180BBS-ND, P11; 1, 2223-CFM-8015CF-130-301-ND, P4; plus the 12 lines in `lanes/pcb/sourcing/hand-fit-digikey.md`.
- Fuses (Blue Sea 5189, 5177, 5175): bought. Fuse blocks 5191 and 2151: Defender, [orders-2026-12-24/other-shops.md](orders-2026-12-24/other-shops.md).

**Cheaper alternatives checked and not taken (2026-12-04, prices read live):**
- **Accu (UK)** has every McMaster spec exactly: ISO 4017 M10 × 20 A2 16 AF ([SEBFB-M10-20-A2](https://www.accu.co.uk/full-thread-hexagon-bolts/393044-SEBFB-M10-20-A2), £1.00 each at 2), DIN 6796 A2 M3/M4/M6/M8 ([HBW-M3-A2](https://www.accu.co.uk/belleville-washers/72443-HBW-M3-A2), [M4](https://www.accu.co.uk/belleville-washers/72444-HBW-M4-A2), [M6](https://www.accu.co.uk/belleville-washers/72446-HBW-M6-A2), [M8](https://www.accu.co.uk/belleville-washers/72447-HBW-M8-A2); dims match the BOM), but international express to Canada is **£34.95 + £2/kg** (Accu delivery page): more than the whole McMaster order. Use Accu only if McMaster falls through.
- **Bolt Depot** does not stock DIN 6796 or an M10 16 AF hex bolt (its M10 is DIN 933, 17 AF), and its thin nuts are A2 (S2 must be steel). Its M3 × 5 ISO 7380 A2 (#18787, already D10) replaces S16's 300-bag.
- **Fastenal Canada, KR Industrial, KMS Tools:** search pages did not load headless or in Chrome (403 or JS-only). Not checked ⚠️.
- **Home Depot Canada:** no Loctite 243 (search empty); Noalox "not sold in stores". **Canadian Tire:** Loctite 242 only (242 needs primer on A2; C2 note).
- **DigiKey:** Loctite 243 10 mL is MOQ 5; no DIN 6796, DIN 988 or ISO 4017 M10 in its catalogue (API keyword search, 2026-12-04).

**Review applied (`~/reviews/review-hwbom.md`, independent, 3 Dec):** 4 MAJOR, 9 MINOR, all taken.
- **M1 inlet hardware (MB-23, inside-mount 6100-3):** added S10 ISO 7380 M3 × 10 (2, buy 4), S11 DIN 127 M3 split washer (2, buy 4), S12 DIN 934 M3 nut (2, buy 4). The old D9 (M3 × 10, "need 3 buy 5" in the brief) is split: the inlet's 2 are S10, and H201 became M3 × 8 under m10 (D9).
- **M2 fan screws (S9):** respecified from SameSky's CFM-80CF datasheet: M5 self-tapping pan head (JIS B1122 type 2), 0.74 N·m, Ø4.5 holes, 3.0 mm flange. Line is the M5 × 10 thread-forming screw for plastic, 18-8, McMaster 99461A977 (pack of 25, 11.90, read 2026-12-04).
- **M3:** C6 heat-shrink kit dropped (obsolete; MB-23 made the lid harness vendor-built). −18.47.
- **M4 plate bonding:** S3 star washers 2 → 4 (buy 6), one under each PE / IMD button head as well; those 2 screws are now M4 × 14 (S13, Bolt Depot #18788 stocked), M7 down to 5 (buy 7).
- **Minor:** D10 need 13 → 11 (charger side 2); J4, J13, J16 ⚠️ closed; J14 need 2, conditional on the bay-plate relief at the GV14 studs (main-battery model change); C10 anti-seize added for the rods and SB175 nylocs; C2 → Loctite 243; C4 dropped, C3 covers the pocket windows; S1 → M4 × 6 (#6620 stocked); BMS tops → M3 × 8 (D8 merged into D7, D9 → #7219). ⚠️ README step 11 still says "nylon M3 × 10": update it.
- Net: 261.94 → **256.77** (−5.17). ⚠️ rows 18 → 16.

**How it was built:**
- Joints and lengths come from bom.md §3a and the audit joint table ([audit-2026-12-03-assembly.md](reviews/audit-2026-12-03-assembly.md)).
- Counts were cross-checked against the model by counting the separate solid bodies in each fastener STL in `cad/out_tower17/stl` (no CAD build). Where the model and §3a disagree, both counts are given.
- Spares: about 20 %, at least 1–2 per line, or the smallest pack.
- Prices:
  - Bolt Depot: read from boltdepot.com product tables, 2026-12-03, single-piece prices.
  - DigiKey: from the DigiKey API (US site, USD), 2026-12-03.
  - McMaster: disc springs read from the DIN 6796 table, 2026-12-03; the M10 bolt (ISO 4017 hex head screws, M10 filter) and the DIN 988 shims read in Chrome, 2026-12-04.
  - Amazon.ca, Home Depot Canada: read in Chrome, 2026-12-04, CAD.
- **Material:** A2 (18-8) stainless for the plain fasteners. Class 8.8 zinc for the two serrated flange bolts, because Bolt Depot stocks DIN 6921 only in 8.8. Nylon wherever the model calls for nylon.

**Already bought elsewhere, not counted here:**
- bom.md §2: P7 Blue Sea 5191, P8 Blue Sea 2151, P9 the three in-pack MRBF fuses, P11 SB175 housing and contacts, P13 lid parts (6100-3 inlet screwed on, S10), P19 M6 316 rod (2 m, Zoro), P20–P22 bumpers and edge trim.
- Supplied with the cells or blocks: the Docan M6 terminal nuts (one per stud), and the Blue Sea stud nuts on the 5191 and 2151 (fuse tabs, strap-top nut, B+, LOAD+ and charger/inverter rings).
- SCS parts: clinch nuts (S-M3-0), two PEM FH-M4-12 studs (front PE stud; lid PE splice stud since MB-47), and five more S-M3-0 for the PE bonds: three in the walls, two in the rear plate (2026-12-04; rear plate was F-M4-2 flush nuts until review-pebond M2). Install face for every S-M3-0: **inside** (head on the inner face); FH studs: outside. Set it per hole in the SCS app.
- Harness vendor (harnesses.md W1): every ring, lug, ferrule, FASTON, boot and harness heat shrink, including the B+ / LOAD+ / GND / chassis rings.
- BMS board fuses F201/F202: pcb's board BOM.

### Fuses

| # | Item | Spec | Used at | Need | Buy | Unit (USD) | Line (USD) | Supplier | |
|---|---|---|---|---|---|---|---|---|---|
| F1 | ~~MRBF fuse 250 A, spare~~ (dropped 2026-12-16, Chris MB-40: "shipping is like 2 days? I tihnk it's fine") | Blue Sea 5189 MRBF 250 A, 10 kA at 14 V | spare for the 5191 main fuse (the 3 in-pack fuses are bom.md P9) | 0 | 0 | 22.08 each | 0 | [Fisheries Supply, Blue Sea 5185 family page, SKU 198566](https://www.fisheriessupply.com/blue-sea-systems-battery-terminal-fuses/5185) | price re-read 2026-12-04, 12 in stock; shipping in the Ordering plan |
| F2 | ~~MRBF fuse 50 A, spare~~ (dropped 2026-12-16, Chris MB-40: "shipping is like 2 days? I tihnk it's fine") | Blue Sea 5177, 50 A | spare for the 2151 inverter fuse | 0 | 0 | 22.08 each | 0 | Fisheries Supply SKU 198554 (as F1) | re-read 2026-12-04, 42 in stock |
| F3 | ~~MRBF fuse 30 A, spare~~ (dropped 2026-12-16, Chris MB-40: "shipping is like 2 days? I tihnk it's fine") | Blue Sea 5175, 30 A | spare for the 2151 charger fuse | 0 | 0 | 22.08 each | 0 | Fisheries Supply SKU 198555 (as F1) | re-read 2026-12-04, 59 in stock |

### Power-joint hardware (bay and pack straps)

| # | Item | Spec | Used at | Need | Buy | Unit (USD) | Line (USD) | Supplier | |
|---|---|---|---|---|---|---|---|---|---|
| J1 | Serrated flange bolt M8 × 20 | DIN 6921, full thread, serrated, class 8.8 zinc, 13 AF | node A (under the − strap flange) | 1 | 2 | 0.39 each | 0.78 | [Bolt Depot #17567](https://boltdepot.com/Product-Details?product=17567) |  |
| J2 | Serrated flange bolt M10 × 20 | DIN 6921, full thread, serrated, class 8.8 zinc, 15 AF | 5191 mount (under the + strap flange) | 1 | 2 | 0.59 each | 1.18 | [Bolt Depot #17572](https://boltdepot.com/Product-Details?product=17572) |  |
| J3 | Hex bolt M8 × 25 | full-thread hex (ISO 4017 / DIN 933 identical at M8, 13 AF), A2 18-8 | node B, in the bay-plate hex pocket | 1 | 2 | 0.53 each | 1.06 | [Bolt Depot #5982](https://boltdepot.com/Product-Details?product=5982) |  |
| J4 | Hex bolt M6 × 20 | full-thread hex, 10 AF, A2 18-8 | Z-strap foot, in the hex pocket (×20 not ×16: the DIN 6796 disc spring adds 2.0 mm) | 1 | 2 | 0.21 each | 0.42 | [Bolt Depot #5965](https://boltdepot.com/Product-Details?product=5965) | tip room ✓ (review m4: 4.8–5.3 mm past the nut, nothing in a Ø7 column above it; not a swept check) |
| J5 | Hex bolt M10 × **25**, **16 mm AF** | ISO 4017 dims (16 AF, head 6.4, full thread), Bumax 88 stainless (110 ksi, ≥ A2). **No M10 × 20 with a 16 AF head is sold by McMaster** (its ISO 4017 M10 list: 16 and 55 mm at 17 AF in 316, 25–50 mm at 16 AF in Bumax 88; read 2026-12-04). DIN 933 (17 AF) does NOT fit the 16.5 mm bay-plate pocket | 2151 mount, in the hex pocket | 1 | 2 | 5.41 each | 10.82 | [McMaster 93810A523](https://www.mcmaster.com/93810A523/) (read 2026-12-04). Exact × 20: [Accu SEBFB-M10-20-A2](https://www.accu.co.uk/full-thread-hexagon-bolts/393044-SEBFB-M10-20-A2), £1.00 (head 6.69) but £34.95 shipping | **× 25 modelled** (b8131f8, `bay17.py`): 25 mm shank, tip 4.2 mm clear of `w_p3`; `assembly_v17.py` step 5 (the 2151 drops over it) CLEAN in full run pe11 ✓ |
| J6 | Hex nut M8 | DIN 934 / ISO 4032, A2, 13 AF, 6.5 high | node A 1, node B 1 | 2 | 4 | 0.17 each | 0.68 | [Bolt Depot #4778](https://boltdepot.com/Product-Details?product=4778) |  |
| J7 | Hex nut M10 | DIN 934, A2, 17 AF, 8 high | 5191 mount | 1 | 2 | 0.32 each | 0.64 | [Bolt Depot #4779](https://boltdepot.com/Product-Details?product=4779) |  |
| J8 | Thin (jam) nut M10 | DIN 439 / ISO 4035, A2, 17 AF, 5.0 high (read) | 2151 mount (D19: under the SB175) | 1 | 2 | 0.34 each | 0.68 | [Bolt Depot #13574](https://boltdepot.com/Product-Details?product=13574) |  |
| J9 | Hex nut M6 | DIN 934, A2, 10 AF, 5.2 high | Z-strap foot | 1 | 3 | 0.11 each | 0.33 | [Bolt Depot #4776](https://boltdepot.com/Product-Details?product=4776) |  |
| J10 | Flat washer M8 | DIN 125, A2 | node A 1, node B 1 | 2 | 4 | 0.08 each | 0.32 | [Bolt Depot #4518](https://boltdepot.com/Product-Details?product=4518) |  |
| J11 | Flat washer M6 | DIN 125, A2 | Z-strap foot | 1 | 3 | 0.06 each | 0.18 | [Bolt Depot #4516](https://boltdepot.com/Product-Details?product=4516) |  |
| J12 | ~~Serrated flange nut M8~~ | **supplied by Sensata:** the GV14 drawing (Rev 28-Apr-2022 p. 3, "Upright Mount Power Connection") lists "Stainless M8x1.25 flanged nut", 10 N·m max | GV141BAX studs T1, T2 | 2 | 0 | — | 0.00 | if missing on receipt: [Bolt Depot #12010](https://boltdepot.com/Product-Details?product=12010), 0.44 each | model nut is 8.0 high, Ø17 flange ⚠️ Sensata gives neither: measure on receipt; the Ø19 relief needs flange ≤ Ø18.5 |
| J13 | Disc spring M6 / ¼" | DIN 6796, 6.4 ID × 14 OD × 1.5, h 2.0 | SB175 studs 2 (¼-20, 6.35 fits 6.4 ID) + Z-strap foot 1 | 3 | 3 | 3.63 pack of 25 | 3.63 | [McMaster 91477A161](https://www.mcmaster.com/91477A161/) | 18-8 stainless ✓ (read, review m3) |
| J14 | Disc spring M8 | DIN 6796, 8.4 ID × 18 OD × 2.0, h 2.6 | GV14 studs T1/T2 (audit M4), under the flange nut on the copper; **the bay-plate relief is in the model** (`bay17.py` g10_bay holes at T1/T2 r 9.5 = Ø19, 2026-12-03), so nut + disc bear on copper and the G10 is out of the clamp | 2 | 2 | 3.59 pack of 10 | 3.59 | [McMaster 91477A181](https://www.mcmaster.com/91477A181/) (Accu HBW-M8-A2 same dims, see Ordering plan) | **stud length now from Sensata's own drawing** (Rev 28-Apr-2022 p. 3): the stud is not dimensioned; scaled against the 72.5 and 55.7 dims at 600 dpi it stands **15.9 mm** above the terminal face (the model's 15.7 was a coarser scale), and the barrier (72.5 − 55.7 = 16.8) is taller, so 16.8 is a hard upper bound. Stack Cu 3.175 + disc 2.0 (flat) + nut 8.0 = 13.2 → **2.5–2.7 mm past the nut** (2 pitches); at the drawing's −0.5 mm tolerance still 2.0 mm ✓ |
| J15 | Flat washer ¼" SAE | 18-8, 9/32 ID × 5/8 (15.9) OD, as modelled | SB175 180BBS studs | 2 | 4 | 0.07 each | 0.28 | [Bolt Depot #2947](https://boltdepot.com/Product-Details?product=2947) |  |
| J16 | Nylon-insert lock nut ¼-20 | 18-8 | SB175 180BBS studs | 2 | 4 | 0.16 each | 0.64 | [Bolt Depot #2554](https://boltdepot.com/Product-Details?product=2554) | height 7.6–8.3 mm (read, ASME B18.16.6) vs 6.0 modelled ✓: the stud tip is fixed and still clears deck 1 by 5.95; nut bottom 13 mm above deck 1. Use C10 anti-seize (stainless nylocs gall) |

### Module

| # | Item | Spec | Used at | Need | Buy | Unit (USD) | Line (USD) | Supplier | |
|---|---|---|---|---|---|---|---|---|---|
| M1 | Split lock washer M6 | DIN 127, A2 | cell terminal nuts (Docan supplies the M6 nuts), 8 cells × 2 | 16 | 20 | 0.07 each | 1.40 | [Bolt Depot #4813](https://boltdepot.com/Product-Details?product=4813) | ⚠️ audit M5 prefers serrated-flange nuts or Nord-Lock (BD 27179, 4.01 each = 64 USD for 16); Docan nut torque still unknown |
| M1b | Flat washer M6 | DIN 125, A2, 6.4 × 12 × 1.6 | under each M1 split washer on the cell nuts (24 Dec): the bars' 9.6 mm slots leave the split washer only the slot's sides | 16 | 20 | USD 0.06 each | | Bolt Depot |  |
| M2 | Nylon-insert lock nut M6 | DIN 985, A2, 10 AF, 6.0 high (read; same as the modelled rear ISO 7042) | module rods, both ends (one nut type, torque.md; greased rod: C10) | 8 | 10 | 0.11 each | 1.10 | [Bolt Depot #4795](https://boltdepot.com/Product-Details?product=4795) | rear end was ISO 7042 all-metal in the model; same height |
| M3 | Button head M4 × 20 | ISO 7380, A2, hex socket | module hold-down, up from under the shell | 4 | 6 | 0.13 each | 0.78 | [Bolt Depot #6626](https://boltdepot.com/Product-Details?product=6626) |  |
| M4 | Thin (jam) nut M4 | DIN 439 / ISO 4035, A2, 7 AF, **2.2 high (read: 1.95–2.20)** | end-plate captive pockets: hold-down 4 + deck-1 standoffs 4 (model) [+ 4 T-nuts in §3a] | 8 | 15 | 0.05 each | 0.75 | [Bolt Depot #13570](https://boltdepot.com/Product-Details?product=13570) | model has 8 pockets (tnuts.stl), §3a says 12: covered either way |
| M5 | Hex standoff M4 M-F 24 mm | RAF M2159-4007-S-28, zinc-plated steel, 6 AF, male 9.5 mm | deck-1 standoffs into the end-plate nuts. 24 not 25 since 24 Dec (independent review, MAJOR 2): with shims M6 the deck can go 1.5 mm down or up to suit the real pole height | 4 | 5 | CAD 1.79 each at 5 (24 Dec) | CAD 8.95 | [DigiKey](https://www.digikey.ca/en/products/detail/raf-electronic-hardware/M2159-4007-S-28/10073398) | in stock, 24 Dec |
| M5b | Hex standoff M4 M-F **22 mm**, same series as M5 | **aluminium**, RAF M2157-4007-AL (1772-1635-ND), 6 AF; 1.0 N·m max (a stainless one costs CAD 10.21 each) | only if the real cell poles are about 3.4 mm high (Chris's photos suggest it, EVE's sheet says 5.0): then the 24 mm ones can't let deck 1 down far enough. Bought with M5 so the dry fit in README step 2 never stops for a part | 0 or 4 | 4 | CAD 1.70 each | | DigiKey |  |
| M6 | Shim washer 4 × 8 × 0.5 | DIN 988, spring steel, ID 4 (+0.03/+0.4), OD 8, 0.5 −0.05/0 | three under each 24 mm deck-1 standoff (model is 25.5); 0 to 6 each at the dry fit (README step 2) | 12 | 50 (pack) | 6.34 / 50 | 6.34 | [McMaster 98055A088](https://www.mcmaster.com/98055A088/) (read 2026-12-04) |  |
| M6b | Shim washer 4 × 8 × 0.2 | DIN 988 | fine steps between two 0.5 mm shims at the deck-1 dry fit | 0 to 4 | 12 | USD 6.03 for 50 | | [McMaster 98055A086](https://www.mcmaster.com/98055A086/) |  |
| M7 | Button head M4 × 12 | ISO 7380, A2 | deck-1 screws 4 (the relay bracket screw is gone, MB-48; PE / IMD moved to S13, M4 × 14) | 4 | 6 | 0.09 each | 0.54 | [Bolt Depot #6624](https://boltdepot.com/Product-Details?product=6624) |  |

### Decks, bay, BMS, converters

| # | Item | Spec | Used at | Need | Buy | Unit (USD) | Line (USD) | Supplier | |
|---|---|---|---|---|---|---|---|---|---|
| D1 | Hex standoff M4 F-F 25 mm, nylon | Keystone 25535, nylon 6/6, 6 AF | deck 1 → bay plate (model has **5**, §3a says 4) | 5 | 6 | 1.25 each | 7.50 | [DigiKey](https://www.digikey.com/en/products/detail/keystone-electronics/25535/1532207) |  |
| D2 | Pan head M4 × 12, nylon | nylon 6/6, Phillips | bay standoffs bottom 5 + deck-2 posts bottom 4 (nylon chosen, audit m3) | 9 | 11 | 0.22 each | 2.42 | [Bolt Depot #21905](https://boltdepot.com/Product-Details?product=21905) |  |
| D3 | Pan head M4 × 10, nylon | nylon 6/6, Phillips | bay top 5 + deck-2 top **3** (the 4th post screw is stainless, D15, MB-48) | 8 | 10 | 0.20 each | 2.00 | [Bolt Depot #21903](https://boltdepot.com/Product-Details?product=21903) |  |
| D4 | Hex standoff M4 F-F 50 mm, nylon | Davies SH1003-J, nylon + brass insert, 8 AF | deck-2 posts | 4 | 5 | 0.99 each (5+) | 4.97 | [DigiKey](https://www.digikey.com/en/products/detail/davies-molding-llc/SH1003-J/9918923) |  |
| D5 | Flat washer M4 | DIN 125, A2, 0.8 thick | deck-2 posts 2 each (8) + plate screws 14 | 22 | 27 | 0.05 each | 1.35 | [Bolt Depot #4514](https://boltdepot.com/Product-Details?product=4514) |  |
| D6 | Hex standoff M3 F-F 45 mm, nylon | Essentra CBTS150A, all nylon, 5.5 AF | BMS posts (H201–H204) | 4 | 5 | 1.62 each (5+) | 8.11 | [DigiKey](https://www.digikey.com/en/products/detail/essentra-components/CBTS150A/4104550) | in stock, enough for 5 (closed); ⚠️ thread depth unread (audit m4): M3 × 8 tops (D7) need only 6.4 mm |
| D7 | Pan head M3 × 8, nylon | Würth 97790803111 | BMS posts bottom 4 (into deck 2) + BMS top H202–H204 3 (×8 not ×10, review m10: 6.4 mm into the post; D8 merged here) | 7 | 10 | 0.26 each | 2.60 | [DigiKey](https://www.digikey.com/en/products/detail/würth-elektronik/97790803111/10056388) | buy 10: cheaper than 9 at DigiKey's 10 break (digikey.ca cart 2026-12-04) |  |
| D9 | Button head M3 × 8 | ISO 7380, A2 | BMS H201 (metal, with the chassis ring; ×8 not ×10, review m10: 7.2 mm into the post) + **inverter 3** (the three Ø3.5 holes, through a 3 mm spacer into the M3 threads in deck 2) + **inverter earth corner 1** (Ø5.5 hole, M3 washers S5 above and below) | 5 | 8 | 0.06 each | 0.48 | [Bolt Depot #7219](https://boltdepot.com/Product-Details?product=7219) |  |
| D10 | Button head M3 × 5 | ISO 7380, A2 | flex taps 5 + charger side 2 (−y brackets only; review m1); the inverter's four moved to D9 (24 Dec) | 7 | 11 | 0.06 each | 0.66 | [Bolt Depot #18787](https://boltdepot.com/Product-Details?product=18787) | ⚠️ MEAN WELL max screw penetration unread; inverter-base head gap over the charger (audit M3) still open |
| D11 | Button head M3 × 16 | ISO 7380, A2 | charger feet (×14 not stocked; 16 gives ≈ 4 mm past the nyloc) | 2 | 4 | 0.07 each | 0.28 | [Bolt Depot #7222](https://boltdepot.com/Product-Details?product=7222) |  |
| D12 | Nylon-insert lock nut M3 | DIN 985, A2 | charger feet 2 | 2 | 5 | 0.07 each | 0.35 | [Bolt Depot #4792](https://boltdepot.com/Product-Details?product=4792) |  |
| ~~D13~~ | ~~Nylon-insert lock nut M4~~ | — | **dropped 2026-12-19 (MB-48):** the relay wall mount (nylon spacer, wing nut, bracket nyloc) is deleted | 0 | 0 | — | 0.00 | — |  |
| D15 | Button head M4 × 12, stainless | ISO 7380, A2: the same part as M7, no separate purchase (24 Dec; was a pan head never looked up and missing from the cart) | **charger relay ear** (MB-48): clamps the relay ear to the deck-2 post at (−132, −6), into the post's brass insert; replaces the nylon D3 screw there (README step 9a). If TE's ear hole (size not published ⚠️) is wider than the Ø7.6 head can cover, add a spare D5 washer | 1 | 0 | in M7 | 0.00 | in M7: the cart has 7 of #6624, 5 are used |  |
| ~~D14~~ | ~~Internal-tooth lock washer M3, DIN 6797 J~~ | dropped 2026-12-07 | teeth cut the flex ring's 35 µm ENIG pad (pcb, layout-guidelines §15): the flex taps use the bare ISO 7380 head (torque.md) | 0 | 0 | – | 0.00 | ~~Bolt Depot #7128~~ | removed from the cart |

### Shell, lid, front

| # | Item | Spec | Used at | Need | Buy | Unit (USD) | Line (USD) | Supplier | |
|---|---|---|---|---|---|---|---|---|---|
| S1 | Button head M4 × 6 | ISO 7380, A2 | front + rear plates into the tapped body tabs, all 14 (×6 not ×8: 3.175 + 0.8 + 1.6 = 5.6, so 0.4 past; ×8 poked 2.4 mm inside, review m9). The former PE / IMD screws are plain since the PE bond studs (2026-12-04). Plus 1 (24 Dec): C14's second ring into the M4 thread in the − rail (`screw_nodeC`) | 15 | 17 | 0.08 each | 1.36 | [Bolt Depot #6620](https://boltdepot.com/Product-Details?product=6620) |  |
| S2 | Thin hex nut M4 × 0.7 | ISO 4035 / DIN 439 B, zinc-plated steel class 04, 7 AF, 2.2 high (McMaster page: "Specifications met DIN 439B, ISO 4035") | the front-plate and lid PE studs (SCS FH-M4-12 × 2; the lid one since MB-47), over the S19 spring washer; 1.6 N·m. Steel, not A2 (an A2 nut can gall on the stainless stud). The lock is the S19 washer (review-pebond5 M1; history: DIN 985 nyloc, then ISO 4032 + DIN 6797 J, then a DIN 980V all-metal lock nut with no elastic element) | 2 | 100 (pack) | 3.68 USD / 100 | 3.68 USD | [McMaster 90695A035](https://www.mcmaster.com/90695A035/) (read 2026-12-04) | worst case past it 2.38 mm (h 2.2, PEM L − 0.4) |
| S19 | Conical spring washer M4 | DIN 6796, 18-8, ID 4.3, OD 9.0, thk 1.0, overall ht 1.3 | front-plate PE stud (between the F2 ring and the S2 nut) and the lid PE splice stud (over the TE 35605 ring, MB-47), concave to the ring: keeps the clamp through coat creep and tongue embedding (review-pebond5 M1); plus C14's second ring on the − rail (24 Dec) | 3 | 25 (pack) | 2.12 USD / 25 | 2.12 USD | [McMaster 91477A141](https://www.mcmaster.com/91477A141/) (DIN 6796, read 2026-12-04) | flat load ≈ 3.8 kN for spring steel (fasten.it ⚠️), 18-8 lower ⚠️ not published |
| S3 | ~~Internal-tooth lock washer M4, DIN 6797 J~~ | dropped by review-pebond4 M1 (the front-stud lock is now the S2 nut) | — | 0 | 0 | — | — | — |  |
| S4 | Button head M3 × 6 | ISO 7380, A2 | lid to body clinch nuts | 6 | 8 | 0.06 each | 0.48 | [Bolt Depot #7218](https://boltdepot.com/Product-Details?product=7218) |  |
| S5 | Flat washer M3 | DIN 125, A2 | lid screws (Ø4.5 float holes) 6 + inverter's Ø5.5 earth corner hole, above and below 2 | 8 | 12 | 0.05 each | 0.60 | [Bolt Depot #4513](https://boltdepot.com/Product-Details?product=4513) |  |
| S6 | Button head M3 × 12 | ISO 7380, A2 | LED board through diffuser into the standoffs | 4 | 6 | 0.07 each | 0.42 | [Bolt Depot #7221](https://boltdepot.com/Product-Details?product=7221) |  |
| S7 | Hex standoff M3 M-F 10 mm | Würth 971100324, brass Ni, 5.5 AF, male 6 mm (≤ 7.95 tap depth ✓) | LED standoffs into the end-plate M3 taps | 4 | 5 | 0.61 each | 3.05 | [DigiKey](https://www.digikey.com/en/products/detail/würth-elektronik/971100324/9488623) |  |
| S8 | Round spacer 3 mm, nylon | Bivar 9908-3MM, 3.18 ID × 4.78 OD (was Harwin R30-6700394, 3.2 × 5.0: backordered to 24-Feb-2027 on digikey.ca, 2026-12-24) | LED board → diffuser (led_spacers) 4 + under the inverter 4 | 8 | 10 | CAD 0.112 each | CAD 1.12 | [DigiKey](https://www.digikey.ca/en/products/result?keywords=9908-3MM) | sold as a #4 spacer; the M3 screw (3.0 max) passes the 3.18 hole; hole tolerance not read ⚠️ |
| S9 | Fan screw **M5 × 10 thread-forming screw for plastic, Phillips pan, 18-8** (the fan maker's own size: M5 self-tapping pan head) | McMaster: M5, approx. pitch 2.24 mm (PT-type 30° plastic thread, "comparable to PT screws"), "Tapping Screw Type Designation TRS", blunt tip, head Ø8.8 × 3.32, length under the head 10, drill 0.159" (4.04) for plastic; ⚠️ thread major not stated (M5 nominal 5.00, 4.85–5.00 assumed). **Same Sky CFM-80CF datasheet (09/12/2024, rev 1.04, p. 5, re-read 2026-12-04):** CFM-8015CF takes an **M5 self-tapping pan head, JIS B1122 type 2, 7.5 kgf·cm (0.74 N·m)**; holes 4 × Ø4.50 ± 0.3; flange 3.00 ± 0.2; PBT frame (p. 6: M4.8 into Ø4.3 on the 8020). Radial bite in the nominal Ø4.5 hole: 0.18–0.25 mm, the maker's 0.25 (the #10 gave 0.06–0.15, the #12 0.39–0.48: review-pebond6 M1, pebond7 MINOR 1); at the hole tolerance 0.03 (Ø4.8) to 0.40 (Ø4.2), the same as the maker's own pairing. Plate side: coated Ø6.0 hole ≈ 5.74 ≥ 5.00 + 0.74; head Ø8.8 bears on the plate. Stack 3.175 plate + 3.0 flange = 6.2 → 3.8 mm past (10 long; model shank 7.0 past the plate inner face, so inside the modelled envelope), into the hollow corner, clear of the blades. Checked by `fasteners17.py` bought-part interface (bite in Ø4.5 within 0.25 ± 0.10; the #10, #12 and a #8 planted, all FAIL) | fan (bom.md P4), from outside through the Ø6.0 plate holes | 4 | 25 (pack) | 11.90 / 25 | 11.90 | [McMaster 99461A977](https://www.mcmaster.com/99461A977/) (read 2026-12-04, in the McMaster order) | ✓ Ø6.0 holes in the DXF: `plate_rear.dxf` 4 × Ø6.000 at (±35.75, 234.25 / 305.75), keyed by position in `fasteners17.py`. Not Mechatronics CS-1 (flat head) |
| S10 | Button head M3 × 10 | ISO 7380, A2 | Schurter 6100-3 inlet flange, inside mount (MB-23, README step 17): 1.6 lid + 2.5 flange + 0.8 washer + 2.4 nut = 7.3 → 2.7 past (5.4 pitches) | 2 | 4 | 0.06 each | 0.24 | [Bolt Depot #7220](https://boltdepot.com/Product-Details?product=7220) |  |
| S11 | Split lock washer M3 | DIN 127, A2 | 6100-3 inlet nuts (Schurter's hardware stack, 0.4 N·m) | 2 | 4 | 0.07 each | 0.28 | [Bolt Depot #4810](https://boltdepot.com/Product-Details?product=4810) |  |
| S12 | Hex nut M3 | DIN 934, A2, 5.5 AF | 6100-3 inlet | 2 | 4 | 0.07 each | 0.28 | [Bolt Depot #4773](https://boltdepot.com/Product-Details?product=4773) |  |
| ~~S13~~ | ~~Button head M4 × 14~~ | — | **dropped 2026-12-04:** the PE lug and IMD ring moved from plate screws to bare PE bond studs; those two screws are S1 now | 0 | 0 | — | 0.00 | — |  |
| S14 | Button head M3 × 4 | ISO 7380-1, A2 (dk 5.7, k 1.65, 2.0 hex) | PE bonds with **one** ring, into SCS S-M3-0 clinch nuts (head inward): walls (body B ×2, body A ×1) + rear plate +y; tip 0.8 mm inside the wall outer face (with the S15 spring washer at free height; was 0.3 with the tooth washer). Engages the nut's whole 2.27 mm thread (PEM T 1.5 + A 0.77) = 4.5 pitches: **below the in-house 1 d rule, accepted** (D58 exception, PEM-rated joint carrying only its own clamp) | 4 | 100 (one pack) | USD 5.50 / 100 | USD 5.50 | [McMaster 92095A471](https://www.mcmaster.com/92095A471/), 18-8, ISO 7380 (was RobotShop) **Receiving inspection: reject any screw with L > 4.24 mm** (calipers, under the head to the tip): at worst-long the BF / BR / AR tips sit only 0.26 mm inside the wall's outer face (review-pebond6 NOTE 5), and a seller part has no ISO 7380 length tolerance. Bulk fallback: Aspen ME125-305X4, box of 900, $186.00 USD (review-pebond2 MINOR 4) | **bag and label "PE bond, M3 × 4"**: an M3 × 6 (S4) in a wall pokes 1.2 mm out (was 1.7), into the lid skirt |
| S16 | Button head M3 × 5 | ISO 7380, A2 (same part as D10) | PE bond with **two** rings: rear plate −y (IMD ring + body-A jumper) into the S-M3-0 clinch nut; tip 2.2 mm inside the 3.175 plate's outer face (S15 spring washer), whole 2.27 mm nut thread engaged. Was M4 × 5 / M4 × 4 into F-M4-2 flush nuts until review-pebond M2 | 1 | 2 | 0.06 each | 0.12 | [Bolt Depot #18787](https://boltdepot.com/Product-Details?product=18787) (MB-24, 2026-12-04: replaces the Aspen ME125-305X5 bag of 300 at 45.14) | bag and label "PE bond, M3 × 5"; ⚠️ head dk 5.7 / k 1.65 as D10, measure on receipt |
| S17 | Ring terminal, PE splice (`lid_pe_ring`, on the lid since MB-47) | TE 35605, 12–10 AWG class (5,180–13,100 CM), #8 / M4 stud, insulation entry up to 7.62 mm (pcb rev S); tongue 1.02 ± 0.05, width 9.53, hole 4.34 (TE C-35605 rev F, read by pcb) | PE splice on the lid FH-M4-12 stud (167.5, 60): 4 × 18 AWG (inlet PE, outlet G, A1's PE, chassis lead) (3.3 mm²) in one barrel (review-pebond2 MINOR 5); harness vendor crimps it (W1); this line is the spare | 1 | 2 | 2.45 CAD each | 4.90 CAD | [DigiKey Canada, TE 35605](https://www.digikey.ca/en/products/detail/te-connectivity-amp-connectors/35605/293063) (in stock, CAD 2.45, DigiKey API 2026-12-04) | replaces the Molex part rejected by pcb rev S (insulation entry too small for 4 × 18 AWG). Worst-case thread past the stud nut with it: 2.38 mm (S19 + S2 at h max, PEM L − 0.4; tower17.stud_past) |
| S18 | Ring terminal, uninsulated #8 (`pe_ring_F1`, `pe_ring_F2`) | Panduit P18-8R-C, 22-18 AWG, #8 stud (hole 4.3), A 18.0, M 14.0 ± 0.76, barrel Ø3.56, 0.8 tin-plated copper (Panduit drawing A41263 rev 07) | front-plate FH-M4-12 stud: F1 the chassis lead `w_a3_pe_ch` (MB-47), F2 the `w_pe_bf` front end; Chris crimps both (C17 home build, MB-44) | 2 | 4 | 0.68 USD each (DigiKey API 2026-12-04, in stock) | 2.72 | [DigiKey P18-8R-C](https://www.digikey.com/en/products/result?keywords=P18-8R-C) | replaces the insulated PN18-8R-C on this end (its rigid sleeve ended 17.6 mm out, over the light pipe); bare barrel at PE potential inside the earthed shell |
| S15 | Conical spring washer M3 | DIN 6796, 18-8, ID 3.2, OD 7.0, thk 0.6, overall ht 0.9 | wall + rear-plate PE bonds under the M3 × 4 / × 5 heads (the lid stud took one until MB-47; it is M4 now, S19): keeps clamp through ring creep (review-pebond4 M1; was a DIN 6797 J M3 tooth washer). Concave side toward the ring | 5 | 100 (pack) | 4.97 USD / 100 | 4.97 USD | [McMaster 91477A121](https://www.mcmaster.com/91477A121/) (DIN 6796 table read 2026-12-04) | engagement with it at free height: 2.30 of the nut's 2.27 mm (M3 × 4, one ring); tip 0.8 inside the wall's outer face; flattened (0.6) the tip goes 0.3 deeper, still inside |

### Tools and build stand (bought once; NOT in the part total above, review-pebond3 MINOR 5 / M1)

| # | Item | Spec | Used at | Need | Unit | Supplier | |
|---|---|---|---|---|---|---|---|
| T1 | Torque screwdriver 0.1–1.2 N·m | Multicomp Pro MP014810, ±6 % (24 Dec; T1 and T3 replace the two Wihas: the 36850 has a 9-week lead and the pair costs CAD 663 against 299) | every small torque: S-M3-0 bonds and lid screws 0.4, H201 0.5, flex taps 0.55 (0.6 maximum), plate screws 1.0 | 1 | CAD 145.45 | [Newark 12AM8833](https://canada.newark.com/multicomp-pro/mp014810/torque-screwdriver-hex-drive/dp/12AM8833) | in stock, 24 Dec; handle Ø36 × 180 |
| T2 | Hex bits 2.0 and 2.5 mm, ¼″ hex shank | 50.8 mm long, set of 10 | with T1; tape the bit and the driver's bare nose near live bars | 1 set | CAD 11.99 | Princess Auto | the tool check models the whole bit as Ø7.4 |
| T3 | Torque screwdriver 1–6 N·m | Multicomp Pro MP014811, ±6 % (24 Dec) | module rod nuts (running torque + 1.0, README 0c), both FH-M4-12 stud nuts 1.6 N·m | 1 | CAD 153.47 | [Newark 12AM8834](https://canada.newark.com/multicomp-pro/mp014811/torque-screwdriver-hex-drive/dp/12AM8834) | in stock, 24 Dec, few left; handle Ø36 × 195 |
| T4 | ~~¼″ bit holder~~ | **not needed** | | 0 | — | — | |
| T5 | 7 mm deep socket ¼″ + ¼″ hex → ¼″ square adaptor | McMaster 7195A42 (hex depth 9.5 mm; the stud needs 7.4) + any adaptor | front and lid stud nuts | 1 + 1 | USD 11.48 + CAD 2.99 | [McMaster](https://www.mcmaster.com/7195A42/), Princess Auto | |
| T6 | 5.5 mm 1/4″ nut bit | any 1/4″ hex nut setter 5.5 mm | not needed since MB-47 (the lid stud is M4: T5's 7 mm socket) | 0 | ⚠️ | — |  |
| T7 | Hex L-keys 2.0 and 2.5 mm | ISO 2936 (2.5: short leg ≈ 18 ⚠️; 2.0: ≈ 15 ⚠️) | 2.5: module hold-downs from below (35.8 mm under the heads on the stand); 2.0: LED panel screws in the 32 mm gap to the parked front plate | 1 each | — | any |  |
| T8 | M3 × 0.5 hand tap + T-handle tap wrench | **T-handle ratchet tap wrench (M3–M8) with 5 metric HSS plug taps M3–M8** (Amazon.ca ASIN B077HTXVR1; covers the M3 for bus_A and an M4 to chase powder coat out of the body-half M4 taps). Better single tap if wanted: HARFINGTON M3 × 0.5 6542 cobalt HSS TiCN plug tap, straight flute, ASIN B0DMSPF9GL, CAD 10.59 (still needs a wrench) | README step 00: hand-tap the 3 bus_A Ø2.6 sense holes M3 (SCS won't tap parts < 1 in wide, MB-31), with cutting fluid | 1 | **CAD 16.47** (Amazon.ca search listing, read 2026-12-04 ⚠️ product page not read; Bolt Depot sells no taps) | [Amazon.ca B077HTXVR1](https://www.amazon.ca/dp/B077HTXVR1) | cutting fluid: any tapping fluid or light machine oil (a few drops) ⚠️ not bought; 24 Dec: bought instead as the Princess Auto tap and die set (M3 and M4, CAD 39.03), with a spare M3 tap from KMS (CAD 5.99) and cutting fluid (CAD 5.99); skip if Chris has them |
| T9 | Torque wrench 4–10 N·m, with 10, 13, 16 and 17 mm sockets (10 mm also deep, for nuts on long studs) and a 7/16″ one (SB175 ¼-20 nuts) | click type, ¼″ or ⅜″ drive, reads 4.0, 7.5, 7.9, 8.0 and 8.47 N·m | cell nuts, Z-strap, nodes A and B, GV14, 5191 / 2151, SB175: T3 ends at 5.0 N·m (fit review 24 Dec, MAJOR 5) | 1 | CAD 39.99 + sockets 62.97; 7/16″ USD 6.70 | [Princess Auto, 2.3 to 22.6 N·m](https://www.princessauto.com/en/product/pa1000002866-torque-wrenches-with-carbon-steel-tubing/PA1000002866/9241902), [McMaster 5543A28](https://www.mcmaster.com/5543A28/) | Chris may own one |
| T10 | Insulation tester, 500 V DC | Multicomp 72-9400A, reads to 5 GΩ | README steps 0a and 17 (i) | 1 | CAD 93.58 | [Newark 88AK1228](https://canada.newark.com/multicomp-pro/72-9400a/insulation-resistance-tester-100v/dp/88AK1228) | in stock 24 Dec; not needed if Chris can borrow one |
| T11 | Bench supply, ≥ 10 A current-limited, 12 V | bond tests at 10 A; inverter and BMS on the bench | README steps 9, 16, 17 | 1 | CAD 317.43 | [Korad KA3010D, DigiKey](https://www.digikey.ca/en/products/detail/sra-soldering-products/KA3010D/10709965), 0–30 V, 0–10 A, 110 V mains; separate shipping | in stock 24 Dec; Chris may own one. Not Newark 72-2925: 230 V input |
| T12 | ¼″ (6.35 mm) round file, McMaster 4233A18 (a 7 mm file does not enter the 6.6 mm slots); safety glasses; tape for tool shafts | | busbar slots; every step with the cells in | 1 each | USD 10.09, CAD 5.99, CAD 1.99 | [McMaster 4233A18](https://www.mcmaster.com/4233A18/), Princess Auto | |
| T13 | Plug-in GFCI adaptor | 120 V, 15 A | **only if** the inverter's neutral is tied to earth (README step 9 check) | 0 or 1 | CAD 26.99 ⚠️ search result | Home Depot | decide after the check |
| BS1 | Build blocks | 2×4 offcut laid flat, 38 × 89 × 250 mm ⚠️ nominal | under the shell floor at x ±90, steps 0b to after step 4 | 2 | — | lumber offcut |  |
| BS2 | Round spacer #8 × 1-1/4″ aluminium | Keystone 435: L 1.250 (31.75), ID 0.178 (4.52), OD 0.232 (5.89) (DigiKey API 2026-12-04; Keystone catalog M75 p. 86 K75p86.pdf: #8 I.D. .176, O.D. .232) | parking each plate 32.55 mm out on its two bottom tab screws (with F4 under the plate), 0b → 1b (rear) / 4 (front); 2 per plate | 4 (buy 6) | 0.64 CAD (digikey.ca cart 2026-12-04) = 3.84 CAD | [DigiKey 36-435-ND](https://www.digikey.ca/en/products/detail/keystone-electronics/435/316184) | the M4 passes the 4.52 bore ✓ |
| BS3 | Button head M4 × 40 | ISO 7380, A2 | parking screws (3.175 plate + 0.8 washer + 31.75 spacer + 1.6 tab: 2.7 mm past the tab, in the swept-clear bottom tabs) | 4 (buy 4) | 0.25 USD each = 1.00 USD | [Bolt Depot #6630](https://boltdepot.com/Product-Details?product=6630) (read 2026-12-04) | not left in the pack |
| BS4 | Flat washer M4 | DIN 125 A2 (same M4 dims as ISO 7089: d1 4.3, d2 9, h 0.8) | between each parked plate and its spacer: the spacer's 5.89 OD has only a 0.2 mm land on the Ø5.5 plate hole (review-pebond4 MINOR 5) | 4 (buy 4) | 0.05 USD each = 0.20 USD | Bolt Depot #4514, merged with D5 (27 + 4 = 31 in the cart) | not left in the pack |

### Bench consumables

| # | Item | Spec | Used at | Need | Buy | Unit (USD) | Line (USD) | Supplier | |
|---|---|---|---|---|---|---|---|---|---|
| C1 | Solder sleeve (**bought: in the DigiKey cart × 10** to clear the CAD 100 free-shipping line, which makes the order CAD 5.22 cheaper than without them; Chris can still solder + heat-shrink instead) | TE Raychem CWT-9002 (0.105", 22 AWG); CWT-9001 if the GV14 leads are 24 AWG | C04 GV14 coil splice: 2 used + 8 spare | 2 | 10 | 1.034 CAD each (10+, digikey.ca 2026-12-04) | 10.34 CAD | [DigiKey CWT-9002-ND](https://www.digikey.com/en/products/detail/te-connectivity-raychem-cable-protection/CWT-9002/573480) | ⚠️ not yet in the grand total |
| C2 | Threadlocker, medium | **Loctite 243** Blue, 6 mL tube (Loctite 1330799; rated for inactive metals such as A2 without primer; 242 needs 7649 primer on stainless, review m7 ⚠️ from memory) | DIN 439 captive nuts, hold-down. **Not** on the flex tap screws (current path) | 1 | 1 | CAD 17.95 | 12.58 | [Amazon.ca, Loctite 1330799 243 6 mL](https://www.amazon.ca/s?k=loctite+243+10ml) (read 2026-12-04, free delivery) | Home Depot Canada has no 243; Canadian Tire has 242 only; DigiKey 10 mL is MOQ 5. Buy from the Loctite-sold offer (counterfeit risk on marketplace sellers) |
| C3 | Polyimide tape ½" (**Chris has Kapton: don't buy**, MB-24 2026-12-04) | Bertech PPTA-1/2, 36 yd | bus_A edge under the flex, flange-bolt heads (README step 1), inner and outer pocket windows on the end plates (strips; C4 dropped); replaces bom.md P23's tape | 1 | 0 | — | 0.00 | on hand |  |
| C5 | Cable tie 4" (100 mm), 18 lb | Panduit PLT1M-C, natural nylon 6/6, UL | 20 modelled ties + bundle ties; replaces the tie part of bom.md P25 | 20 | 50 | 0.22 each (25+) | 11.10 | [DigiKey](https://www.digikey.com/en/products/detail/panduit-corp/PLT1M-C/280033) |  |
| C7 | Joint compound for bare copper | oxide-inhibiting compound: Gardner Bender Ox-Gard OX-100B, 1 oz | Z-strap foot (audit A6) and other bare-copper faces, thin film | 1 | 1 | CAD 5.37 | 3.76 | [Home Depot Canada, OX-100B](https://www.homedepot.ca/search?q=anti-oxidant%20compound) (SKU 1000103601, read 2026-12-04, free delivery) | ⚠️ GB markets it for Al and Cu connections; composition (zinc-particle?) not read; fallback Panduit CMP-100 or NO-OX-ID A-Special. Not the silicone dielectric grease |
| C8 | Fast-set epoxy | any 5-minute two-part epoxy (MG Chemicals 8332-25ML was the pick, but digikey.ca will not ship it to Canada: "Due to restrictions, we are unable to add this item", 2026-12-04) | bead round the 3 hex heads in the bay-plate pockets (README) | 1 | 1 | ≈ 8.00 est. | 8.00 est. | local hardware store (Canadian Tire etc.) | ⚠️ price not read; was 30.49 (DigiKey) in the grand total |
| C9 | Scotch-Brite pad + isopropyl alcohol | bench | clean copper faces before assembly | 1 | 1 | 8.00 est. | 8.00 | local hardware | ⚠️ estimate |
| C10 | Anti-seize | MRO Solutions 1000, 8 oz brush-top can (Bolt Depot: "particularly suitable for stainless"; the 2000 is the copper one) | module rods into the A2 nylocs (torque.md "greased rod"), SB175 ¼-20 nylocs. **Not** on Cu–Cu joints (C7) | 1 | 1 | 15.90 can | 15.90 | [Bolt Depot #18793](https://boltdepot.com/MRO_solutions_1000_anti-seize) | ⚠️ composition not read (copper-free assumed from the range) |
| C11 | Heat-shrink, 3:1, 1/4″ | **Qualtek Q2-F3X-1/4**, thin-wall polyolefin, no adhesive liner (Qualtek datasheet, read by pcb 2026-12-20), expanded ≥ 6.4 mm, recovered ≤ 2.0 mm, wall ≥ 0.65, 600 V, −55 to 135 °C, UL E236137 ⚠️ (Qualtek Q2F3X datasheet, undated ⚠️) | over the outlet L and N solder lugs and their first 10 mm of lead, 15 mm pieces (README step 17c, MB-47) | 2 | 1 (48 in) | 2.44 USD | 2.44 | [DigiKey Q2F3X014B-ND](https://www.digikey.com/en/products/result?keywords=Q2F3X014B) (in stock, read 2026-12-19) | runner-up Alpha F3211/4 |

**Overlap with bom.md:** C3 replaces P23's tape (10.00 est.), and C5 replaces the cable-tie part of P25. P24's lugs and heat shrink are now the harness vendor's (W1), all of it (C6 dropped: MB-23 made the lid harness vendor-built). When bom.md is next re-totalled, take those amounts out of P23, P24 and P25 so nothing is counted twice.

## Findings from building this list (for main-battery)
1. **The M10 bolt for the 2151 must have a 16 mm AF head (ISO 4017).** The bay-plate pocket is cut for 16.0 + 0.5 mm (`bay17.py` HEX["M10"]). DIN 933 (17 AF, Bolt Depot's and most "A2 M10" listings) won't go in. McMaster sells no 16 AF M10 × 20, so J5 is the Bumax 88 M10 × **25** (16 AF), checked for tip room (5.3 mm clear of `w_p3`); the exact × 20 exists only at Accu (UK, £34.95 shipping). ✓ Modelled at 25 mm since b8131f8 (tip 4.2 mm clear of `w_p3`; assembly sweep CLEAN, full run pe11).
2. **GV14 disc spring (J14): closed.** The Ø19 relief at T1/T2 is in the model (`bay17.py` g10_bay, r 9.5, 2026-12-03), so nut and disc bear on the copper and the G10 is out of the clamp. Sensata's drawing (Rev 28-Apr-2022 p. 3) doesn't dimension the stud; scaled at 600 dpi it stands 15.9 mm above the terminal face (≤ 16.8, the barrier height), so the nut ends 2.5–2.7 mm short of the stud tip, 2.0 mm at −0.5 tolerance ✓. The same drawing lists a stainless M8 flanged nut with the upright mount, so J12 isn't bought. The SB175 (11.45 mm past) has room for its disc springs.
3. **Z-strap foot bolt goes from M6 × 16 to M6 × 20** (J4), because the disc spring adds 2.0 mm. Tip room checked by the review (m4): 4.8–5.3 mm past the nut, nothing above it ✓ (coarse STL column check; re-run `assembly_v17.py` next time).
4. **The model has 5 bay standoffs** (and 5 top and 5 bottom screws). §3a says 4. The audit and the model agree on 5 bay-plate holes. This list uses 5.
5. **These were missing from §3a:**
   - the bay standoffs themselves (D1);
   - the 4 inverter base screws (D10, `screws_inv`);
   - the 4 LED 3 mm spacers (S8);
   - the GV14 nuts (J12);
   - the SB175 washers and nuts (J15, J16);
   - every disc spring (J13, J14);
   - the M8 / M6 / M10 nuts and washers on the power joints (J6–J11).
6. **Rod nuts:** the model has an ISO 7042 all-metal nut at the rear and a nyloc at the front. torque.md says "one nut type". Bolt Depot's M6 nyloc reads 6.0 mm, the same height as the modelled ISO 7042, so M2 is a nyloc at both ends. Change the model's comment, or keep ISO 7042 (⚠️ supplier not found).
7. **SB175 ¼-20 lock nut:** 7.6–8.3 mm tall (Bolt Depot #2554, read), against 6.0 modelled. The stud tip is fixed by the stud and clears deck 1 by 5.95 whatever the nut height; the nut bottom stays 13 mm above deck 1 ✓. Model the real height at the next bay change.
8. **§3a lists the PE / IMD stack twice** (as "PE / IMD stacks" and as "PE lug … IMD ring"). It is one stack each, 2 in total (`screws_pe`, `screws_imd`).
9. **End-plate captive nuts:** the model has 8 pockets (`tnuts.stl`); §3a says 12 ("+ T-nuts 4"). M4 buys 15, which covers both.
10. **Flex tap screws:** M3 × 5 ISO 7380 (D10) everywhere now (torque.md, BOM, model; flex design.md to follow, pcb). Bare head on the ring, **no washer** (dropped 2026-12-07: the D14 tooth washer, whose teeth cut the ENIG pad) and **no threadlocker** (it is a current path).
11. **Still open, not decidable from here:**
    - the inverter base screw head over the charger (audit M3: countersunk, or posts 3 mm longer);
    - MEAN WELL's maximum screw penetration for D10;
    - the fan screws: closed (S9 M5 × 10 thread-former, McMaster 99461A977, price read 2026-12-04).

## Coverage: bom.md §3a rows → lines here
| §3a joint | Lines |
|---|---|
| Cell terminals (M6 nuts Docan + lock washer, 16) | M1 (nuts are Docan's) |
| Flex taps into copper (M3 × 5, 5, bare head) | D10 |
| Module rods (2 m rod) | rod = bom.md P19; nuts M2; C10 (greased rod) |
| Module hold-down (M4 × 20, 4) | M3 + M4 + C2 |
| End-plate captive nuts DIN 439 M4 (12) | M4, C2, C3 (polyimide over the windows) |
| Deck-1 standoffs (M4 M-F 24 + 3 × 0.5 shim, 4) | M5, M6, M4 |
| Deck-1 / bay / deck-2 bottom screws (M4 × 12) | deck 1: M7 (steel, into the M-F standoff); bay + deck 2: D2 (nylon) |
| Bay / deck-2 top screws (nylon M4 × 10; 3 on deck 2) | D3 |
| Deck-2 posts (nylon F-F 50 + 2 × DIN 125) | D4, D5 |
| BMS posts (M3 nylon F-F 45, 4) | D6 |
| BMS posts bottom (M3 × 8 nylon) | D7 |
| BMS top (README step 11; now M3 × 8) | D7 (H202–H204, nylon), D9 (H201, ISO 7380) |
| Charger feet (M3 × 14 + nyloc) | D11 (× 16, stock), D12 |
| Charger side (M3 × 5, 2 in the model; §3a says 4) | D10 |
| Relay ear screw (M4 × 12 stainless pan head, into the deck-2 post at (−132, −6)) | D15 |
| Front and lid PE studs (SCS FH-M4-12 × 2: rings + DIN 6796 M4 + ISO 4035 M4 thin nut) | stud = SCS; S19, S2 |
| Rear PE bond clinch nuts (SCS S-M3-0, 2, head inward: rings + DIN 6796 M3 spring washer + M3 × 5 (−y, 2 rings) / M3 × 4 (+y)) | nut = SCS; S15, S16, S14 |
| PE bond wall nuts (SCS S-M3-0, 3: ring + DIN 6796 M3 spring washer + M3 × 4, 0.4 N·m) | nut = SCS; S14, S15 |
| Lid to body (M3 × 6 + washer, 6) | S4, S5 |
| Front / rear plates (now M4 × 6 + washer, 14) | S1, D5 |
| Lid PE splice ring (TE 35605, on the lid FH-M4-12 since MB-47) | S17 (stack: S19, S2 as above) |
| LED board (M3 × 12, 4) | S6, S8 (spacers) |
| LED standoffs (M3 M-F 10, 4) | S7 |
| Node A (DIN 6921 M8 × 20 + washer + DIN 934) | J1, J10, J6, C3 (Kapton over the head) |
| Node B (M8 × 25 + washer + nut) | J3, J10, J6, C8 (epoxy bead) |
| Strap foot (M6 × 16 + washer + nut) | J4 (now × 20), J11, J9, J13, C7, C8 |
| 5191 mount (DIN 6921 M10 × 20 + DIN 934) | J2, J7, C3 |
| 2151 mount (ISO 4017-dims M10 × 25, 16 AF + DIN 439) | J5, J8, C8 |
| Fan (4 thread-forming) | S9 (M5 × 10 thread-forming for plastic, McMaster 99461A977) |
| *(not in §3a)* GV14 studs | Sensata flanged nuts (J12 not bought), J14 (bay-plate relief in the model) |
| *(not in §3a)* SB175 studs | J15, J16, J13, C10 |
| *(not in §3a)* 6100-3 inlet, inside mount (MB-23) | S10, S11, S12 |
| *(not in §3a)* bay standoffs, inverter base, LED spacers | D1, D10, S8 |
| *(not in §3a)* C04 coil splice | C1 |
| *(not in §3a)* MRBF spares | F1–F3 |

**In the build but with no line here (each has a reason):**
- **Bought elsewhere or supplied:**
  - Blue Sea stud nuts and Docan terminal nuts (supplied with the blocks and cells);
  - harness rings, ferrules and FASTONs (harness vendor);
  - clinch nuts and the PEM stud (SCS);
  - bumpers and edge trim (bom.md P20–P22);
  - ~~the rear-plate black film strip (P23)~~ Chris's Kapton does it (24 Dec): 12.7 mm wide, hidden behind the flex.
- **Tools, not parts:** a torque driver for 0.4–8 N·m, a deep 10 mm socket for the terminal nuts, an M4 tap to chase the powder coat, and a heat gun for C1.
- **GV14 nuts:** supplied (Sensata drawing p. 3), so J12 isn't bought. ⚠️ Anderson may ship hardware with the 180BBS (unread); if it does, J15 and J16 become spares.

## ⚠️ items (MB-24 re-check, 2026-12-04: 11 lines)
- **Price not read (1):** C9 bench supplies (8.00 est.). (S9 read: McMaster 99461A977 11.90 / 25, 2026-12-04.)
- **Shipping not read (4 orders):** Bolt Depot, DigiKey, McMaster and Fisheries Supply show Canada shipping only at checkout.
- **Fuse prices (3):** F1–F3 use the 2026-11-25 P9 price.
- **Stock:** S8 changed to Bivar 9908-3MM on 2026-12-24 (in stock).
- **Fit or spec unconfirmed (5):**
  - ~~J5: 25 mm shank, re-run the assembly sweep~~ closed 2026-12-04: modelled M10 × 25, no interference, tip 4.2 mm clear of w_p3, assembly sweep CLEAN (full run pe11);
  - J12: Sensata flanged-nut height and flange Ø (needs ≤ 18.5 for the Ø19 relief): measure on receipt;
  - M1: lock type and Docan torque;
  - D6: CBTS150A thread depth (M3 × 8 needs 6.4 mm);
  - D10: screw penetration and head gap; C7 Ox-Gard composition; C10 anti-seize composition.
- **Tools (not counted):** T1 and T3 closed 24 Dec (Multicomp MP014810 and MP014811).
- **Closed 2026-12-04 (MB-24):** J5 price; J14 GV14 stud length (Sensata drawing) and the bay-plate relief (in the model); J12 (Sensata supplies the nut); M6 price; C2 price; C7 price; S16 (Bolt Depot, no 300-bag).
- **Closed by the review (3 Dec):** J4 tip room, J13 material, J16 nut height, C6 (deleted), S9 part choice, D6 stock.
- **Not in this BOM, flagged for the owners:** ~~body-half ↔ lid bonding through coated faces~~ (closed by D58: every coated part has its own PEM bond on bare thread, enclosure.md); torque.md strap-foot 5 vs 8 N·m; README l.43 stale Sunon fan row; README step 11 "M3 × 10"; whether Bolt Depot / McMaster ship to Canada.

- **Re-check (review-hwbom.md, 3 Dec):** S9 was changed from #10 to #12 × 3/8" for more bite; review-pebond6 M1 (4 Dec) reverted it to #10 (#9870): the #12's interference is about twice the maker's M5, (the maker pairs M4.8 with Ø4.3, not Ø4.5, so the #10 is not the maker's pairing: review-pebond7 MINOR 1). Then (4 Dec, team lead) both imperial sizes were dropped for the maker's own M5 thread-former (McMaster 99461A977, S9): no gauge rule.
