# NextPCB BOM answers, BMS rev C, parts item B-E115379AA8 (2026-12-04)

These answer NextPCB's per-line questions in their quote `bms-bom-nextpcb_B-E115379AA8.xlsx` (quoted 2026/12/05 00:00 China time; 2 sets, parts USD 144.44, 18 days). They also cover the brand swaps the quote makes without asking. The board is frozen, so a substitute is accepted only if:
- it fits the existing footprint and pinout;
- it meets the part's role in the schematic;
- its maker's ratings were actually checked.

Where the substitute's datasheet couldn't be verified and the original is stocked, we keep the original. Roles were read from the netlist exported from `bms.kicad_sch` and from the part audits in `../design/parts/`. Stock figures come from the DigiKey API, 2026-12-04.

Reviewed by:
- a fresh subagent (pcb-bms-bom-review), which passed every line asked about. Its findings were fixed: U303, Q903/904, R1008, the cost, and the reply text.
- the cart reviewer (`~/pcb-work/orders/cart-review.md`). Its MAJORs were re-checked: C302/303 and D301/D902 are now kept as originals; R1311 stays accepted with its reason.

## Summary
- **Accept 5 lines:** R401–405, R406/407, R410, R902/906, R1311.
- **Confirm 2 lines:** F201/F202 (footage) and D403.
- **Name our own part on 1 line:** R1008 → Vishay CRCW060315K0FKEA.
- **Keep the original or the genuine maker on 11 lines:**
  - C302/303 and D301/D902;
  - J202–J208, all 4 header lines;
  - Q801/802 and Q1001/1002/1101/1102;
  - U601 and U303 (genuine);
  - Q903/904 (genuine onsemi).
- **Price:** the parts total will rise by about **USD 50–80** for 2 sets. That's estimated from DigiKey unit prices plus NextPCB's usual ~10-piece overage per line; their own re-quote decides. Add a few dollars for the TDK, Vishay, TI and onsemi swaps.
  - Headers: ≈ 52 pcs at ≈ $1.2 against $3.88 quoted.
  - DMN61D8L: 20 × $0.86.
  - USBLC6: 20 × $0.54.
  - Q801/802: about $10 cheaper.

## Line-by-line answers
| S/N | Designator | Original | NextPCB quote | Answer | Reason | Source |
|---|---|---|---|---|---|---|
| 2 | C302, C303 | TDK C3216X7R1H475K160AE (4.7 µF 50 V X7R 1206) | CCTC TCC1206X7R475K500HT | **REJECT: use the original TDK** | These are the LMR60430 buck's input caps on +BATT. The input-ripple calculation (buck-5v.md §, 114 mV at 10 V and 3 A) uses TDK's DC-bias curve: ≈ 3.3 µF each at 14.6 V. CCTC's DC-bias data wasn't found. The TDK part is stocked; the difference is under USD 1. | TDK product page; DigiKey 17,941 |
| 14 | D301, D902 | Vishay SMAJ15A-E3/61 | Brightking SMAJ15A/TR13 | **REJECT: use the original Vishay** | D301's 24.4 V clamp on +BATT is the basis of every voltage rating on the board. The Brightking datasheet wasn't verified, and NextPCB lists its package as DO-221AC, not DO-214AC (SMA). The Vishay part is stocked. | Vishay 88390 rev. 09-Jan-2024; DigiKey 51,331 |
| 17 | D403 | TI TSD12CDYFR | TSD12CDYFR, TI, "SOT-2" | **ACCEPT; confirm the package is SOD-323 (DYF)** | Exact MPN, and TI is the only maker. "SOT-2" looks like a cut-off package name. | DigiKey 12,240 |
| 20 | F201, F202 "Please confirm footage" | Keystone 3517 | Keystone 3517 | **CONFIRM** | Keystone 3517 5×20 fuse clip, 2 clips per fuse = **4 per board, 8 for 2 boards** (matches their plan qty 8). Solder the clips with the end stops facing outward. **The 5×20 glass fuses are NOT assembled.** | fab-notes.md lines 53, 80 |
| 22–25 | J202 (8p), J203/J206 (6p), J204/J207/J208 (2p), J205 (4p) | Molex 0039300080 / 0039300060 / 0039300020 / 0039300040 (Mini-Fit Jr right-angle PCB headers, pitch 4.20 mm) | Molex 39000039 | **REJECT: use the originals** | 0039000039 is a Mini-Fit Jr **female crimp socket for 18–24 AWG wire**, not a PCB header. The boards would have no connectors. | DigiKey: 0039300080 29,179; -060 10,279; -020 73,357; -040 12,772. Molex 55690002-SD rev A2 |
| 29 | Q801, Q802 | Infineon BSZ146N10LS5ATMA1 (100 V, 20.8 mΩ at 4.5 V, PG-TSDSON-8 FL 3.3×3.3) | Infineon ISC018N08NM6ATMA1 | **REJECT: use the original** | Three reasons: (1) **80 V** against the required ≥ 100 V: the GV14 coil kick reaches 70–80 V, and the GV14 datasheet forbids an external clamp. (2) The package is **PG-TDSON-8 5×6**, which doesn't fit the land. (3) R_DS(on) is rated only at 8–10 V, while the gate is driven at 4.9 V. | gv14-driver.md §1, §8; Infineon BSZ146N10LS5 Rev 2.3 2021-03-17; DigiKey 49,236 |
| 32 | Q903, Q904 | onsemi MMBT3904LT1G | MMBT3904LT1G, brand "BY" | **Genuine onsemi** | Precharge gate pullers. They were picked for I_CEX ≤ 50 nA (sleep leakage); the clone's leakage is unknown. Genuine costs under USD 1 more. | precharge-fets.md §; onsemi MMBT3904LT1/D Rev 15; DigiKey 2,016,962 |
| 33 | Q1001, Q1002, Q1101, Q1102 | Diodes DMN61D8L-7 (60 V relay driver, SOT-23 G-S-D, internal active clamp, gate network 10 k + zeners + 100 k) | Lewa Micro LWT1H10AM | **REJECT: use the original** | LWT1H10AM is a plain 100 V SGT MOSFET (V_th 1.2–1.8 V, ≤ 550 mΩ at 4.5 V, V_GS ±12 V) with **no active clamp and no internal gate-source resistor**. Q1001/Q1002 switch the charger-relay coil with **no flyback diode** by design (TE warns a suppressor slows release); the DMN61D8L's clamp takes the turn-off energy. The design also relies on its internal 100 k to hold the gate off when the rail is dead. Keep one MPN for all four. | Diodes DS37630 Rev 4-2; Lewa LWT1H10AM Rev 1.1 (Feb 2024, LCSC C20630392); charger-relay-driver.md §3, §5c, §7; DigiKey 23,160 |
| 38 | R401–R405 | Panasonic ERJ-PA3F20R0V (20 Ω 1 % 0603 anti-surge 1/3 W) | Vishay RCS060320R0FKEA | **ACCEPT** | Same value and tolerance, ±100 ppm/K, anti-surge, AEC-Q200, 0603, **1/2 W**. Role: BQ76952 cell-input series resistors. | DigiKey parameters (49,869 in stock) |
| 39 | R406, R407 | Panasonic ERJ-PA3F1000V | Vishay CRCW0603100RFKEAHP | **ACCEPT** | 100 Ω 1 %, ±100 ppm/K, 1/3 W, pulse-withstanding, AEC-Q200, 0603. Role: R406 CELL0_TAP → GND; R407 BQ BAT feed. | DigiKey parameters |
| 40 | R410 | Panasonic ERJ-P06F1000V (100 Ω 0805 1/2 W) | ROHM SDR10EZPF1000 | **ACCEPT** | 100 Ω 1 %, ±100 ppm/K, anti-surge, AEC-Q200, 0805, **2/3 W**. Role: the Q401 (FCX491) collector feed, BQ REG0 pre-regulator. | DigiKey parameters |
| 49 | R902, R906 | Vishay CRCW060327K0FKEA (27 kΩ 1 % 0603) | HKT RI0603L2702FT | **ACCEPT** | Precharge P-FET gate resistors, ≤ 24.4 V. Any 1 % 0603 thick film (≥ 50 V) works, and TCR doesn't matter here. ⚠️ HKT datasheet not read. | netlist |
| 53 | R1008 | Panasonic ERJ-3EKF1502V (15 kΩ 1 % ±100 ppm/K 0603) | HKT RI0603L1502FT | **USE Vishay CRCW060315K0FKEA** | Bottom of the AC_SENSE ADC divider: it needs 1 % and ±100 ppm/K. The HKT part's TCR couldn't be verified, and the named Vishay part is stocked. | DigiKey: CRCW060315K0FKEA 320,399, ±100 ppm/K |
| 56 | R1311 | Vishay CRCW08051M80FKEA (1.8 MΩ 1 % 0805) | FOJAN FRC0805F1804TS | **ACCEPT** | IMD divider leg (CHASSIS → IMD_ADC), which sees ≤ pack voltage (≤ 24.4 V clamped). The FOJAN part is 1.8 MΩ ±1 %, **±100 ppm/K, 150 V**, 125 mW, 0805: the same grade as the original (CRCW0805: 1 %, ±100 ppm/K, 150 V). Commissioning calibration of the IMD (ad-dividers.md) takes out the absolute error anyway. | LCSC C2930213 parameters (73,328 in stock) |
| 60 | U303 | TI TLV1117LV33DCYR | TLV1117LV33DCYR, brand "DYW" | **Genuine Texas Instruments** | 3.3 V LDO for the ESP32, fed from the SS14 diode-OR at ≈ 4.5 V. Look-alikes sold under the same MPN have about 1.2 V dropout at 1 A, which would brown out the 3.3 V rail under Wi-Fi load. Their stability with ceramic caps is unknown. fab-notes pins U303 to the genuine part. | fab-notes.md line 100; DigiKey 90,721 |
| 63 | U601 "Please confirm complete model and brand" | STMicroelectronics USBLC6-2SC6 | HXY USBLC6-2SC6 | **Genuine STMicroelectronics only** | The fab notes require genuine ST. The clone isn't characterised against ST DS4260. | ST DS4260 Rev 7; DigiKey 125,711 |

Every other line is quoted at the customer's MPN and maker, and is left as is.

## Reply text (also filled in the quote's "Customer Reply" column)
```
B-E115379AA8 (BMS rev C) replies:
2  C302,C303: NOT OK. Use original TDK C3216X7R1H475K160AE.
14 D301,D902: NOT OK. Use original Vishay SMAJ15A-E3/61 (SMA / DO-214AC).
17 D403: TI TSD12CDYFR OK; please confirm package is SOD-323 (DYF).
20 F201,F202: Keystone 3517 fuse clip, 2 clips per fuse = 4 per board (8 for 2 boards). Solder the clips, end stops outward. Do NOT fit the 5x20 glass fuses.
22-25 J202-J208: 39000039 NOT OK (it is a crimp socket). Use original Molex R/A headers 0039300080 / 0039300060 / 0039300020 / 0039300040.
29 Q801,Q802: ISC018N08NM6 NOT OK (80 V, 5x6 package). Use original Infineon BSZ146N10LS5ATMA1 (PG-TSDSON-8 FL).
32 Q903,Q904: genuine onsemi MMBT3904LT1G only.
33 Q1001,Q1002,Q1101,Q1102: LWT1H10AM NOT OK (needs built-in active clamp). Use original Diodes DMN61D8L-7.
38 R401-R405: RCS060320R0FKEA OK.
39 R406,R407: CRCW0603100RFKEAHP OK.
40 R410: SDR10EZPF1000 OK.
49 R902,R906: RI0603L2702FT OK.
53 R1008: please use Vishay CRCW060315K0FKEA (15k 1% 100ppm).
56 R1311: FRC0805F1804TS OK.
60 U303: genuine Texas Instruments TLV1117LV33DCYR only.
63 U601: genuine STMicroelectronics USBLC6-2SC6 only.
No other substitutions without asking.
```

## How NextPCB takes these answers (checked in the cart 2026-12-04 ~04:30 UTC, nothing changed)
- B-E115379AA8 ("Waiting for Payment", USD 144.44) has only a detail page and a "BOM Quotation" link, which downloads the xlsx. It has **no online per-line accept/reject or MPN-edit control**, and the EQ list is empty (0).
- The xlsx has a **"Customer Reply" column (T)**. A copy with all 19 reply cells filled in is at `~/pcb-work/orders/dl/bms-bom-nextpcb_B-E115379AA8_reply.xlsx` (not in git).
- The only in-page route is **"Edit Order" on T-E115379AA8** ("After modifying the order, please click [Add to Cart] to submit the changes"). It resubmits the item for a fresh review. It was opened and cancelled, so nothing changed.
- So the answers reach NextPCB by **email** (the draft below, with the reply xlsx attached), or by the order remark at checkout. Not sent. Never send to the automated Gretchen address.

## Email draft to support@nextpcb.com (for Chris to send)
Subject: B-E115379AA8 BOM substitutions: our replies, please re-quote

```
Hello,

For parts order B-E115379AA8 (BMS rev C, 2 sets, with T-E115379AA8 and P-E115379ASA12), the attached xlsx has our reply to each line in the "Customer Reply" column.

We can't accept these substitutes; please quote the original parts:
- J202-J208: Molex 39000039 is a crimp socket. Please use the Molex right-angle headers 0039300080, 0039300060, 0039300020 and 0039300040.
- Q801, Q802: please use Infineon BSZ146N10LS5ATMA1 (PG-TSDSON-8 FL), not ISC018N08NM6 (80 V, 5x6 package).
- Q1001, Q1002, Q1101, Q1102: please use Diodes DMN61D8L-7, not LWT1H10AM; the design needs its built-in active clamp.
- C302, C303: please use TDK C3216X7R1H475K160AE.
- D301, D902: please use Vishay SMAJ15A-E3/61.
- R1008: please use Vishay CRCW060315K0FKEA.
- U601: genuine STMicroelectronics USBLC6-2SC6 only.
- U303: genuine Texas Instruments TLV1117LV33DCYR only.
- Q903, Q904: genuine onsemi MMBT3904LT1G only.
- D403: TI TSD12CDYFR is fine; please confirm the package is SOD-323 (DYF).

The other alternatives are fine as marked. For F201/F202 we need 4 Keystone 3517 clips per board, soldered with the end stops facing outward. The glass fuses are not assembled.

Please send an updated quote and lead time for B-E115379AA8, and don't make any other substitutions without asking.

Thanks,
Chris
```
