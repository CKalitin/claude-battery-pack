# PCB value-adding time vs elapsed time (for the blog post)

2026-12-04, pcb lane. For Chris's draft "Unlock AI Productivity Through Deleting Non-Value Adding Steps".
**Value-adding time fraction** = hours a machine or bath is actually transforming the boards ÷ calendar hours from order to delivery.

- **Elapsed time** comes from our own quotes (✓ quoted/measured). Nothing has been ordered yet, so these are the vendors' quoted lead times, not delivery dates.
- **Value-adding hours** are process times per step for the whole batch of 5. They come from published machine and chemistry figures where available; everything else is marked ⚠️ estimated.
- Inspection (e-test, AOI, X-ray) is counted as value-adding here, as the brief asked. Strict Lean would count it as waste, so the fractions below are on the generous side.

![chart](pcb-value-adding-time.png)

Chart: `plot_value_adding_time.py` in this folder (numbers from §1, midpoints).

## 1. Summary

| Board | Order | Elapsed, calendar days (✓ quoted) | Value-adding, hours (⚠️ est.) | Fraction, mid | Fraction, range |
|---|---|---|---|---|---|
| BMS, 4-layer, 213.4 × 65 mm, 168 SMD + 12 THT | 5 boards, 5 assembled, turnkey (PCBWay / NextPCB) | 21–47 | 8–16 | **1.5 %** | 0.7–3.2 % |
| Front LED, 2-layer, 160 × 265 mm, ~622 SMD both sides (309 pixels) | 5 boards, 5 assembled (2 at NextPCB) | 19–46 | 6–13 | **1.2 %** | 0.6–2.8 % |
| Flex cell-sense, 2-layer polyimide, 460 × 111 mm | 5 bare (NextPCB) | 9–18 | 5–10.5 | **2.4 %** | 1.2–4.9 % |

The range runs from the least value-adding time over the longest lead time up to the most over the shortest.

Mid = midpoint of the hours ÷ midpoint of the days.

In all three, about 98 % of the elapsed time nothing is happening to the board. On the two assembled boards, the largest single block is **waiting for parts** (10–25 days), not making the board (3–5 days) or assembling it (3–5 days).

## 2. Per-board phase tables

Phases are in series. NextPCB builds its own total that way: "19-29 = 4 + 12-20 + 3-5" (boards + slowest part line + assembly; `bms/hw/fab-notes.md` line 196). Working days are converted ×7/5 to calendar days.

### BMS (4-layer, assembled ×5)

| Phase | Calendar days | Source (✓) | Value-adding h (⚠️) | What adds value |
|---|---|---|---|---|
| File review / quote | 1–3 | PCBWay "review 1-2 days"; actual item PW-asm18 uploaded 3 Dec, still "Subject to audit" on 4 Dec (`bms/hw/fab-notes.md` l. 82, 232) | 0 | none |
| Component sourcing | 10–25 | NextPCB slowest lines 7–18 working days after stocked swaps (l. 236), was 12–20 (l. 89); PCBWay slowest 7–10 workdays (l. 217) | 0 | none (parts in transit to the factory) |
| Board fab | 4–5 | PCBWay boards 4–5 d (l. 82); NextPCB 4 d (l. 235) | 7.1–13.6 | see the fab step table below |
| Assembly + QC | 4–7 | NextPCB assembly 3–5 working days (l. 235) | 1.0–2.6 | stencil, print, place, reflow, THT, AOI/X-ray |
| Shipping + customs | 2–7 | DHL to Canada 2–4 / 2–5 business days (l. 117; flex README); customs not read ⚠️ | 0 | none |
| **Total** | **21–47** | Cross-checks: NextPCB "14-27 working days" + DHL (l. 236); PCBWay "22-25 days" + DHL (l. 217); [PCBWay sponsor contact] (PCBWay), email 2026-12-01: "around one month is a more realistic lead time for an assembled order" | **8.1–16.2** | **0.7–3.2 %** |

### Front LED (2-layer, both sides, assembled)

| Phase | Calendar days | Source (✓) | Value-adding h (⚠️) |
|---|---|---|---|
| File review / quote | 0–2 | NextPCB went straight to "Waiting for Payment", no review; PCBWay review 1–2 d (`led/hw/fab-notes.md` l. 36, 111) | 0 |
| Component sourcing | 10–25 | NextPCB parts item "18 days" (l. 111); J1/F1 7–18 working days, pixels 4–7 (l. 112); PCBWay J1 7–10 workdays (l. 98). The first quote, with the Inolux pixel, said **65–78 working days** for that one part (l. 26). Switching to a stocked pixel (SK6805-EC20) cut that line to 4–7 days | 0 |
| Board fab | 3–5 | NextPCB 4 d; PCBWay 3–4 d (l. 37, 111) | 5.0–9.5 |
| Assembly + QC | 4–7 | NextPCB 3–5 working days (l. 111) | 1.3–3.2 |
| Shipping + customs | 2–7 | DHL 2–4 business days (PCBWay, l. 37) | 0 |
| **Total** | **19–46** | NextPCB "14-27 working days" + DHL; PCBWay "22-25 days" (l. 104) | **6.3–12.7** → **0.6–2.8 %** |

### Flex cell-sense (bare ×5)

| Phase | Calendar days | Source (✓) | Value-adding h (⚠️) |
|---|---|---|---|
| File review | 0–1 | NextPCB "verified your files" the same day (`flex/fab/README.md`, 2026-12-01 and 12-02); the latest item went straight to "Waiting for Payment" | 0 |
| Component sourcing | 0 | bare board; laminate from the fab's stock ⚠️ assumed | 0 |
| Board fab | 7–10 | NextPCB "7-day build" (README, items NX-board5–NX-board14) | 5.1–10.5 |
| Shipping + customs | 2–7 | NextPCB "DHL estimate 25.45 (2-5 business days)" (README) | 0 |
| **Total** | **9–18** | `schedule.md`: NextPCB build 6 d + 2–5 business days | **5.1–10.5** → **1.2–4.9 %** |

Not counted: the flex stiffener approvals "auto-confirm after 7 days" (README). Approving late would add up to 7 more waiting days.

### Fab steps (batch of 5 boards on one or two panels, ⚠️ estimated)

| Step | Rigid 4-layer h | Rigid 2-layer h | Flex h | Basis |
|---|---|---|---|---|
| Inner-layer imaging + etch | 0.4–0.8 | – | – | conveyor develop/etch lines run in minutes per panel ⚠️ |
| Oxide / bond treatment | 0.2–0.3 | – | – | ⚠️ |
| Lamination press cycle | 1.5–3.0 | – | – | press cycle "1.5-3 hours" (ALLPCB); 4-layer "1-2 hours" (PCBX) |
| Coverlay press + stiffener press | – | – | 2.0–4.0 | two press cycles, ~1–2 h each ⚠️ same basis as the rigid lamination |
| Coverlay cut | – | – | 0.2–0.5 | ⚠️ |
| Drill | 0.3–1.0 | 0.3–1.0 | 0.2–0.5 | ⚠️ CNC/laser, a few hundred holes per board |
| Electroless Cu + panel plating | 1.0–2.0 | 1.0–2.0 | 1.0–2.0 | ~25 µm acid copper ⚠️ |
| Outer image + pattern plate + etch | 1.0–2.0 | 1.0–2.0 | 0.5–1.0 | ⚠️ |
| Solder mask coat, expose, develop, cure | 1.5–2.0 | 1.5–2.0 | – | ⚠️ includes a ~1 h thermal cure |
| ENIG | 0.5–1.0 | 0.5–1.0 | 0.5–1.0 | Ni 3–6 µm at 12 µm/h (Umicore) to 20 µm/h (Open University) = 9–30 min; gold dwell 11–25 min in the IPC-4552 study (Uyemura/Milad) |
| Silkscreen + cure | 0.3–0.5 | 0.3–0.5 | 0.3–0.5 | ⚠️ |
| Route / laser outline | 0.2–0.5 | 0.2–0.5 | 0.2–0.5 | ⚠️ |
| E-test (flying probe) | 0.2–0.5 | 0.2–0.5 | 0.2–0.5 | ⚠️ |
| **Fab total** | **7.1–13.6** | **5.0–9.5** | **5.1–10.5** | same order as the "~10 hours" of chemistry in Chris's draft (an independent estimate, not a check) |

### Assembly steps (batch, ⚠️ estimated)

| Step | BMS h | LED h | Basis |
|---|---|---|---|
| Stencil laser cut | 0.25–0.5 | 0.5–1.0 (2 sides) | ⚠️ tooling |
| Paste print | 0.05–0.1 | 0.1–0.2 | ~30–60 s per print ⚠️ |
| Pick-and-place | 0.06–0.28 (840 placements) | 0.21–1.04 (3110 placements) | 3,000–15,000 CPH as a realistic prototype rate. A Yamaha YSM20R is rated 95,000 CPH best case and 66,000 CPH IPC-9850 (datasheet), so this range is 5–30× slower than the machine |
| Reflow | 0.1–0.2 | 0.2–0.4 (2 passes) | about 4–6 min in the oven per board (ramp, 60–120 s soak, 45–90 s above liquidus, cool: Compuphase, JLCPCB blog); boards follow each other on the conveyor |
| THT / selective / hand solder | 0.3–1.0 (60 joints) | 0.05–0.1 (J1) | ⚠️ |
| AOI (+ X-ray on the BMS) | 0.2–0.5 | 0.2–0.5 | ⚠️; JLCPCB charges X-ray on the BMS quote (`bms/hw/fab-notes.md` l. 97) |
| **Assembly total** | **1.0–2.6** | **1.3–3.2** | |

Counted as waiting, not value-adding: setup, feeder loading, programming the placement file, and placement confirmation. JLCPCB bills "feeder loading 88.35" against "SMT 5.90" on the BMS (l. 97). That is the same ratio in money: changing over the machine costs 15× more than the time it spends placing parts.

## 3. What a fast shop does differently (sourced)

- **Screaming Circuits** (Oregon) advertises assembly "as fast as 24 hours" after it receives the parts and files. You consign the parts, so the 10–25 day sourcing block is moved to your DigiKey order, not removed.
- **JLCPCB** quoted our LED board at boards 3 d + assembly 3–4 d (`led/hw/fab-notes.md` l. 34), and the BMS at boards 3 d + assembly 3–6 d (`bms/hw/fab-notes.md` l. 117, 122). They can do that because the parts are already on their shelf (LCSC). But 12 BMS lines were short there (l. 87): the stock covers only common parts.
- **LPKF** in-house prototyping sells a "4-layer PCB in a day" process (press, plating and milling on the bench).

The pattern behind all three: the fast path is **parts already on the shelf next to the line**. Inventory is the one form of waste that deletes the biggest waiting block.

## 4. Paragraph for the post (adapt freely)

I had Claude break down where the time goes for the pack's three PCBs, using our real quotes. The BMS board takes three to five weeks from order to my door. Out of those roughly 800 hours, the board is being transformed for about 12: the lamination press, the plating baths, the ENIG line, a few minutes on the pick-and-place and in the reflow oven. That is about 1.5 % value-adding time, and the LED board and the flex circuit are in the same 1–3 % band. The single biggest block isn't making or assembling the board. It is two to four weeks of waiting for the components to reach the factory, and the first quote for the LED board came back at 65–78 working days because one LED part number was hard to get. A production line doesn't wait three weeks for its boards, because its parts are already on reels next to the machine. Prototypes deserve the same treatment.

## 5. Sources

Our quotes (✓, all 2026-11-30 to 2026-12-03, nothing ordered):
- `lanes/pcb/bms/hw/fab-notes.md`: NextPCB, PCBWay and JLCPCB BMS quotes. Line numbers above refer to this file as of commit time.
- `lanes/pcb/led/hw/fab-notes.md`: LED quotes, including the 65–78 working-day Inolux pixel quote.
- `lanes/pcb/flex/fab/README.md`: NextPCB flex items, 7-day build, DHL 2–5 business days.
- `lanes/pcb/schedule.md`: lead-time comparison of 2026-12-01.
- [PCBWay sponsor contact] (PCBWay), email 2026-12-01: "international sourcing can take more than 10 days" and "around one month is a more realistic lead time for an assembled order".

Process figures (published):
- Yamaha YSM20R datasheet: 95,000 CPH (best case), 66,000 CPH (IPC-9850). https://yamaha-motor-im.de/smt-sub/wp-content/uploads/PDF/Mounters/Yamaha_Datasheet_YSM20R_EN.pdf
- Lamination press cycle 1.5–3 h: https://www.allpcb.com/allelectrohub/pcb-lamination-process-and-impact-on-manufacturing-time ; https://www.pcbx.com/article/PCB-Lamination-Process
- LPKF "4-layer PCB in a day": https://www.lpkfusa.com/fileadmin/mediafiles/4-Layer_PCB_in_a_Day_with_PL-H4__C-S4_and_MP-S4.pdf
- Electroless nickel ~12 µm/h (Umicore NIMUDEN datasheet): https://umicore.com/en/api/fw/file/1bf520f29dc7da6fa149a7b7806b04edaf724d5f ; 20 µm/h (Open University): https://www.open.edu/openlearn/science-maths-technology/engineering-technology/electroless-plating
- ENIG gold dwell of 11 and 25 min (IPC-4552 work): https://www.uyemura.com/articles/Milad-IPC-4552-rev-A-for-ENIG.pdf
- Reflow profile stages: https://compuphase.com/electronics/reflowsolderprofiles.htm ; https://jlcpcb.com/blog/reflow-soldering
- Screaming Circuits 24 h assembly: https://www.electronicdesign.com/technologies/industrial/boards/article/21789933/are-you-screaming-for-help-with-prototypes

## 6. Caveats

- ⚠️ Per-step fab times are estimates for a prototype shop. Only the press cycle, ENIG chemistry, CPH and reflow profile have published numbers behind them. The conclusion doesn't depend on them: doubling every value-adding hour still leaves every board under 10 %.
- Batch time is counted once for the batch, not per board. Seen from one board, parallel steps (press, baths) are unchanged, since every board sits in the press for the whole cycle; serial steps (placement, AOI) shrink 5×, since each board gets only its own share. Those serial steps are under 1 h of the total, so the per-board fractions barely move.
- Customs and Christmas-season courier delays were not read and are not included, so the true elapsed time is longer and the true fractions are lower.
