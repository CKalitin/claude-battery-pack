# `bms.pretty`: project footprints and land-pattern checks (2026-11-29)

All coordinates are KiCad footprint coordinates in mm, top view, **+x right, +y down**, origin = package centre.
The files are generated: edit `gen_footprints.py`, then run `python3 gen_footprints.py`.

## Library table
`hw/` had no `fp-lib-table` when this was written. It needs:

```
(fp_lib_table
  (version 7)
  (lib (name "bms")(type "KiCad")(uri "${KIPRJMOD}/bms.pretty")(options "")(descr "Project footprints"))
)
```

## What to use

| Part | Use this footprint | Stock footprint verdict |
|---|---|---|
| LMR604305SBRAKRQ1 | `bms:TI_RAK0009A_WQFN-HR-9_2.5x2mm` | none exists |
| BSZ146N10LS5ATMA1 | `bms:Infineon_PG-TSDSON-8_FL` | none exists |
| TPS259530DSGR | `bms:TI_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm[_ThermalVias]` | **FAIL** |
| FCX491ATA | `bms:Diodes_SOT89-3` | **FAIL** (land pattern; pin numbers pass) |
| SRP5030TA-3R3M | `Inductor_SMD:L_Bourns_SRP5030T` | PASS |
| USB4105-GF-A | `Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal` | PASS |
| TPS2116DRLR | `Package_TO_SOT_SMD:SOT-583-8` | PASS |
| EE2-5TNUH-L | `Relay_SMD:Relay_DPDT_Kemet_EE2_NUH_DoubleCoil` | PASS |
| Mini-Fit Jr 5569 (02, 04, 08, 10 circuit) | `Connector_Molex:Molex_Mini-Fit_Jr_5569-{02,04,08,10}A2_..._Horizontal` | PASS |

## New footprint: `TI_RAK0009A_WQFN-HR-9_2.5x2mm`
Source ✓: LMR60430-Q1 datasheet, TI SNAS875E (rev. Aug 2026): pin table 5-1 (p.4); drawing 4229353/J (04/2025), PDF pages 46 (outline), 47 (land pattern), 48 (stencil, 0.125 mm). Coordinates were read from the PDF's vector paths, not scaled off an image.

| Pin | Function | Copper (x; y) | Shape |
|---|---|---|---|
| 1 | VIN | -1.20…-0.60; -1.45…-0.755 | L: leg x -0.85…-0.60, foot y -1.10…-0.755, inner R0.1 |
| 2 | PGND | -1.25…1.25; -0.275…0.275 | bar, R0.1, **solder-mask defined** |
| 3 | SW | mirror of pin 1 (y → -y) | L |
| 4 | BOOT | -0.20…0.05; 0.80…1.45 | rect |
| 5 | PG | 0.55…1.20; 0.90…1.45 | L: leg x 0.55…0.85, foot y 0.90…1.10 |
| 6 | FB | 0.55…1.20; 0.40…0.65 | rect |
| 7 | MODE/SYNC | 0.55…1.20; -0.65…-0.40 | rect |
| 8 | RT | mirror of pin 5 (y → -y) | L |
| 9 | EN | -0.20…0.05; -1.45…-0.80 | rect |

- Corners R0.05. Pins 1 and 3–9: mask expansion 0.05 (TI: "0.05 max", NSMD preferred).
- Pin 2 mask opening: x ±1.20; 0.45 tall for x < -0.059, 0.30 tall for x > 0.069, with TI's curved step between. Drawn as an unnumbered F.Mask pad.
- Paste: pins 1 and 3 have a 0.21 wide leg (x -0.85…-0.64). Pin 2 has two windows: x -1.20…-0.10, y ±0.205 and x 0.10…1.20, y ±0.15 (TI: 84 % coverage). Pins 4–9 = copper.
- Body 2.0 × 2.5, courtyard ±1.50 × ±1.70.
- ⚠️ **Copper gap pin 2 ↔ pins 6/7 is 0.125 mm** (TI's own pattern). The footprint carries a 0.12 mm local clearance. The fab must hold ≤ 0.125 mm spacing on the top layer: fine for 1 oz, ⚠️ check before choosing 2 oz outer copper.
- Vias are not in the footprint. TI shows optional ⌀0.2 vias in pad 2 at x = -0.7, 0, +0.7 (y = 0) and asks for them filled, plugged or tented.

## New footprint: `Infineon_PG-TSDSON-8_FL`
**The datasheet has no land pattern** (Rev. 2.3, p.10 has only outline PG-TSDSON-8-U03). The pattern comes from Infineon's package drawing:

- ✓ Package: <https://www.infineon.com/part/BSZ146N10LS5> links package **PG-TSDSON-8-26** (read 2026-11-29).
- ✓ Drawing: <https://www.infineon.com/assets/row/public/packages/202/footprint_download/infineon-pg-tsdson-8-26-pdf-footprint-en.pdf> (no revision field; PDF modified 2024-01-15). Saved as `../../design/datasheets/BSZ146N10LS5_footprint_PG-TSDSON-8-26.pdf`.
- ✓ Cross-check against the datasheet outline: source width 1.64 = D2, drain width 2.29 = D1, drain depth from the body edge 2.11 = E1.
- ⚠️ Other PG-TSDSON-8 variants (-32, -33, -39, -44, …) have different dimensions. Don't swap them in.

| Pad numbers | Function | Copper (x; y) | Mask opening |
|---|---|---|---|
| **1, 2, 3** | **Source** | -1.195…0.545; 0.95…1.95 (three abutting strips) | comb: x -1.145…0.495, y 1.00…1.90, notches 0.31 × 0.45 |
| **4** | **Gate** | 0.755…1.195; 0.95…1.95 | 0.34 × 0.90 |
| **5, 6, 7, 8** | **Drain** (leads + tab) | -1.195…1.195; -1.95…0.51 (four abutting strips, 5 right → 8 left) | comb: x ±1.145, y -1.90…0.46, notches 0.31 × 0.65 |

- Top view: pin 1 bottom-left, 4 bottom-right, 5 top-right, 8 top-left.
- Works with a symbol S = 1,2,3, G = 4, D = 5,6,7,8 (e.g. `Transistor_FET:Si4162DY`). All of 5–8 must be on the drain net (likewise 1–3 on source): the strips overlap by 0.01 mm. A symbol with a single drain pin "5" would short against 6–8 in DRC.
- Solder-mask defined: copper extends 0.05 beyond each opening. This is read from the -26 drawing (grey copper outside the opening outline); sister drawings -32 and -40 state it in words.
- Paste (R0.075), as drawn: drain 4 × 0.24 × 0.60 at y -1.55; 2 × 0.24 × 1.40 at x ±0.975, y -0.35; centre 1.09 × 1.40; source 2 × 0.67 × 0.35 at x -0.76 / 0.11, y 1.225; 3 × 0.24 × 0.30 at y 1.70; gate 0.24 × 0.70 at y 1.50. ⚠️ This drawing gives no stencil thickness (sister drawings: 0.13 mm).
- Body 3.3 × 3.3, courtyard ±1.95 × ±2.20. Thermal vias are left to layout.

## Corrected copy: `TI_DSG0008A_…` (TPS259530)
Source ✓: TPS2595 datasheet SLVSE57C; drawing DSG0008A 4218900/E (08/2022), PDF pages 46–48.

| | Stock `Texas_DSG0008A_…_ThermalVias` | TI | Corrected copy |
|---|---|---|---|
| Signal pad (x × y) | **0.60** × 0.25 | 0.50 × 0.25 | 0.50 × 0.25 |
| Pad centres x; y | ±0.95; ±0.25, ±0.75 | same | same |
| Exposed pad | 0.9 × 1.6 | same | same |
| EP paste | 2 × **0.83 × 0.74** at y ±**0.40** | 2 × 0.90 × 0.70 at y ±0.45 (87 %) | per TI |
| Corner radius | 0.0625 | 0.05 | 0.05 |
| Vias | ⌀0.2 at y ±0.55 | same | same (`_ThermalVias` only) |

- Pins: 1 dVdt, 2 EN/UVLO, 3–4 IN, 5 OUT, 6 FLT, 7 ILM, 8 GND, **9 = exposed pad (GND)**.
- Mask expansion 0.05 (TI: "0.07 max").
- ⚠️ `_ThermalVias`: 0.2 mm drills under paste. Order them filled and capped (TI recommends filled/plugged/tented), and allow 0.2 mm drill in board setup. Otherwise use the variant without vias and place vias outside the paste.

## Corrected copy: `Diodes_SOT89-3` (FCX491ATA)
Source ✓: FCX491A datasheet, Diodes DS33055 Rev. 6-2 (Jan 2024), p.1 (pin out) and p.6 (suggested pad layout).

| | Stock `SOT-89-3` (Microchip pattern) | Diodes (copy) |
|---|---|---|
| Pads 1, 3 (x × y) | 1.30 × 0.90, x -2.60…-1.30, y ±1.50 | 1.73 × 0.58, x -2.50…-0.77, y ±1.50 |
| Pad 2 neck | x -2.60…-1.125, y ±0.45 | x -2.50…-1.00, y ±0.38 |
| Pad 2 tab | x -1.125…2.00, y ±0.867 | x -1.00…2.03, y ±0.9665 |

- **Pin numbers: 1 = Base, 2 = Collector (middle lead + tab), 3 = Emitter.** `Transistor_BJT:Q_NPN_BCE` is correct. Diodes labels the leads E, C, B without numbers; the numbers follow the standard SOT-89 order used by the stock footprint.
- No stencil drawing from Diodes; paste = copper.

## Library footprints that passed

### `L_Bourns_SRP5030T` vs SRP5030TA (Bourns REV. 11/26, p.1) ✓
Pads 2.0 × 1.8 at x ±2.25 = Bourns 6.5 overall, 2.5 gap, 1.8 tall. Courtyard covers the 5.7 ± 0.3 × 5.2 ± 0.2 body.

### `USB_C_…GCT_USB4105…` vs GCT drawing (rev 18/12/23, sheet 1) ✓
Pad x ±0.25/0.75/1.25/1.75 (0.30 wide), ±2.4/±3.2 (0.60 wide), 1.15 long; peg holes ⌀0.65 at 5.78 spacing, 3.68 from the rear slots; shield slots at x ±4.32, 4.18 apart, 0.6 × 1.7 drill / 1.0 × 2.1 pad and 0.6 × 1.4 / 1.0 × 1.8; board edge 2.60 beyond the front slots; pin order matches.
- The shield slots have paste (pin-in-paste). The default shell stake (0.95 mm, no suffix) doesn't pass through a 1.6 mm board.

### `SOT-583-8` vs TI DRL0008A 4224486/G (TPS2116 datasheet SLVSFG1A, pages 22–24) ✓
8 × 0.67 × 0.30, R0.05, x ±0.74, y ±0.25/±0.75; stencil = copper.

### `Relay_DPDT_Kemet_EE2_NUH_DoubleCoil` vs KEMET R7002_EC2_EE2 (2026-07-15), pages 2, 3, 6, 9 ✓
- Pads 2.0 (across rows) × 1.11; row spacing 6.29 (V, NUH); pin offsets 0, 5.08, 7.62, 10.16, 12.70.
- Numbering, top view: **1, 3, 4, 5, 6 down the left; 7, 8, 9, 10, 12 up the right** (no 2 or 11). This is the datasheet's p.3 bottom view mirrored.
- Set coil: **1 (+), 12 (−)**. Reset coil: **6 (+), 7 (−)**. Coils are polarised.
- Contacts: commons **4** and **9**. Reset position: 4–3 and 9–10 closed. Set position: 4–5 and 9–8 closed.
- ⚠️ **Reflow limit 240 °C peak** (p.7). A typical lead-free profile runs hotter: put this in the PCBA notes.

### Mini-Fit Jr 5569 right angle vs Molex 55690002-SD Rev. A2, sheet 1 (`039300020_sd.pdf`) ✓
- Pin holes ⌀1.80, pitch 4.20, rows 5.50; peg holes ⌀3.00 NPTH, 7.30 behind the pin-1 row.
- Pegs: 02: one, in line with pin 1; 04: one, centred (x 2.1); 08: x 0 and 12.6; 10: x 0 and 16.8.
- Pin 1: end of the row nearest the pegs; second row starts under it (02: 1–2; 04: 1–2 / 3–4; 08: 1–4 / 5–8; 10: 1–5 / 6–10). Board ≤ 1.78 mm.
- ⚠️ Ordering note, not a footprint issue: sheet 2 lists the 39-30-10x2 numbers (gold, 94V-0) as bulk packed and "not recommended, for new applications use the tray packed part numbers". Sheet 4 lists tray-packed 30 µin gold natural 94V-0 (`5569-xxA2GS-210-T`): 50-36-1756 / -1766 / -1786 / -1796 for 02 / 04 / 08 / 10.

## Verification done
- All five new files load in KiCad 10.0.8 `pcbnew` and are stored in `kicad-cli fp upgrade` format. Copper, mask and paste were rendered from pcbnew's own geometry and compared by eye with the drawings.
- Test board with the intended nets (0.2 mm default clearance, 0.2 mm minimum drill): **DRC 0 violations**, including solder-mask bridges. The only items were expected unrouted connections.
- ⚠️ No 3D model on the RAK0009A or TSDSON footprints. The DSG and SOT-89 copies point at KiCad's stock STEP names.
- ⚠️ Not checked: a PCBWay/NextPCB DFM pass on these pads.
