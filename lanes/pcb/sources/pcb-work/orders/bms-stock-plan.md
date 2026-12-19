# BMS rev C, NextPCB parts B-E115379AA8: stock plan (2026-12-04)

Supersedes the "insist on originals" answers in `lanes/pcb/bms/hw/nextpcb-bom-answers-2026-12-04.md`. Chris (PCB-23): "If there are parts they don't have, either we need to find parts they do (not insist they use the parts they don't and explode the timeline (4 days to 'up to 18') or do them ourselves."

Rule used: accept a stocked part unless it's a real risk in its role; THT and iron-friendly SMD that NextPCB lacks → DNP, Chris fits; never WQFN by hand.
Stock: LCSC via jlcsearch (proxy for Chinese stock; its index is incomplete, so "not found" ≠ "none"), DigiKey API, both 2026-12-04. Prices: DigiKey qty-1 unit, USD.

## Lines that set the lead time today
| S/N | Ref | Part | NextPCB lead / remark | Chinese stock | Our choice | Lead after |
|---|---|---|---|---|---|---|
| 59 | U301 | TI LMR604305SBRAKRQ1, WQFN-HR-9 2.5×2 | **7–18 d** | LCSC: none found (no LMR6043x/LMR6044x at all) | **Keep (no drop-in exists, can't hand-fit).** Ask NextPCB to buy from DigiKey (2,890 in stock, $2.57), Mouser or TI.com. If that still isn't ≤ 7 d: consign, Chris buys 4 from DigiKey (≈ $10 + shipping ⚠️ DigiKey→Shenzhen cost not checked) shipped to NextPCB | ≈ 4–7 d ⚠️ NextPCB to confirm |
| 20 | F201, F202 | Keystone 3517 fuse clip ×4/board | **7–18 d** | not found | **DNP; Chris fits** (DigiKey 3517, 115,559, $0.34) | — |

### U301: why no substitute (task 1)
- (a) Same part / other suffix in Chinese stock: none. Every LMR60430/40 orderable is TI-only and DigiKey shows the RAK 5 V parts as LMR604305SBRAKRQ1 (2,890) and LMR604305SRAKRQ1 (0). The 3.3 V LMR604303SBRAKRQ1 (8,873) won't do: FB is tied straight to +5 V (fixed-output mode), so only the "…5" part gives 5 V.
- (b) Pin/footprint-compatible drop-in: none. RAK0009A HotRod pinout is TI's own (VIN, PGND, SW, BOOT, PG, FB, MODE, RT, EN; buck-5v.md §4). The stocked fallbacks in buck-5v.md §2 (TPS62933 SOT-583, LMR51430 SOT-23-6) need a new footprint = board re-spin.
- (c) Consign: buy from DigiKey, ship to NextPCB's address on the order with the order number on the package. Schematic values unchanged (same MPN), so nothing to re-check against SNAS875E.


### U301 option found later: LMR604205SRAKRQ1 (LMR60420-Q1, TI SNAS876B Jan 2026)
- Same RAK package and pinout, 5 V fixed (FB to +5V), same EN thresholds and ≤ 1 µA shutdown. It is the A variant: RT 33.2 kΩ gives 1.03 MHz. Stock: LCSC C51940365 (50), C44231717 non-Q1 (11), DigiKey 963.
- **It is a 2 A part.** Load is 2.45 A peak (10 W LEDs) against Chris's 3 A rule. Its valley limit (2.0 A min) is also below the LED eFuse's max (2.78 + 0.45 A), so an LED short would collapse +5V first.
- Usable only with a 5 W (1 A) firmware LED cap plus R1201 787 Ω → 1.43 kΩ 1 % (I_LIM 1.33–1.55 A), which is a BOM-value change only. ⚠️ Inductor ripple not checked against the LMR60420 table. Chris decides.

## Lines NextPCB said "no stock" on (rejected substitutes before)
| S/N | Ref | Original | NextPCB offer | Our choice | Why | Lead after |
|---|---|---|---|---|---|---|
| 22–25 | J202–J208 (7 headers) | Molex 0039300080/060/040/020 Mini-Fit Jr R/A | 39000039 (a crimp socket: wrong) | **DNP; Chris fits** genuine Molex from DigiKey | THT, 4.2 mm pitch, iron-friendly, **but J202.5 and J203.2 sit on solid copper** (fab-notes: preheat or selective solder for hole fill). Clone "5557 AW" headers on LCSC exist but their peg/pin positions vs the Molex footprint aren't verified | — |
| 29 | Q801, Q802 | Infineon BSZ146N10LS5ATMA1 | ISC018N08NM6 (80 V, 5×6: no) | **Ask for BSZ146N10LS5ATMA1 (LCSC C3289340, 100 in stock) or BSZ096N10LS5ATMA1 (LCSC C534695, 2,939 in stock), the same MPN on both.** Fallback: consign BSZ146 with U301 (hand-fit is hard: full pour on Q802, needs bottom preheat + hot air) | BSZ096N10LS5 (Infineon DS Rev 2.3, 2020-12-22, Table 4): 100 V, R_DS(on) ≤ 13.5 mΩ @ 4.5 V (better than 20.8), V_GS(th) 1.1–2.3 V (same max), I_DSS ≤ 1 µA @ 100 V (same sleep budget), V_GS ±20 V, same PG-TSDSON-8 FL pinout. C_oss 250/320 pF typ/max: the mid-node swing is set by the two FETs' capacitance ratio, so fit the same MPN on both; the 1 kΩ then still limits the buffer current | 1–3 d |
| 33 | Q1001, Q1002, Q1101, Q1102 | Diodes DMN61D8L-7 | Lewa LWT1H10AM | **DNP; Chris fits** DMN61D8L-7 (DigiKey 23,160, $0.86) | All four need its built-in parts. Q1001/1002: active clamp (no flyback by design). Q1101/1102: gates go straight to ESP32 IO21/IO48 (module pins 23/25) with **no external pull-down** (netlist; ⚠️ inverter-remote.md §5 wrongly says "100 k to GND"), so the internal 100 kΩ G-S is what holds the latching inverter relay still while the ESP32 boots. A plain FET (LWT1H10AM, AO3400A) could set/reset the relay at power-up. LCSC has DMN61D8LQ-7 but only 2 pcs | — |
| 2 | C302, C303 | TDK C3216X7R1H475K160AE | CCTC TCC1206X7R475K500HT | **ACCEPT CCTC** | Same 4.7 µF 50 V X7R 1206. Buck input ripple even at 2 µF each effective (worse than TDK's 3.3): 0.25×3/(4 µF×993 kHz) ≈ 190 mV, fine for a buck input with the 100 nF HF cap at the pin | 1–3 d |
| 14 | D301, D902 | Vishay SMAJ15A-E3/61 | Brightking SMAJ15A/TR13 | **ACCEPT; confirm SMA (DO-214AC) body** | SMAJ15A ratings are the JEDEC family values (V_RWM 15 V, V_C 24.4 V @ 16.4 A); Brightking is an established TVS maker. Their "DO-221AC" label must be a slip: it must fit the SMA land | 1–3 d |
| 38–40, 49, 56 | R401–405, R406/407, R410, R902/906, R1311 | — | as offered | **ACCEPT** (unchanged) | see answers md | 1–7 d |
| 53 | R1008 | Panasonic ERJ-3EKF1502V | HKT RI0603L1502FT | **ACCEPT** (was: Vishay named) | AC_SENSE divider bottom: a presence threshold. ±200 ppm/K worst case over 40 K = 0.8 %, irrelevant to a threshold | 4–7 d |

## Brand swaps NextPCB made without asking
| S/N | Ref | Offer | Our choice | Why | Lead |
|---|---|---|---|---|---|
| 60 | U303 | TLV1117LV33DCYR, brand DYW | **Genuine TI** (LCSC C15578, 12,839 in stock) | Real risk: LCSC lists look-alikes under this MPN at 1.2 V dropout @ 1 A (C48937499). Input is ≈ 4.5 V (SS14 OR), so 1.2 V dropout leaves 3.3 V with zero margin under ESP32 Wi-Fi bursts → brown-outs. Genuine is stocked in China, so no lead cost | 1–3 d |
| 63 | U601 | USBLC6-2SC6, brand HXY | **ACCEPT HXY** (genuine ST preferred if same lead) | USB-C programming-port ESD only; a weaker clone affects ESD robustness, not function. SOT-23-6, swappable with an iron | 1–3 d |
| 32 | Q903, Q904 | MMBT3904LT1G, brand BY | **Genuine onsemi** (LCSC C81464, 1.18 M in stock) | Sleep-leakage spec (I_CEX ≤ 50 nA) is why it was picked; genuine is plentiful, no lead cost | 1–3 d |
| 17 | D403 | TSD12CDYFR (TI) "SOT-2" | ACCEPT; confirm SOD-323 (DYF) | — | 4–7 d |

All other lines: quoted at our MPN, ≤ 7 d (longest: L301, U401, U1201, D403, R911 etc. at 4–7 d).

## Result
- NextPCB lines: all ≤ 7 d **except U301**, which depends on their buying it from DigiKey/Mouser/TI, or on our consigning it.
- **Hand-fit is not all trivial (review):** J202 pin 5 (solid on all 4 layers), J203 pin 2 and F201 pin 1 (battery input fuse path) are on solid copper pours. A plain iron leaves poor hole fill there; they need board preheat (bottom hot air) and a large tip. Never a hotplate on the populated board (re-melts everything, fab-notes).
- **So the recommendation depends on U301:**
  - **If U301 must be consigned anyway:** put the headers, clips and DMN61D8L (and BSZ146 if needed) in the same DigiKey shipment to NextPCB and let them fit everything (they preheat / selective-solder). Chris then solders nothing except K1101 (already planned). ⚠️ NextPCB's consignment intake time and DigiKey→Shenzhen shipping not checked.
  - **If NextPCB can buy U301 itself within 7 d:** DNP the lines below; Chris fits them, with preheat on the three solid-copper pins.
- Bench fit order: K1101 by hot air first (Q1102 is ≈ 2 mm from its body), then Q1101/Q1102 by iron.
- First power-up with Q1001/Q1002/Q1101/Q1102 not fitted is safe: the charger relay is form A and stays open (self-test flags a charger-relay fault: expected); the inverter remote stays in whatever state K1101 is in.

Parts for 2 boards (DigiKey, for consignment or for Chris):

| Part | Per board | 2 boards + spares | DigiKey stock | Unit $ | ≈ $ |
|---|---|---|---|---|---|
| Molex 0039300080 (2×4) | 1 | 3 | 29,179 | 1.45 | 4.35 |
| Molex 0039300060 (2×3) | 2 | 5 | 10,279 | 1.44 | 7.20 |
| Molex 0039300040 (2×2) | 1 | 3 | 12,772 | 1.29 | 3.87 |
| Molex 0039300020 (2×1) | 3 | 7 | 73,357 | 0.75 | 5.25 |
| Keystone 3517 clip | 4 | 10 | 115,559 | 0.34 | 3.40 |
| Diodes DMN61D8L-7 | 4 | 10 | 23,160 | 0.86 | 8.60 |
| (only if Q801/802 DNP) Infineon BSZ146N10LS5ATMA1 | 2 | 5 | 49,236 | 2.06 | 10.30 |
| **Total** | | | | | **≈ $33 (≈ $43 with Q801/802)** + shipping |

Prices: DigiKey qty-1, before quantity breaks. Nothing ordered.

## Email draft to support@nextpcb.com (Chris to send; replaces the earlier draft)
Subject: B-E115379AA8 BOM: replies, DNP lines and lead time

```
Hello,

For parts order B-E115379AA8 (BMS rev C, 2 sets), here are our answers. They also amend the special request on assembly order T-E115379AA8. We'd like all parts within 7 days if possible.

Please do NOT fit (DNP) these lines; we will solder them ourselves. K1101 stays DNP as before, with paste printed on its pads:
- J202, J203, J204, J205, J206, J207, J208 (lines 22-25, Molex headers)
- F201, F202 (line 20, Keystone 3517 clips)
- Q1001, Q1002, Q1101, Q1102 (line 33, DMN61D8L-7)

Substitutes:
- Q801, Q802: ISC018N08NM6 is not OK (80 V, 5x6). Please use Infineon BSZ146N10LS5ATMA1 (LCSC C3289340) or BSZ096N10LS5ATMA1 (LCSC C534695); either is fine. Please fit the same part number on both.
- C302, C303: CCTC TCC1206X7R475K500HT is OK.
- D301, D902: Brightking SMAJ15A is OK, provided the body is SMA (DO-214AC).
- R401-R405, R406/R407, R410, R902/R906, R1008, R1311: the offered alternatives are OK.
- U601: HXY USBLC6-2SC6 is OK (STMicroelectronics preferred if same lead time). This replaces our earlier "genuine ST only" request.
- D403: TI TSD12CDYFR is OK; please confirm the package is SOD-323 (DYF).

Genuine maker only (both are in stock at LCSC):
- U303: Texas Instruments TLV1117LV33DCYR (LCSC C15578), not DYW.
- Q903, Q904: onsemi MMBT3904LT1G (LCSC C81464).

U301 (LMR604305SBRAKRQ1) is quoted at 7-18 days. DigiKey has 2,890 in stock. Can you buy it from DigiKey, Mouser or TI and fit it within 7 days? If not, please tell us, and we will send it to you ourselves. In that case we would also send the headers, clips and DMN61D8L-7, so please tell us whether you could then fit those too.

Please send the updated quote and lead time, and don't make any other substitutions without asking.

Thanks,
Chris
```
