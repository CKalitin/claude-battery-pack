# Cells: how the EVE LF105 was chosen, how to buy it, what to watch for

**Status 2026-11-24:** 8 × EVE LF105, 4S2P (v14). Not yet purchased.
⚠️ marks values that are unconfirmed.

This doc records the whole exploration: what was tried, what was rejected and why, and the traps found along the way. Per-version detail is in `versions/v01…v14/README.md`.

---

## 1. Requirements the cell has to meet

| # | Requirement | Source |
|---|---|---|
| R1 | ≥ 1 kWh | Owner's principles list (`blog-notes.md`) |
| R2 | Busbars on top: inspectable, torqueable, away from the shell | Owner, v06 rejection |
| R3 | Narrow, tall tower proportion; body ≈ 190 mm wide | Design brief, v02 |
| R4 | Few cells and few joints (assembly time) | Owner: "I will not spend 200 hours doing assembly" |
| R5 | LFP chemistry: thermally stable, no BMS heroics | v01 decision |
| R6 | Buyable from a stocked reseller with a real datasheet. No email-the-vendor parts | Owner's standing rule |
| R7 | Can supply the DC-out rating: **500 A for 30 s**, 210 A continuous (v14 D2) | `v14-design-review.md` §0 |
| R8 | Cells alone ≤ 30 kg per container and ≤ 150 kg total, so they can be carried home under TDG 1.15 | §5 |

## 2. Path through the design space

| Versions | Cell | Config | Energy | What it taught us | Why it moved on |
|---|---|---|---|---|---|
| v01–v04 | EVE **LF50K** (135.3 × 29.3 × 185.3 mm, 50 Ah) | 8S1P | 1.28 kWh | Prismatic LFP works with end plates + tie rods | Twice the cells and joints for the same energy (R4) |
| v05 | EVE **LF100MA** (160 × 50.1 × 118.5 mm, 100 Ah) | 4S1P | 1.28 kWh | Half the joints | 160 mm wide → 222 mm body (R3) |
| v06 | LF100MA laid on edge | 4S1P | 1.28 kWh | Body 180 mm wide | **Busbars on the side wall: rejected by the owner (R2).** A whole branch was thrown away, because R2 was unstated until then. |
| v07–v09 | EVE **LF105** (130.3 × 36.7 × 200.5 mm, 105 Ah, 1.98 kg) | 4S1P | 1.34 kWh | Narrow *and* tall: 190 mm body with busbars on top. **The fix was a different cell, not a different orientation.** | Cost review: four more cells add only about $300, against ≈ $2,000 of enclosure and electronics. 8 cells: $1.15/Wh vs $1.94/Wh |
| v10–v13 | LF105 | 8S1P | 2.69 kWh | Half the current of 4S2P at 24 V | v14 D1: the owner fixed 4S2P (12 V class) |
| **v14** | LF105 | **4S2P** | 2.69 kWh | 500 A power train in bolted copper | — |

**Width check (v07):** $W_\text{body} = W_\text{cell} + 2 \times 29.85 = 130.3 + 59.7 = 190$ mm
- $W_\text{body}$ = body outer width [mm]
- $W_\text{cell}$ = cell width [mm]
- 29.85 = per-side allowance for the tie rods at y = ±72, wall clearance and the 1.6 mm wall [mm]

**Energy:** $E = N \cdot V_\text{nom} \cdot C = 8 \times 3.2 \times 105 = 2688$ Wh
- $E$ = pack energy [Wh]
- $N$ = number of cells [–]
- $V_\text{nom}$ = cell nominal voltage, 3.2 V [V]
- $C$ = cell capacity [Ah]

### Candidates never evaluated (post-hoc check, 2026-11-24)
These weren't compared at the time. That is a documentation gap, recorded here so the question isn't reopened blind.

| Cell | Why it loses here |
|---|---|
| EVE LF280K / MB31 (≈ 174 × 72 × 207 mm, ≈ 5.4 kg ⚠️ from memory) | 72 mm thick, ~5 kg each. 4 cells already make 3.6 kWh at 12.8 V (4S1P), far over R1, and each cell is heavier to handle. Width is fine for R3. **The strongest alternative if more energy is ever wanted.** |
| LF230 / LF304 | Same family as the LF280K; same reasoning |
| 18650 / 21700 cylindrical | Hundreds of cells and welded or bonded joints (R4); needs a cell holder that SendCutSend can't make (R6) |
| Pouch LFP | Needs compression fixtures and tab welding (R4) |

## 3. Datasheet facts used, and where each comes from

| Value | Used for | Source | Confidence |
|---|---|---|---|
| 3.2 V nominal, 2.5–3.65 V | UV/OV ladder, converter selection | EVE spec F | ✓ |
| 105 Ah | Energy | EVE spec F | ✓ |
| 1.98 kg | Mass (15.84 kg of cells) | EVE spec F | ✓ |
| 130.3 × 36.7 × 200.5 mm | CAD until 24 Dec 2026 | EVE spec F, NKON listing | superseded: thickness |
| Thickness **36.35 ±0.50 mm** | working model from 24 Dec 2026; the enclosure stays sized for 36.7 | EVE PBRI-LF105-D06-01 rev E | ✓ document, ✓ our 8 cells average 36.43 (below) |
| ≤ 0.5 mΩ AC IR (0.32 mΩ measured on new cells) | Short-circuit current (4S2P: about 7.4 kA at the SB175, 11.9 kA behind the main fuse, [fuses.md](fuses.md) §7; 5.0–6.9 kA was the old 8S pack), fuse AIC | EVE spec F, NKON reviews | ✓ |
| 1C continuous | 210 A continuous (4S2P) | EVE spec F, resellers | ✓ |
| **3C for 30 s** | **The whole 500 A / 30 s rating** | **EVE PBRI-LF105-D06-01 rev E (2023-05-31), Table 2:** "Maximum Instantaneous Discharging Current 3C 30 s, ≥ 30 % SOC, 25 ℃"; **Table 13** (30 s pulse MAP): 3C at 25–60 ℃ from 30 % SOC, 2.82C at 20 ℃, 2.18C at 0 ℃, 1.5C at 20 % SOC, 0.75C at 10 % SOC. Spec F (LF105-73103) agrees: "Pulse charge/discharge 1C/3C (30 s)". Copies read 2026-11-27 at static.ticimax.cloud (rev E) and microcharge.de (rev F) ✓ | ✓ for 2 × 315 A = 630 A ≥ 500 A at ≥ 30 % SOC and ≥ 20 ℃. **Firmware must derate the burst by the Table 13 MAP:** 500 A needs ≥ 2.38C per cell, so ≥ 30 % SOC and ≥ 10 ℃ (2.43C). Below that, cap at 2 × 105 × C_MAP(T, SOC) |
| Charge 0–55 °C | Low-temperature charge inhibit (M3) | EVE spec F | ✓ |
| Poles: internal M4, 6 mm effective depth | Terminal screws M4 × 8 | EVE spec rev B | ⚠️ Resellers say M6. Check on the first cell. |
| 300 kgf clamping fixture in EVE cycle tests | Tie-rod preload (736 N per rod) | EVE spec F | ✓ |

**Datasheet hygiene:** at least two EVE revisions (rev B and rev F) are reposted by resellers, and some reseller pages carry FAQ text for the wrong cell (the 18650batterystore LF105 page answers LF280K questions). Always cite the EVE revision, never a reseller summary, for any value the design depends on.

## 4. Where to buy (checked 2026-11-24)

| Vendor | Price per cell | Ships to | Notes | Link |
|---|---|---|---|---|
| 18650batterystore (CA store) | 35.00, currency ⚠️ (CA storefront) | North America | "Grade A", busbar + 2 bolts included, serial numbers, 1-year replacement warranty, test report on request | [en-ca](https://www.18650batterystore.com/en-ca/products/eve-lf105) |
| 18650batterystore (US) | $37.50 USD | US (GA warehouse) | Same | [us](https://18650batterystore.com/products/eve-lf105) |
| Battery Junction | $59.95 USD | US | 30-day warranty | [link](https://www.batteryjunction.com/products/eve-lf105) |
| 18650battery.com | $49.99 USD | US (Houston) | Sold out 2026-11-24 | [link](https://18650battery.com/products/eve-lf105-105ah-3-2v-lifepo4-prismatic-battery-grade-a) |
| NKON | €31.95 (€27.60 ×4) | EU | Good reviews; cells arrive voltage-matched | [link](https://www.nkon.nl/en/eve-lf105-prismatic-105ah-105a-lifepo4-a-grade.html) |
| Full Battery | ⚠️ not re-checked | US | The vendor named in v07–v13 docs. The reason it was picked isn't recorded. | — |

- The README budget uses **$65 per cell**, with no source. At today's prices it's high by about 40 %. ⚠️ Re-estimate it.
- "Regular price $99" strike-throughs are anchors, not market prices.
- Ignore Alibaba and AliExpress "EVE Grade A" listings unless a test report and QR date codes come with the order (§6).

### 4a. Stock and shipping time to Blaine, WA (checked 2026-11-28, in Chrome)
Blaine is in the lower 48, so every US reseller's domestic ground service applies. Time = processing + ground transit.

| Vendor | Stock 2026-11-28 | Ships from | Processing | Transit (vendor's own words) | Price | Notes |
|---|---|---|---|---|---|---|
| **Full Battery** (fullbattery.com/products/lf105) | **3 in stock** (need 8); "next shipment ETA Nov 18" note is stale | US warehouse, state not stated ⚠️ (Wyoming corp.) | ships same day | "US delivery within 2–5 days" (product page), "2–7 days" lower 48 (About Us); UPS Ground UN3480, free | $65; **$59 each for 8** | **Beyond stock = fresh production, ≈ 60 days.** Voltage-matched; busbar + bolts. **Also ships to Canada by UPS Standard** (could skip Blaine) ⚠️ price/terms not read |
| **Docan Power, USA stock** (docanpower.com/eve-105ah-raw-cell-usa-stock) | 2,200 listed | Houston, TX 77084 | 1–2 working days | "Delivery 2–5 days via fast express" | $52.50 | **Online minimum 16 cells**; 8 needs "Get Quote" ⚠️. Claims test report + intact QR codes for Grade A |
| 18650batterystore (US) | **Sold out** (4-pack $99, i.e. $24.75/cell, notify-me) | Georgia | 1 business day (4 pm ET cutoff) | UPS/FedEx Ground "1 to 5 business days" | — | **Does not ship to Canada.** Final sale; 5-day DOA window |
| Battery Junction | **Out of stock, no ship date** | US | — | — | $59.95 | — |
| 18650battery.com | **Sold out** | Houston | — | — | — | — |
| evcomponents.com | "In stock" $32.90 | ⚠️ likely China ("ships by Air Express", global delivery) | — | "1–3 days" ⚠️ implausible for UN3480 by air | — | Not a US depot; treat with §6 caution |

**Result:** no reseller has 8 in stock and ready to ship today. Fastest realistic options: Docan's Houston stock (quote for 8, about 1 week door to door), or Full Battery's 3 now plus 5 from fresh production (≈ 60 days; buying all 8 as one matched batch is better).

**Also asked:** Full Battery, as the backup reseller (2026-11-29).

### 4b. Canadian sellers (searched 2026-11-30, in Chrome + web search)
**Result: no seller found holding 8 × LF105 in Canada.** Every listing that ships to Canada is either from China or doesn't prove where its stock is. Prices as shown to a Canadian visitor; none of these vendors was contacted.

| Rank | Seller | Cell | Stock / ships from | 8 cells | Delivery to BC | Grade A evidence | Thread | Link |
|---|---|---|---|---|---|---|---|---|
| 1 | Alibaba, Dongguan Huaerdun ("Canada Stock") | "EVE/CATL" 105 Ah | Claims Canada stock ⚠️ not proven; supplier is in Dongguan, CN; 4.3/5 (47), no reviews on the item; MOQ 4 | $42.07/cell + $129.76 shipping per 4 (currency not shown, ⚠️ probably CAD): ≈ $596 if shipping is paid twice ⚠️ | "Guaranteed by Dec 15" | None. Brand field "EVE/CATL", "semi-solid state", 8000 cycles: **doesn't describe an LF105** | not stated | alibaba.com/product-detail/Canada-Stock-3-2V-105Ah-LiFePO4_1601864050710.html |
| 2 | Amazon.ca, seller "Umsn Eve Sidz-CA", 8-pack | EVE LF105 | "Usually ships within 2 to 3 days"; the Dec 22 – Jan 13 window means overseas ⚠️ | **C$617.41** (C$77.18 each), free delivery | Dec 22 – Jan 13 | Seller's words only; 0 reviews; no QR / test report. Amazon returns are the one protection | ⚠️ M6 studs (stated on the seller's REPT listing only) | amazon.ca/dp/B0HRS4R8NW |
| 3 | Amazon.ca 4-packs | LF105 | overseas windows ⚠️ | 2 × C$314.17 = C$628 (B0HRKNMTDT); 2 × C$326.50 = C$653 (B0F9ZWSKG2) | Dec 22 – Jan 15 | none; two packs aren't one matched batch | — | amazon.ca/dp/B0HRKNMTDT |
| 4 | evcomponents.com | LF105 | "In stock", by sea, ⚠️ China | 4-pack $155.60 (currency ⚠️); 8 = +$155.60 | 42–55 days to Canada | "Grade A, same matched batch"; no report | — | evcomponents.com/4ps-eve-3-2v-105ah-lifepo4-cells.html |

**Alternative 105 Ah cell:** REPT 105 Ah (titled "LF105"; not EVE), Amazon.ca 4-pack C$300.43, same seller and window, M6 studs (amazon.ca/dp/B0HRKQ3CJQ). Size not read ⚠️, and REPT's 3C / 30 s rating not read ⚠️: not a drop-in until both are. No CATL or Lishen 130 × 36.7 × 200 mm cell found at a Canadian seller.

**Checked and ruled out:** eBay.ca, Canada-only: 0 LF105 (Windsor ON seller has EVE 314 Ah, wrong size). Kijiji Canada and BC: none. batteryfinds (US stock "cannot be shipped to Canada"). Canbat (Vancouver), Volts, M-Oceans: packs; no raw 105 Ah cell found (site search for Volts and M-Oceans; search results for Canbat). 18650batterystore: sold out. tewaycell: page didn't show a price or stock. diysolarforum Canada threads (older) name no Canadian raw-cell seller. **Not checked:** AliExpress, Facebook Marketplace, Reddit (blocked), phone-only shops.

**What the resellers confirmed (30 Nov to 2 Dec):**
- **Docan (Houston stock):** EVE 105 Ah cells with welded M6 studs, one copper busbar and nuts per cell, ready stock, about a week to the door. Welded M6 studs replace the M4 screws in the model (the 6.6 mm busbar holes pass them).
- They don't confirm one batch for all 8, or give serials. The test report covers a production shipment, not our cells.
- **Full Battery:** sold out; next stock expected about 20 Dec.

**Recommendation:** Docan; Full Battery's ≈ Dec 20 shipment is the backup. The Canadian listings cost about the same, and none gives any Grade A evidence.

## 5. Getting cells into Canada

Plan of record: order from a US reseller, ship to a parcel depot in Blaine, WA, and drive the cells across the border.

**Update 2026-12-10 (MB-37):** the cells were delivered in Washington state and are driven across. Declare them: a same-day trip gets no personal exemption, and goods carried for another person never get one. Estimate on the purchase: duty 7 %, 5 % GST, BC PST if CBSA collects it ⚠️; a further 25 % if 8507.60 is on the China surtax ⚠️. TDG 1.15 wording covers the user or a retailer ⚠️: someone else carrying them is a grey area (not checked).

| Item | Value | Source |
|---|---|---|
| Duty | **7 % MFN** on tariff item 8507.60.90 (lithium-ion accumulators). The cells are Chinese-origin, so CUSMA doesn't apply | [Canada Gazette, SOR/2026-173](https://gazette.gc.ca/rp-pr/p2/2026/2026-08-26/html/sor-dors173-eng.html) (that order removes the duty only for e-bike manufacturing inputs) |
| China surtax | ⚠️ **Unchecked.** Canada's China Surtax Order (2024) has a 25 % schedule, and in 2024 batteries were consulted on for it. I couldn't read the schedule this session. | [SOR/2024-187](https://laws-lois.justice.gc.ca/eng/regulations/SOR-2024-187) |
| Sales tax | 5 % GST at the border, plus ⚠️ BC PST | CBSA |
| Transport by car | TDG 1.15 exempts a purchaser carrying ≤ 150 kg gross, each container ≤ 30 kg | [TDG Regs s. 1.15](https://laws-lois.justice.gc.ca/eng/regulations/SOR-2001-286/section-1.15.html) |
| Our load | 8 × 1.98 = 15.84 kg in one box | ✓ under both limits |

**Watch for:** couriers can't use the 1.15 exemption, which covers only the purchaser or the retailer. A courier shipment to Canada becomes a fully regulated Class 9 (UN3480) dangerous-goods shipment, which most small resellers refuse.

## 6. Traps found, and what to do about them

| # | Trap | What happened / why it matters | Rule now |
|---|---|---|---|
| T1 | Cell geometry sets the box | v05→v07: the box width was set by the cell width, and no orientation trick fixed it | Choose the cell from the required envelope, not the other way round |
| T2 | **Silent carry-over of cell-specific numbers** | The tie-rod heights for the 118.5 mm LF100MA were carried through 7 versions onto the 195.5 mm LF105. End-plate deflection was 0.655 mm, against 0.078 mm with the corrected layout (v13) | When the cell changes, re-derive everything that depends on its dimensions (rods, plates, spacers, straps, flex) |
| T3 | Terminal thread conflict | EVE rev B says M4; resellers say M6 | 6.6 mm busbar holes fit both. Confirm on the first cell. Torque ≤ 2 N·m for M4 |
| T4 | Burst rating came from a reseller | The 500 A spec rested on "3C / 30 s" from a reseller page | ✓ Closed 2026-11-27: EVE rev E Table 2 and Table 13 (above). Rule: cite the EVE table, and derate by SOC and temperature in firmware |
| T5 | "Grade A" can't be verified from a listing | Resellers relabel B-grade cells; the cell QR code gives the production date and line | Scan every QR code. Reject date codes older than about 12 months. Ask for the vendor's test report |
| T6 | Parallel pairs hide a bad cell | The BQ76952 sees pairs, not cells. A 10 % IR mismatch at 630 A puts 3.14C on one cell | Same date code. Pair cells by 1 kHz AC IR. Voltage-match at 3.65 V before bolting (τ ≈ 36 min, 100 A inrush per 0.1 V) |
| T7 | Clamping | EVE rates cycle life with a 300 kgf fixture | End plates + 4 × M6 rods (D36) at 0.83–1.39 kN each (3.3–5.6 kN total, v17 README step 0c, 2026-12-09); assemble at 30–40 % SOC |
| T8 | Cold charging | Charging is allowed only from 0 to 55 °C | ESP32 inhibits the NPB-450 over CAN below 0 °C (M3) |
| T9 | Budget drift | $65 per cell entered once and never re-checked | Every price carries a date and a link |

## 7. Incoming inspection (do this before assembly)

1. Photograph every cell. Scan its QR code, log the date code, and check that all eight are from one batch.
2. Meter every cell, in millivolts. Expected: all within 20 mV of each other (all eight read 3.22 V on arrival, 23 Dec 2026). A cell more than 20 mV low stays out: wait a week and measure it again.
3. Run a nut down each stud by hand.
4. Cell order: the thinnest cells at the two ends of the stack, checked with `lanes/pcb/flex/stack_check.py`. The two cells of a pair must be within 10 mV.

**Left out on purpose (24 Dec 2026):** the 1 kHz resistance check, the parallel balance to 3.65 V, the discharge back to 30–40 % and the bench capacity test. They need a resistance meter, a load and more than 100 hours at 10 A, and the cells are new, from one batch and at one voltage. In their place:
- the BMS balances the pairs in use (about 50 mA: 1 % of a pair, 2.1 Ah, takes about 42 h), so usable capacity starts a little low and rises over the first weeks;
- the first full charge and the 1 h, 400 W load test (README steps 19 and 20) log all four pair voltages. The first pair to reach the top or bottom, and any pair that sags more than the others, shows a weak cell.

## 8. Open items
- ✓ T4 closed (EVE rev E Tables 2, 13). New: firmware burst limit follows the Table 13 MAP (≥ 30 % SOC, ≥ 10 ℃ for 500 A).
- ⚠️ **EVE rev E Table 17: EOL swelling force ≤ 30 kN in a rigid fixture**, 3× the 10 kN the module was sized for (v13). See docs/v16-structure.txt: the M5 rods reach proof at 25.6 kN, after 1.9 mm of stack growth. Compression, **rev E 2023.05.31 §4.4.2 Table 16, p. 27 (read 2026-12-09, governs)**: "Recommend Compression Force 3000 N ~ 7000 N"; "Instantaneous Maximum Compression Force 10000 N". Rev D (2022.11.08, §8.2 Table 17) said 3–5 kN, max 7 kN: superseded. EVE's test preload 300 kgf ±20 = 2.94 kN is just under rev E's 3000 N minimum, so our assembly target should be 3.5–4.5 kN (maker-rules CELL preload row, OPEN). Rev E: swelling Table 17 p. 27, pole torque 6 N·m Table 7 p. 18.
- ⚠️ China surtax status for 8507.60; BC PST on personal imports.
- ⚠️ Why Full Battery was picked, and its current price; choose the vendor.
- ⚠️ Re-estimate the budget at today's prices.
- Decide whether to buy a 9th cell as a matching spare (about $40).

## Cell orientation (2026-11-30)
- ✓ Searched the EVE LF105 specification PBRI-LF105-D06-01 **version D** ([copy](https://www.rcscomponents.kiev.ua/datasheets/PBRI-LF105-D06-01-2022-1.pdf)), English text layer: §8 and §9 (module design, storage, transport, precautions) contain **no rule against mounting or storing a cell on its side or inverted**; §8.1 "Cell Directions" is only a figure naming the X/Y/Z axes (figure not read in detail; the Chinese text layer wasn't searched). Version E (31 May 2023) read 24 Dec: its §4.4.1 "Cell Directions" is also only the axes and the compression direction; no such rule found in its English text either.
- ⚠️ Absence of a rule isn't permission. A vent facing down would vent toward the floor and wet with electrolyte; keep upright when possible, lying on a narrow side at rest is fine as far as the spec says, never upside down.


- **Studs (1 Dec):** the reseller has no stud drawing, only a photo. 13.0 mm from terminal top to deck 1's underside was too little for the estimate below: a taller case (MB-5).
- **Stud height estimated from Docan's photo (2026-12-01, `cad/analysis/docan_stud_fit.py`):** camera fitted to the can's 36.7 × 130.3 mm top face (four corners and the vent; residual 0.3–0.9 px; principal point and focal length varied), stud tips 17.3–19.7 mm above the can top, so **≈ 14 mm (12–15) above the pole face** (pole taken as 5.0 mm above the can). Checks: − stud base reads 5.1–5.7 mm (expected 5.0); + base reads 2.7–3.0 (expected 5.0, partly hidden); M6 diameter predicted 17.4 px vs 16.7 (−), 22.8 vs 19.3 (+). ⚠️ ± 2 mm. Deck 1's underside is 13.0 mm above the pole face: studs would touch or exceed it; 18.0 mm in the h5 copy clears by ≈ 4 (2–6) mm.
- **Stud length (2 Dec):** the reseller states 20 mm (reference point not stated ⚠️; the photo estimate was 12–15). Nut torque not given ⚠️. Effect: deck 1 must rise about 5.5 mm for 20 mm studs (MB-5).

## Our eight cells, measured 23 Dec 2026
Chris's caliper photos (IMG_2225 to IMG_2232, in order), one per cell, near the bottom edge, film on, not clamped. Read by computer from the vernier lines (0.05 mm per line).

| Cell | Photo | Thickness (mm) | Voltage (V, Chris) |
|---|---|---|---|
| C00 | 2225 | 36.30 ±0.10 ⚠️ blurred | 3.22 |
| C01 | 2226 | 36.35 | 3.22 |
| C02 | 2227 | 36.30 | 3.22 |
| C03 | 2228 | 36.40 | 3.22 |
| C04 | 2229 | 36.40 | 3.22 |
| C05 | 2230 | 36.55 | 3.22 |
| C06 | 2231 | 36.55 | 3.22 |
| C07 | 2232 | 36.55 | 3.22 |

- Sum 291.4 mm, average 36.43, spread 0.25. All within EVE's 36.35 ±0.50. The model's 8 × 36.35 is 290.8.
- The flex passes at 290.7 mm or more, clamped, **and only in a suitable cell order** (pcb, 24 Dec; re-run by main-battery, same numbers). Loss per cell each order can take: number order 0.00 mm; best order (C00, 36.55, C01, 36.55, 36.40, 36.55, 36.40, C02) 0.10 mm; worst order already 0.04 mm over. IR pairing comes first. If the closed caliper or clamping takes more than 0.10 mm per cell, the busbars' M3 tap holes move. ⚠️ Not known, and not going to be measured (Chris, 24 Dec: "You have all the information you need"): the caliper's zero error (it repeats 8 times) and the shrink under clamping. The design has to cover them with its slots; the busbars' M3 taps moved halfway to the flex holes for the same reason (±110.34 and ±73.56 mm about T3, were ±109.81 and ±73.21; pcb `tap_move.py`, 24 Dec: at most 80 % of the limit for 0 to 0.2 mm loss per cell in the best order **if each bar sits centred on its studs. If a bar follows the stud in its round hole, the same order reaches 113 %, or 122 % with bar C turned end for end** (final-mech review, 24 Dec). So the builder centres each tapped hole under its flex ring before tightening the cell nuts, README step 0c: the round hole gives ±0.3 mm. No better tap position was found). Chris on it: "it's like half a millimeter, right? It doesn't matter"; done because the busbars are exported again anyway. The build order already fits the flex screws (step 1) before the pack bars' far-end bolts are tightened (steps 5 to 8), as pcb asked.
- Ruler photos of the loose stack (IMG_2233, 2239): the top edge reads about 291 mm, but the ruler stands behind the front face and its zero is not at the table, so they are not accurate enough to settle the 0.7 mm.
