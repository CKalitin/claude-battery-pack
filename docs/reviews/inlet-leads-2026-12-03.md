# Lid C14 inlet: getting L/N/PE out backwards as wires

2026-12-03, main-battery helper. Problem: with the Schurter 1061 6162.0010 (6.3 × 0.8 QC), the L receptacle has no legal exit. A flag receptacle runs into the GV14 (needs ≥ 6 mm) and a straight one drops toward the + strap (needs ≥ 6 mm, strap top ≈ 25 mm below the body). Budget: ≈ 34 mm below the lid's inside face.

Stock and prices: DigiKey ProductInformation V4 API, read 2026-12-03, USD, qty 1. Mouser: ⚠️ not checked.

## Answer

**Use the solder-terminal twin of the inlet already chosen: Schurter 1061, 6162.0005 (short solder terminals).** Solder 18 AWG stranded leads to the three terminals and sleeve each joint. Each lead can leave the terminal eyelet sideways, so no receptacle hangs below the tab.
- It has the same body, cutout and snap-in latch as 6162.0010, so nothing changes in the lid DXF.
- It is 5.2 mm shallower than the 6.3 QC version.
- It costs $3.07 and is in stock.

A C14 inlet with factory flying leads that fits does **not** exist at DigiKey:
- Every stocked "Wire Leads" C14 there is an EMI filter, such as TE/Schaffner FN9222 or Corcom.
- They are too deep (38 mm), the stocked snap-in versions only take a 1.5 mm panel, and they add 0.31 mA of leakage.
- Details are in §3.

## 1. Inlets with pre-attached leads (task item 1)

| Part | Type | Panel | Depth behind flange | Leads | Price / stock | Verdict |
|---|---|---|---|---|---|---|
| TE/Schaffner **FN9222S1-3-07** | EMI filter, snap-in, C14 | 0.7–1.5 mm (DigiKey) | **D = 38.25 mm** body + leads | **AWG 18, Y = 160 mm, strip Z = 6 mm**; leads UL 94 VW-1 | $11.92 / 105 | ✗ 38 mm > 34 mm budget; 1.5 mm panel max; filter not needed |
| FN9222S1-10-07 | as above, 10 A | 0.7–1.5 | 38.25 | AWG 16, 160 mm | $11.54 / 1 | ✗ same |
| FN9222SR-10-07 | as above, with bleed resistor | 0.7–1.5 | 38.25 | AWG 16, 160 mm | $11.64 / 111 | ✗ same |
| Delta 15GENW3E-R | EMI filter, snap-in, wire leads | ⚠️ not read | ⚠️ | ⚠️ | ⚠️ (DigiKey listing only) | ✗ filtered, same problem class |
| Unfiltered C14 with leads (Qualtek 701W/719W, Bulgin, Kycon, Schurter 1061/6100/6010) | — | — | — | — | — | **None found.** A DigiKey sweep of ≈ 300 C14 parts found "Wire Leads" only on filters. Web searches for Qualtek and others found no lead variant. Schurter's 1061 key has no lead option (solder, QC, screw only). |

Sources:
- FN9222 data sheet, Schaffner Group, 29 Jan 2025, p. 4 (drawings, "-07 connection style") and p. 5 (dimension table: D 38.25, E 27.8, X AWG 18/16, Y 160, Z 6, T 0.7–1.5 / 1.5–2.2): https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocNm=FN9222&DocType=Data%20Sheet&DocLang=English&DocFormat=pdf&PartCntxt=801970-SF
- The 1.5–2.2 mm panel FN9222 part number is ⚠️ not identified. The selector on p. 3 is an image, and DigiKey lists only the 0.7–1.5 mm parts.

NextPCB could crimp straight onto the FN9222 leads: they are stripped 6 mm, 18 AWG. Its depth rules it out anyway.

## 2. Solder-terminal C14 inlets (task item 2): the usable route

Schurter 1061 data sheet, dated 21.09.2026, p. 2 drawing: https://www.schurter.com/en/datasheet/1061 (PDF typ_1061.pdf).
- **E is measured from the front face of the 3 mm front flange.** On the drawing, E spans the whole part and the flange is dimensioned "3". So the depth behind the panel is ≈ E − 3 mm.
- Panel ranges are set by the cutout, not the part number:
  - 0.8–1.5 mm panel: 28.8 (+0.2) × 19.4 (+0.2) mm;
  - **1.6–2.0 mm panel: 29.6 (+0.2) × 19.4 (+0.2) mm**, R1 corners.
- Ratings: IEC 10 A / 250 VAC; **UL/CSA 15 A / 250 VAC**; PA6 UL94 V-0; UL file E96454.

| Part | Terminals | E (from front) | ≈ Behind panel | Panel | Price / stock (DigiKey) | Link |
|---|---|---|---|---|---|---|
| 6162.0010 (current) | QC 6.3 × 0.8 | 28.9 mm | ≈ 25.9 mm + receptacle ≈ 10–14 mm | 0.8–2.0 | — | — |
| **6162.0005** ★ | short solder, L = 4.8 mm (config 1061-X-2220-A-300) | **23.7 mm** | **≈ 20.7 mm** | 0.79–2.0 ✓ | **$3.07** ($2.61 @10) / **96** | https://www.digikey.com/en/products/detail/schurter-inc/6162-0005/2646917 (486-4413-ND) |
| **6162.0007** | long solder, L = 8.5 mm (1061-X-3330-A-300) | 27.1 mm | ≈ 24.1 mm | 0.79–2.0 ✓ | $3.25 ($2.76 @10) / 200 | https://www.digikey.com/en/products/detail/schurter-inc/6162-0007/2646919 (486-6164-ND) |
| 6162.0169 / .0135 | solder L = 5 mm, large hole | ⚠️ | ⚠️ | — | not at DigiKey | Schurter's table shows the same config code as .0005 ⚠️ (likely a table error) |
| Schurter 6100.4115 (6100-4) | solder 3.8 × 0.8 | 22.5 mm | ≈ 19.5 mm ⚠️ flange not checked | **1.5 mm only** | $1.63 / 2,859 | ✗ lid is 1.6–2.0 mm; the 2.0 mm part 6100.4120 is not at DigiKey |
| Qualtek 701W-X2/02 | solder eyelet | ⚠️ (datasheet unreachable) | ⚠️ | 0.81–1.5 | $1.22 / 22,868 | ✗ panel too thin |
| Schurter 4300.0704 | solder eyelet | ⚠️ | ⚠️ | 0.79–2.0 | $2.78 / 718 | Backup; different body, cutout "variable" ⚠️ |

No C14 with 90° tabs exists in a lid-mount (non-PCB) form. The right-angle ones are PCB through-hole inlets with a 3 mm screw flange (Qualtek 703W-00/5x, Schurter GSP1, Bulgin PX0580/PC, TE 6ESRM-P). They need a PCB behind the lid, so they don't fit here.

### Stack-up for 6162.0005 with soldered leads
- Body plus terminals: ≈ 20.7 mm behind the panel (E 23.7 − 3 flange).
- Lead hooked through the terminal eyelet, leaving sideways: + ≈ ½ wire OD (UL1015 18 AWG ≈ 2.4 mm OD ⚠️) plus the sleeve. That gives **≈ 23–24 mm**.
- Lead soldered along the terminal and leaving axially, then bent at r ≈ 3 × OD ≈ 7 mm: ≈ 20.7 + ≈ 2 (joint) + ≈ 9 (bend) **≈ 32 mm**. That is still within 34 mm, but tight.
- Either way, the copper stays ≥ 8 mm clear of where a straight 6.3 receptacle sat (≈ 36–40 mm). That gives the + strap ≈ 10 mm or more, against 6 mm needed ⚠️ (check in CAD).
- The insulation must stop at the tab. Cover each joint with **adhesive-lined heat-shrink**, 3:1, ≥ 10 mm over the terminal, and add a cable tie or adhesive clamp ≤ 30 mm from the joint so the solder joint isn't the strain relief.
- Recommendation for each L/N joint: hook through the eyelet, crimp the hook closed, then solder (IPC/WHMA-A-620 style mechanical-then-solder). That's needed because mains solder-only joints are frowned on ⚠️ (UL 62368-1 allows soldered with mechanical securement).

## 3. Top two candidates

| | **A: Schurter 6162.0005** (recommended) | **B: Schurter 6162.0007** |
|---|---|---|
| Cutout | 29.6 × 19.4 (+0.2) mm, R1, for 1.6–2.0 mm panel (same as 6162.0010) | same |
| Panel | 0.8–1.5 / 1.6–2.0 (cutout selects) | same |
| Depth incl. terminations | 23.7 mm from front; ≈ 20.7 behind panel; ≈ 24 mm with leads exiting sideways | 27.1 from front; ≈ 24.1 behind; ≈ 27 with leads |
| Rating | 10 A / 250 VAC IEC; 15 A / 250 VAC UL/CSA | same |
| Price / stock | $3.07 / 96 | $3.25 / 200 |
| Pro / con | Shallowest; short tab means a tighter solder job | Longer tab, easier to sleeve; 3.4 mm deeper |

**Harness vendor (NextPCB):**
- Neither part has leads to crimp onto.
- **Plan:** NextPCB supplies cable C15 as an 18 AWG pigtail set, using UL1015 or UL1007/1569 rated 300 V (⚠️ use UL1015 600 V for mains):
  - inlet end: stripped and tinned 5 mm;
  - charger end: terminated as now.
- Chris hand-solders the three leads to the inlet and sleeves them. He has confirmed he can hand-solder (2026-12-03).
- Alternative: consign or let NextPCB buy the 6162.0005 and solder it themselves. This keeps W1 ("harnesses vendor-built"). Ask in the existing NextPCB sponsorship thread when the cable sheets go out.
- PE stays a crimp-free solder at the inlet, then goes to the shared M4 ring (A3) as before.

## Open items
- ⚠️ CAD check: model 6162.0005 at 20.7 mm behind the lid plus sideways lead exits. Confirm the L lead routes clear of the GV14 (≥ 6 mm) and the + strap (≥ 6 mm).
- ⚠️ Lid cutout must be **29.6 × 19.4** for the 1.6–2.0 mm range. Check what lid.dxf has now: lid-parts.md lists 27.5 × 20 from the older 6010 choice.
- ⚠️ UL1015 18 AWG OD and the minimum bend radius are not read from a maker sheet.
- ⚠️ Mouser stock not checked.
