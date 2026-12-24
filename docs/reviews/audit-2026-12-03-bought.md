# Bought-parts audit: Claude battery pack v17 (independent reviewer, 2026-12-03)

Scope: every bought part (non-SendCutSend) in docs/bom.md §2–3, docs/lid-parts.md, docs/harnesses.md, docs/torque.md, spec/interface.md, docs/contactor-mounting.md, cad/bay17.py.
Method: DigiKey ProductInformation V4 API (read 2026-12-03, USD, qty 1, US site), web search, Sensata GV14 datasheet PDF (Rev 28-Apr-2022, via RS mirror), Blue Sea 5189 product page read in Chrome (tab closed). Eaton, Blue Sea's installation PDFs, GlobalSpec, Mouser and McMaster refused automated fetches (HTTP 403).
"Stock" = the DigiKey API's QuantityAvailable unless another source is named. "None" = DigiKey lists the part but has no stock.

## 1. Two engineering questions

### Q-a. MRBF 250 A against the "500 A for 30 s" hardware rating (spec/interface.md row "DC out", D37): **FAIL**
Source: Blue Sea 5189 (MRBF 250 A) product page, "Trip Delay Curve", one curve for 175/200/225/250/300 A as % of rated current, with Upper and Lower bands. Read in Chrome 2026-12-03 and saved as `mrbf_250_tcc_bluesea.png` next to this report. The image is undated, and the Eaton datasheet itself couldn't be fetched ⚠️. The page also gives the interrupt rating: 10,000 A at 14 VDC ✓.

| Current | % of 250 A | Nominal opening time | Fastest (Lower band) | Slowest (Upper band) |
|---|---|---|---|---|
| 500 A | 200 % | **≈ 10 s** | **≈ 0.2 s** | ≈ 60–70 s |
| 400 A | 160 % | ≈ 40–60 s | ≈ 1 s | ≈ 300 s+ |
| 340 A | 135 % | ≈ 500 s | ≈ 5 s | ≈ 2,000 s |

- **Most current it carries for 30 s:** about 170 % ≈ **425 A** on the nominal curve. A guaranteed 30 s (from the Lower band) is **below 135 % ≈ 340 A**; the band stops at 135 %.
- **So:** a 500 A burst opens the main fuse in about 10 s on average, and possibly in under 1 s. The fuse is also the service disconnect, so a blown fuse leaves the pack dead in the field.
- **Fix options:**
  - (1) Change the D37 hardware rating to what the fuse supports, about 300 A for 30 s (marked ⚠️ until Eaton's own curve is read).
  - (2) Use MRBF 300 A, which is on the same curve: 500 A is then 167 %, nominal ≈ 35 s, with the same lower-band risk. Check that the 10 AWG branch wiring is unaffected and that the GV14 and copper are fine at 300 A.
  - (3) Keep the firmware burst limit at or below ≈ 340 A for 30 s.
  - Eaton's own data sheet or time-current curve PDF has to be read before the number is final.

### Q-b. Sensata GV141BAX: breaking current vs direction: **PASS for discharge, with two caveats**
- **The datasheet says** (Sensata GV14, Rev 28-Apr-2022, p.4 notes): "Power switching lifecycles are based on current flow from A1(+) to A2(−). For best breaking performance … current flows from A1(+) to A2(−) … opposite direction … contact GIGAVAC". Direction doesn't matter for making or carrying ✓. The "DC power switching cycles" chart's current axis runs **0–400 A only** ✓ (confirmed from the PDF text). Nothing is rated above 400 A.
- **As installed** (cad/bay17.py docstring): pack+ → 5191 → MRBF 250 → strap → bus_mod_in → **GV14 A1 → A2** → + rail → 2151 and SB175+. **Discharge runs A1 → A2 ✓.** D32 and D43 also record that the contactor must not be rotated.
- **Caveat 1, charging is reversed:** charger current enters at the 2151 on the + rail (the A2 side), so it flows **A2 → A1** (up to 20 A, NPB-360). Opening the GV14 while charging breaks in the direction Sensata doesn't rate. Charging through the SB175 is reversed too. Rule for firmware: open the charger relay first, then the GV14. Also state that the SB175 isn't a charge input (or ask Sensata). **MINOR**
- **Caveat 2, break current:** the firmware over-current trip that opens the GV14 must be at or below 400 A. Above that, the fuse must clear the fault, not the contactor. That matters because D37 allows 500 A bursts. **MAJOR**, tied to Q-a.
- Small inconsistency: D43 puts "A1 at −y"; bay17.py puts A1 at "+x +y" after D48 turned it. Both treat A1 as the line side, so it doesn't matter electrically.
- GV14 continuous carry: 400 A with 4/0, 350 A with 2/0 (datasheet chart labels). Carry time at 500 A isn't readable from the text ⚠️ not verified.

## 2. Part-by-part table

| # | Part | MPN | Source, date, price | Stock | Fit check | Result | Evidence |
|---|---|---|---|---|---|---|---|
| P1 | Cells | EVE LF105, Grade A, welded M6 studs | Docan quote $55 each, valid to **6 Dec** | Docan "USA stock" (not re-checked) | M6 stud thread and nut torque unknown (torque.md) | ⚠️ | bom.md; quote expires in 3 days |
| P2 | Charger | MEAN WELL NPB-360-12TB | DigiKey $87.80, 2026-12-03 | **DigiKey: not in stock** (17 wk per a search snippet); TRC Electronics 161 and element14 36 (search snapshots ⚠️) | 20 A max, TB output ✓; 30 A MRBF branch ✓ | ⚠️ | DigiKey API; TRC/element14 listings |
| P3 | Inverter | MEAN WELL NTS-400P-112 | DigiKey $128.09; BOM WI Automation $133.27 + DHL | **DigiKey: not in stock** | 400 W cont., 800 W surge; 50 A MRBF; ≈ 42 A at 10.5 V on 45 A PP45 contacts (93 %) | ⚠️ | DigiKey API. Fallback NTS-250P-112: **in stock, $121.92** |
| P4 | Fan | Same Sky CFM-8015CF-130-301 | DigiKey $8.81 | in stock | 12 V, 3.12 W = 0.26 A ≤ CN100 0.4 A ✓; 2-wire; 15.4 mm thick (BOM says 15) | PASS | DigiKey parameters |
| P5 | Fan screws | **none** ("thread-forming M5 × 10") | – | – | Standard 80 mm fan screws are #6-32 thread-forming, not "M5"; rear-plate holes are typed "M5" (5.3–5.5) in fasteners17 | **FAIL** (generic) | bom.md P5 |
| P6 | Contactor | Sensata GV141BAX (upright, 12 V dual coil, 38 cm leads, no aux) ✓ decoded from ordering table | **DigiKey $168.40**, 2026-12-03 (BOM: ECCO $111.07, 2026-11-24, not re-checked) | in stock | M8 × 1.25 studs, 10 N·m max ✓; 400 A, 100 V | PASS, re-price | GV14 DS Rev 28-Apr-2022 |
| P7 | 5191 block | Blue Sea 5191 | Defender $31.99 (2026-11-25) | not re-checked | Mounts on 3/8" (M10) ✓ (bay: M10 bolt); output stud "M8 (5/16"-18)" per a retailer, which is contradictory (M8 × 1.25 ≠ 5/16-18) ⚠️; 75 in-lb max ✓ | ⚠️ | Blue Sea page via search |
| P8 | 2151 block | Blue Sea 2151 | Defender $46.99 (2026-11-24) | not re-checked | Same stud question; takes 5/16" rings | ⚠️ | same |
| P9 | Fuses | Eaton/Blue Sea MRBF 250 / 50 / 30 (Blue Sea 5189 / 5177 / 5175) | Fisheries $22.08 (2026-11-25) | not re-checked. DigiKey has no Eaton MRBF; Egis 3603-250B is MRBF-format, $16, in stock (interrupt rating unread ⚠️) | 10 kA at 14 V ✓ ≥ 6.9 kA; **250 A fails 500 A for 30 s (Q-a)**; 50 A inverter runs at 41–42 A = 82–84 % of rating in a warm box ⚠️ | **FAIL** (rating) | Blue Sea 5189 page |
| P10 | Charger relay | TE V23134-B1052-C642 = **TE 3-1393303-4** (DigiKey alias) | **DigiKey $16.74** | in stock | 60 A (85 °C), 12 V coil, 6.3 mm QC tabs ✓ vs 20 A | PASS | DigiKey API |
| P10b | Relay receptacles | **not named** ("4 × 6.3 mm and boots") | – | – | P1a/P1b need a **10 AWG** 6.3 mm receptacle (exists, e.g. TE PIDG .250 12-10 AWG ⚠️ not looked up); coil 85/86 tab size unconfirmed | **FAIL** (generic) | harnesses.md P1a |
| P11 | SB175 | housing **not named**; 180BBS contacts | **6810G1 (grey) $7.89, in stock; 180BBS $41.55 each, DigiKey US none in stock** (e-sonic snapshot 78 at $33.22 ⚠️) | 180BBS **not in stock at DigiKey US** | 180BBS ¼-20 studs, lock nuts included (Anderson) ✓ | **FAIL** (price, stock, MPN) | BOM $26 vs real ≈ $91 |
| P12 | PP45 | Anderson 1327, 1327G6, 261G2-LPBK | $0.73 / $0.73 / $1.13 | all in stock | 261G2: 10–14 AWG ✓ (P3/P4 10 AWG), 45 A | PASS | DigiKey API |
| P13a | Inlet | Schurter 6162.0156 | $3.58 | 138 | **For a 1.5 mm panel; lid is 1.6 mm + powder coat ≈ 1.7–1.8 mm** | **FAIL** until masked or swapped to 6162.0025 (2 mm, 28 mm deep) | lid-parts.md trap 3 |
| P13b | Outlet | Qualtek 739W-X2/04 | $2.27 | in stock | 0.8–1.8 mm panel (marginal with coat); rated 10 A on a 15 A NEMA face (load 3.3 A ✓) | ⚠️ | DigiKey; lid-parts.md |
| P13c | Wake button | E-Switch PV1F240SS | $10.19 | in stock | Silver contacts at 1 mA (no wetting current yet); 2.8 mm tab thickness unknown | ⚠️ | DigiKey; lid-parts.md |
| – | FASTONs and PE ring | TE 2-520184-2, 2-520194-2, 7-520366-2, 165297 | $0.34 / 0.35 / 0.44 / 0.55 | all in stock | 18 AWG UL1015 mains wire is ≈ 2.9 mm OD: insulation range of the 18–22 AWG insulated FASTONs not checked ⚠️ | PASS ⚠️ | DigiKey API |
| — | **bom.md still says P13 "parts not chosen, $30"** | | | | lid-parts.md chose them on 2026-12-03 | MINOR (doc) | |
| P14 | C13 right-angle lead end | L-com ACPWRC-C13LR | DigiKey $35.82 (BOM: l-com $28.09) | DigiKey none shown; l-com not checked | Field-wired, screw terminals, made for a **jacketed cord**: its cord clamp won't grip 3 loose 18 AWG wires (A1) ⚠️ | ⚠️ | DigiKey parameters |
| P15 | Wall cord 5-15P to C13 | **none** | – | – | – | **FAIL** (generic) | |
| P16 | Antenna + U.FL ≥ 250 mm | **none** ("Molex 146153 series") | – | – | – | **FAIL** (generic) | |
| P17 | Box-air NTC | Vishay NTCLE413E2103F102L (harnesses.md) | $1.65 | 4,227 | AWG30 leads need a splice (W1: vendor). **spec/interface.md says "no separate box NTC part"**, while the BOM and J9 have one: contradiction | ⚠️ | |
| P18 | Tesla shunt | 1016792-00-C | owned | – | – | PASS | |
| P19 | M6 316 rod | Zoro G9463097 | $10.15/m (BOM) | not verified (Zoro not fetched) | A4-70 ✓ per D36 | ⚠️ | |
| P20–P23 | Bumpers, edge trim, tapes | **none** | – | – | – | **FAIL** (generic) | |
| P24–P25 | Wire, lugs, Mini-Fit, ties | Mini-Fit is named: 39-00-0038 (18–24 AWG) ✓, 39-01-2020/2060/2080 ✓, headers 39-30-0060/0080 ✓, all in stock | | | **Lugs not named.** Ring sizes conflict (see M3) | ⚠️ | |
| – | Mains connectors | JST VHR-6N, SVH-21T-P1.1 | $0.17 / $0.04 | 40,792 / 1.07 M | SVH 18–22 AWG ✓ with 18 AWG; UL1015 OD vs VH insulation range ⚠️ | PASS ⚠️ | |
| – | CN301 | JST XHP-2 + "SXH-001T" | $0.10 | 175,727 | **"SXH-001T" has no suffix; the -P0.6 is 22–28 AWG, but H3 says 20 AWG** | **FAIL** | DigiKey API |
| – | Fan connector | XHP-3 (P25) | – | – | 2-wire fan into CN100 ✓ | PASS | |
| – | Deck-1 standoffs | M4 F-F hex, **25.5 mm** | – | – | Not stock. 25 mm M4 aluminium exists (Keystone 24458 / 24354, $0.94–1.19, 5,090 / 1,356; check which is F-F ⚠️) + 0.5 mm M4 shim (DIN 988, McMaster not checked ⚠️) | ⚠️ | DigiKey API |
| – | Nylon M4 25 mm F-F; M3 45 mm; M4 50 mm | Keystone 25526 / Davies SH1000-J / Würth 970500471 (steel) exist | $0.78 / 0.91 / 0.97 | 3,952 / 2,487 / 3,516 | Lengths exist; **BOM names no MPNs or materials** | ⚠️ | DigiKey API |
| – | Other fasteners (T-nuts, M8/M10 flange/thin nuts, inverter base screws, clinch nuts) | **none named** | – | – | Inverter screw thread and max depth unread; T-nut type unknown | **FAIL** (generic) | bom.md §3 |

## 3. Findings, ranked

### BLOCKER
- **B1. The 500 A / 30 s hardware rating is false for the 250 A MRBF.**
  - At 500 A the main fuse opens in ≈ 10 s nominal and possibly in about 0.2 s.
  - Guaranteed 30 s carry is under ≈ 340 A.
  - spec/interface.md "DC out" and D37 state 500 A for 30 s as a hardware rating.
  - Fix: re-rate the burst to ≤ 300–340 A for 30 s, or change the fuse and re-check the GV14 at 400 A break and the copper. Then read Eaton's own curve.
  - Evidence: Blue Sea 5189 trip curve (`mrbf_250_tcc_bluesea.png`).

### MAJOR
- **M1. The GV14 must never be asked to break above 400 A.** Sensata charts breaking only to 400 A, A1 → A2. The firmware's contactor-open threshold must be ≤ 400 A; above that, the fuse has to clear. Write this into the BMS spec (pcb lane).
- **M2. Blue Sea 5191/2151 stud thread is unresolved.** Listings give "M8 (5/16"-18)", and M8 × 1.25 and 5/16-18 don't interchange.
  - torque.md says "use the nuts supplied with the blocks", but whether nuts ship with the blocks isn't confirmed ⚠️.
  - A wrong nut cross-threads a purchased part, which can't be modified or replaced in place.
  - Fix: check one block with a thread gauge on receipt, and order a few of each kind of nut.
- **M3. Ring sizes contradict each other on the 2151 output studs.**
  - harnesses.md P1b and P3 specify a **3/8″ ring** on the 2151 charger and inverter studs.
  - H2 LOAD+ and Blue Sea say those studs are 5/16″/M8.
  - A 3/8″ ring on a 5/16″ stud sits off-centre and has less bearing area under the nut. The vendor drawings must say 5/16″ (M8) rings.
- **M4. SB175 line is under-priced and partly out of stock.**
  - Housing not named. Recommend 6810G1, grey, $7.89, in stock.
  - 180BBS is **not in stock at DigiKey US** at $41.55 each; another seller's snapshot shows 78 at $33.22 ⚠️.
  - Real line ≈ $75–91 vs the BOM's $26. Re-quote, and check the lead time now.
- **M5. Both MEAN WELL converters are not in stock at DigiKey.**
  - The charger is stocked elsewhere (TRC 161 / element14 36, search snapshots ⚠️).
  - The inverter is already gated by the 15 Dec cut-off (MB-6). The NTS-250P-112 fallback is **in stock**.
- **M6. The lid inlet can't latch on the coated lid.** The 6162.0156 latches a 1.5 mm panel; the coated 1.6 mm lid is ≈ 1.7–1.8 mm. Either mask the cutout edges and confirm the bare thickness, or switch to 6162.0025 (2 mm panel, 28 mm deep, which fails the 25 mm envelope). Pick one before the SCS order: the cutout and masking go on the lid drawing.
- **M7. CN301 lead gauge doesn't match the crimp.** H3 lists 20 AWG for J7 → CN301, but the XH crimp (SXH-001T-P0.6) takes 22–28 AWG. Use 22 AWG for that branch, and write full crimp part numbers (SXH-001T-P0.6) on the harness drawings.
- **M8. Price drift on the contactor.** GV141BAX is now $168.40 at DigiKey vs $111.07 in the BOM (ECCO, 9 days old). Re-check ECCO before ordering.

### MINOR
- **m1. Charging current runs A2 → A1 through the GV14.** Firmware should open the charger relay before the GV14, and no charging through the SB175 unless Sensata confirms reverse breaking.
- **m2. The 50 A inverter MRBF runs at 82–84 % of rating continuously** in a warm box. The curve carries 100 % indefinitely, but there's no derating margin; watch for nuisance opening in the 400 W bench test.
- **m3. Doc drift:**
  - BOM P13 is "not chosen", but lid-parts.md chose the parts.
  - P4 lists the fan as 15 mm thick; it's 15.4 mm.
  - P5 says "M5" fan screws; standard is #6-32 thread-forming.
  - spec/interface.md says there's no box NTC, but the BOM and J9 have one.
  - D43 and bay17.py disagree on where A1 is (electrically the same).
- **m4. L-com ACPWRC-C13LR is a cord-end connector.** Its strain relief expects a jacketed cord. Either have the vendor sleeve the three A1 wires in a jacket, or pick a C13 with flying leads.
- **m5. Wake button contacts.** Silver contacts at 1 mA need a wetting current or gold contacts (already in lid-parts open items).
- **m6. Outlet rating.** The NEMA 5-15R is rated 10 A on a 15 A face. Label "400 W max" as planned.

### Generic or unpicked lines (each needs an MPN before the order)
P5 fan screws, P10 relay receptacles (10 AWG and coil), P15 wall cord, P16 antenna, P20–P23 bumpers, trim and tapes, P24 lugs (M6/M8/M10 rings by gauge), every fastener in bom.md §3 (no MPN, material or length is given; the table says itself that it isn't a purchasing list), T-nuts, inverter base screws (thread and maximum depth unread), and the 0.5 mm M4 shim.

## 4. Not verified
- Eaton's own MRBF data sheet and time-current curve: eaton.com refused (403). Blue Sea's curve image was used instead, and it's undated.
- GV14 carry time at 500 A: the chart is only an image in the PDF.
- Blue Sea stud thread pitch, and whether nuts ship with the blocks: installation PDFs refused (403).
- Live stock and price at Defender, Fisheries Supply, ECCO, WI Automation, Zoro, l-com, Docan, McMaster and Mouser: not fetched today. The BOM's dated prices stand as written.
- SVH-21T-P1.1 and TE FASTON insulation-OD ranges against UL1015 18 AWG (≈ 2.9 mm).
- Which Keystone 25 mm M4 standoff is female-female; the M4 0.5 mm shim at McMaster.
- Egis 3603-250B interrupt rating, if used as an MRBF substitute.
- EVE M6 stud thread and nut torque (Docan hasn't answered).
- Anderson SB175 stud torque (¼-20); the 180BBS current rating (sources give 120–240 A and "180 A"). The 175 A continuous use relies on Anderson's housing rating ⚠️.
