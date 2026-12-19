# Independent DFM/DFA review: BMS rev C and LED REV B (rigid)

Reviewer: pcb-dfm-rigid, 2026-12-03 ~06:10-06:30 UTC. I did not design these boards. Nothing in the design was changed.
- **Boards:** BMS `bms.kicad_pcb` md5 0ddd1e54 and LED `led.kicad_pcb` md5 0b76eeb0 (both match their fab-notes), repo 30be6cc.
- **Released files:** fab/gerbers, BOM/CPL csv + NextPCB xlsx.
- **Scripts** (all in /home/claude/pcb-work/dfm-rigid):
  - `measure.py`: board geometry, pcbnew + shapely.
  - `gerbmeasure.py`: the released Gerbers themselves, gerbonara.
  - `holes2.py`: hole-to-copper, flash-aware.
  - `dk.py`: DigiKey stock.
  - Inline checks: CPL against board, DNP, paste, zone connections.
- **Raw output:** bms.json, led.json, gbms.json, gled.json.

## Fab limits used (fetched 2026-12-03)
**NextPCB**, https://www.nextpcb.com/pcb-capabilities and /pcb-assembly-capabilities:
- Trace/space 3/3 mil (1 oz outer); 0.5 oz inner 2.5/3 mil.
- **SMD pad to pad ≥ 0.15 mm.**
- NPTH to track ≥ 8 mil (0.203 mm).
- Copper to routed edge ≥ 0.2 mm.
- **Mask dam: black ≥ 5 mil (0.127 mm)**; green 3.5 mil.
- Silk ≥ 5 mil line and 30 mil text (screen); printer 3/24 mil.
- Annular ring 3.5 mil.
- PTH ≥ 0.2 mm.
- Inner copper 0.5, 1 or 2 oz.
- X-ray on every QFN board.
- Rails ≥ 3 mm.

**PCBWay**, https://www.pcbway.com/capabilities.html, /assembly-capabilities.html, /assembly-special-remind.html and /pcb_prototype/Panel_Requirements_for_Assembly.html:
- Trace/space 4/4 mil standard; normal tier 5/6 mil outer 1 oz.
- Via ring ≥ 5 mil; component-hole ring ≥ 10 mil normal, ≥ 8 mil medium.
- Hole to inner copper ≥ 7 mil.
- Edge ≥ 0.25 mm normal.
- **Mask dam: black ≥ 4.5 mil normal (0.114 mm), ≥ 4 mil medium.**
- Silk width ≥ 0.15 mm, height ≥ 0.8 mm.
- 0.2 mm drill at ≤ 1.6 mm board (8:1).
- **Rails on the long edges when copper is < 3.5 mm from the edge.** Rail fiducials 1.0 mm / 1.7 mm opening.
- SMT board up to 250 × 500 mm.
- Reflow peak 210-230 °C.

## Findings
| # | Rank | Board | Where | Finding (measured) | Rule | Fix |
|---|---|---|---|---|---|---|
| 1 | **MAJOR** | BMS | F.Mask: U401 (44 webs), J201 (11), J601 (13, incl. A1 GND–A4 VBUS) | Released Gerber mask webs are 0.120 mm (J601: 0.1006 at 2 places). That is below NextPCB's 0.127 for black. PCBWay normal (0.114) is met except J601's 0.1006, which is below medium (0.1016). The fab will gang-open the webs, leaving bridging risk on the AFE TQFP, the cell-tap FPC and USB VBUS/GND. | NextPCB capabilities, mask dam | Set a local mask margin of 0.03 on those three footprints (webs become 0.16 mm), or put "keep 0.12 mm webs on black" in NextPCB's special-request box. fab-notes says that request was never entered on the NextPCB items. |
| 2 | **MAJOR** | BMS + LED | Board edges | **BMS:** pours reach 0.30 mm from the edge; J601's pads are 2.3 mm from a long edge; F201/F202 clip pads are 1.19 mm from the edge. **LED:** 0603 pads are 0.96 mm from both long edges. NextPCB carts say "no rails"; PCBWay says "single pieces". | PCBWay: rails required for copper < 3.5 mm from the edge. Both fabs need a conveyor edge. | Order with 5 mm rails on both long edges (LED fab-notes already says so), or accept their fixture fee. Read back before ordering. |
| 3 | **MAJOR** | BMS | BOM line 68 and lines 20/21; NextPCB xlsx | Designators F201 and F202 appear on two lines: the fuse (0001.2511/2507) and the 3517 clips ("F201,F202" qty 4). CPL has one centroid per fuse. JLC dropped the clip line and NextPCB left it "pending". Risk: the fab fits no clips, or tries to solder a glass fuse. | BOM/CPL one-to-one | Make clips the F201/F202 BOM line (qty 4, "2 per ref, solder"). Move the 5×20 fuses to a "loose, not assembled" note, or drop them from the fab BOM (Chris pushes them in). |
| 4 | MINOR | BMS | K1101 (DNP) | Paste is still printed on all 10 K1101 pads: the F_Paste Gerber has flashes at (56.905, 38.4) … Each pad will carry a reflowed solder dome. | DNP handling | Either remove K1101 from the stencil (say so on the order) or keep the domes on purpose as pre-tin for the hot-air fit in #10. Say which. |
| 5 | MINOR | BMS | fab-notes "Assembly" | Stale text: "No DNP parts", "179 placements", "K1101: reflow ≤ 240 °C". "Vias in pads: none" is also wrong: U501 pad 41 carries 12 Ø0.2 holes, open on top (in the mask opening) and tented on the bottom. That's the stock KiCad footprint, with the 3×3 paste grid between the holes. | Fab notes must match the files | Update the text. Tell the fab the U501 EPAD vias are intentional and not to be plugged. |
| 6 | MINOR | BMS | U301 (TI RAK0009A) | Copper gaps of 0.120-0.125 mm between pads and between pads and the GND pour (5 places). This is TI's land pattern. It's below NextPCB's SMD pad-to-pad 0.15 and needs the 4/4 mil option at PCBWay (already chosen). | NextPCB SMD pad to pad 0.15 | Nothing in copper. Expect a DFM query; answer "TI land pattern, keep". |
| 7 | MINOR | BMS | J202.5 (all 4 layers FULL), F201.1 and J203.2 (F.Cu + In2 FULL) | Solid plane connections on THT pins: hard to hand or selective solder to IPC hole fill at 1 oz × 4. | DFA | Ask for preheat or selective solder, or use THT_THERMAL spokes on J202.5 if its current allows. |
| 8 | MINOR | both | Silk | BMS: 616 strokes are 0.10-0.12 mm and 19 texts are 0.8 mm × 0.12 mm. LED: 1,427 strokes are 0.12 mm. That's below PCBWay's 0.15 mm and NextPCB's 5 mil screen print. Legibility only. | Fab silk minimums | Raise silk strokes to 0.15 mm when convenient. |
| 9 | MINOR | BMS | J601 SH legs | Annular ring 0.20 mm (1.0 mm pad, 0.6 mm slot). That is PCBWay's "high difficulty" tier for component holes (< 8 mil). J601 peg NPTH is 0.196 mm from GND pads, under NextPCB's 0.203. GCT land pattern. | PCBWay advanced; NextPCB NPTH | Accept; expect a query. |
| 10 | MINOR (hand-fit) | BMS | K1101 EE2-5TNUH-L | Land matches Yageo/KEMET R7002 (2026-07-15) p 6: V 6.29, X 2.0, 1.11 wide, pitch 2.54/5.08, 10 pads. **But NUH leads end at the 7.5 mm body (P3 7.5, p 5 table), so only 0.40 mm of pad shows beyond the body.** An iron can barely reach. Q1101 and Q1102 courtyards are 0.58 mm away. | KEMET: SMD max 240 °C IRS; manual soldering is only specified for EC2 THT (350 °C, 3 s) | Fit with flux and hot air or a hotplate, ≤ 240 °C, low air so Q1101/Q1102 stay put, using the paste domes from #4. If iron-only is wanted, use EE2-5TNUX-L instead: its leads stick out 0.75 mm, but it needs V 7.02 / X 2.73 pads, so the land would change. |
| 11 | NOTE | BMS | In1/In2 | Same-net vias with 0.8 mm pads at 0.9 mm pitch leave 0.10 mm copper slivers: +5V at (192.75,151.4) and GV14_X2 ×2. There is also a 0.1055 mm same-net GND pour notch on F.Cu at (139.96,131.29). Harmless, but may be flagged. | — | Optional: move or merge them. |
| 12 | NOTE | LED | J1 (back, THT) | The joints are on the pixel side, 0.45/0.98 mm from LED1/LED41, so selective solder is impossible. Hand solder only, as the notes say. The tail protrusion into the 3.0 mm diffuser gap is **not checked**. "Double-sided" is charged for one THT part. | — | Order "top SMT + 1 THT hand"; trim J1 tails. |
| 13 | NOTE | BMS | H201 | Plated chassis hole with exposed pads on both sides. Wave solder would fill or tin it. | — | Mask it or leave it off the wave. |
| 14 | NOTE | LED | CPL | Origin is the page origin (Y negative), not the board corner as on the BMS. Bottom J1 is at rotation 180. F1 rotation is -90. Consistent with the Gerbers. | — | Say so in the order notes. Optionally normalise to 0-359. |

## Verified (pass)
| Check | BMS | LED |
|---|---|---|
| Track width | 0.20 mm min on all layers | 0.20 mm min |
| Different-net copper gap | 0.20 mm except U301 (#6) | 0.20 mm (Gerber agrees) |
| Inner copper (job file) | 1 oz (0.035) | — |
| Via drill/pad (mm) | 0.3/0.6 ×497, 0.4/0.8 ×33, 0.2/0.5 ×2; min ring 0.15 | 0.3/0.6–0.7; ring ≥ 0.15 |
| Drill aspect | 0.2 mm at 1.6 mm is 8:1, PCBWay normal | — |
| Plated hole to other-net copper | ≥ 0.25 on every layer | ≥ 0.25 |
| NPTH to copper | ≥ 0.25 except J601 (#9) | ≥ 0.25 |
| Hole to hole | ≥ 0.5 edge | 0.29 (same-net vias; PCBWay 11 mil met) |
| Copper to edge | ≥ 0.30 | ≥ 0.50 |
| PTH slots | 0.6 mm plated, routed (G85) | — |
| Outline | 213.4 × 65, r 1.5, single loop | one loop |
| Mask webs | see #1 | ≥ 0.2 mm everywhere, Gerber-checked |
| Fiducials | 3, Ø1.0 Cu / Ø2.0 opening, ≥ 4.5 mm from edge, asymmetric | 3, ≥ 10 mm from edge |
| Pad-to-pad between parts | ≥ 0.25 mm | ≥ 0.25 mm |
| Job file | ENIG, black mask, white silk | — |

**CPL:**
- All 178 BMS rows and 623 LED rows match the board within 0.01 mm and 0.1°.
- K1101 is DNP and absent from the BOM, the CPL and both NextPCB xlsx files.
- No board part is missing from the CPL except TP, H, FID and SG.

**Land patterns against maker drawings:**
- SK6805-EC20: matches OPSCO A2 p 5 (0.8 × 0.7, 0.5 gaps) and pin map p 4-5.
- Bel 0680H: matches 1.96 × 3.15, gap 2.95 (Feb 2025, p 4); peak 260 °C.
- BSZ146N10LS5: matches Infineon PG-TSDSON-8-26 copper and stencil (copper +0.05 per side; no comb notches).
- U401, J201 and J601: stock KiCad patterns with pad width −0.02 ("BlackMask").
- U501: stock KiCad with a 3×3 paste grid.

**Stock (DigiKey API, 2026-12-03):** every risky BMS MPN is Active and in stock:

| MPN | Qty |
|---|---|
| LMR604305SBRAKRQ1 | 2,890 |
| BSZ146N10LS5ATMA1 | 49,036 |
| BQ7695204PFBR | 450 |
| FCX491ATA | 97,594 |
| DMN61D8L-7 | 23,265 |
| 0039300020 / 40 / 60 / 80 | 73k / 12.9k / 10.3k / 29k |
| AC05000001009JAC00 | 21k |
| EE2-5TNUH-L | 24,200 |
| 3517 | 117k |
| 0001.2511 / .2507 | 3.3k / 12k |
| 0680H5000-05 | 3,455 |

- SK6805-EC20 isn't at DigiKey; LCSC (C2890036) per fab-notes.
- Public LCSC search also showed TPS259530DSGR 948, FH12-12S 11,502, USB4105-GF-A 2,013, TXU0304PWR 2,490 and ESP32-S3-WROOM-1U-N8 1,328.

**Flex NTCs** (TH1-TH5, NCU18XH103F6SRB): stock KiCad 0603 pads, 0.8 × 0.95 mm with a 0.84 mm gap. The nearest part is ≥ 2.1 mm away. Iron access is fine. The flex itself was not reviewed.

## Estimated, not verified
- The TQFP, FH12 and USB4105 BlackMask pads against TI PFB, Hirose and GCT drawings: only compared with stock KiCad.
- Keystone 3517 hole Ø1.7: no local datasheet.
- NextPCB's "hole +0.125 in production" note on rings: its meaning is unclear.

## Not checked
- Silk polarity marks visually (assembly PDFs not rendered).
- J1 and Mini-Fit tail lengths.
- R911 stand-off method.
- Pixel and ESP32 MSL handling at each fab.
- Fab DFM tool output: NextPCB's parser failed on both zips per fab-notes.

## Automatable
1. **Fab-rule gate.** Run `gerbmeasure.py` on the released zip (not the board) against a per-fab yaml. Fail on:
   - mask web below the black-mask minimum;
   - copper gap, stroke, edge distance or ring below the tier;
   - SMD pad gap below 0.15 (NextPCB).
2. **`holes2.py`.** Hole to other-net copper per layer, flash-aware.
3. **Release consistency.**
   - BOM, CPL and xlsx designators one-to-one, with no duplicate designators.
   - CPL against board positions.
   - DNP parts absent from BOM and CPL, and the stencil policy stated.
   - Paste-layer flashes on DNP pads.
4. **Edge and rail check.** SMD pads or copper within 3.5 mm of an edge → require rails in the order notes.
5. **Stock check.** `dk.py` plus jlcsearch for every MPN, dated.
6. **fab-notes lint.** Grep for claims ("No DNP", "Vias in pads: none") and test each against the files.
