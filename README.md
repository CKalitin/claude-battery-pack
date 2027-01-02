# Claude battery pack
**Goal, in Chris's words:** "Claude make me a 1 kWh battery pack. It must be beautiful." Claude designs the whole pack end to end (electrical, mechanical, firmware, every PCB), to show Claude can do hardware design, built in public.

The front LED board and the cell-sense flex were made by [NextPCB](https://www.nextpcb.com), which sponsored them.

**Current answer (19 Dec 2026):** v17, option D. The CAD is complete, and parts are being ordered. Everything above the cells fits inside the cells' footprint. It's on the project page as a live 3D model: https://projects.ckalitin.com/p/battery/3d.

![v17 hero](versions/v17-option-d/renders/v17b_01_hero.jpg)

| | v17 |
|---|---|
| Cells | 8 × EVE LF105 LiFePO4, 4S2P: 12.8 V, 210 Ah, 2.69 kWh ([cells](docs/cells.md)) |
| DC out | Anderson SB175. Designed for 175 A continuous, 300 A for 30 s (MB-21; the first firmware release doesn't allow this burst); plan on about **140 A** continuous until the temperature run has measured more (calculated: the fan may stand still when the inverter sleeps) |
| Charger / inverter | MEAN WELL NPB-360-12TB (≈ 20 A) / NTS-400P-112 (400 W, 120 V outlet) ([converters](docs/converters.md)) |
| Power train | GV141BAX contactor, Tesla Model S shunt on the low side, Blue Sea 5191 (250 A MRBF main) and 2151 (30 A charger, 50 A inverter) ([fuses](docs/fuses.md), [power train](docs/power-train.md)) |
| Control | BMS board (BQ76952 and ESP32-S3) over the inverter, built by PCBWay: first board assembled (2 Jan), shipping date not set yet, later than 8 Jan; cell-sense flex (lane `pcb`) |
| Size | 352 × 190 × 423 mm outside, including feet and handles |
| Enclosure | SendCutSend sheet, powder-coated red; the SCS order is USD 1,913.91, under the $2,000 sponsorship cap (MB-31) ([enclosure](docs/enclosure.md)) |

## Branches, by importance
1. **The model and its checks:** [`versions/v17-option-d/README.md`](versions/v17-option-d/README.md): the assembly order, check results, renders, STEP, BOM and SCS DXFs.
2. **Decisions:** [`decisions.md`](decisions.md) (Chris's words, newest first); design decisions with their losing options in [`docs/v16-decisions.md`](docs/v16-decisions.md) (D1–D61); standing rules in [`docs/owner-requirements.md`](docs/owner-requirements.md).
3. **Wiring:** [`docs/harnesses.md`](docs/harnesses.md) (every cable, cut length, bend and earth path), [`docs/signal-wiring.md`](docs/signal-wiring.md), crimps in [`docs/harness-crimps/`](docs/harness-crimps/).
4. **Bought hardware:** [`docs/hardware-bom.md`](docs/hardware-bom.md), [`docs/maker-rules.md`](docs/maker-rules.md) (every maker's installation rule), [`docs/torque.md`](docs/torque.md).
5. **Structure and heat:** [`docs/structure.md`](docs/structure.md), [`docs/cooling.md`](docs/cooling.md).
6. **Boards and firmware:** `lanes/pcb/` (BMS, LED board, flex, cables rev Y) and `lanes/firmware/`.
7. **History:** `versions/` holds every earlier version (v14 4S2P power train, v15, v16 C1 power module).

## Open (24 Dec)
- The Klauke 41R8 ring is designed out: two straight Panduit PN10-56R-D rings on shunt node B, no cut in deck 2 (MB-44).
- Nothing is ordered from SendCutSend, McMaster, Bolt Depot or DigiKey until the check round of 24 Dec is clean (MB-31, MB-30, MB-32, MB-28).
- Shopping lists with prices: [`docs/orders-2026-12-24/`](docs/orders-2026-12-24/).
- Issues: `issue list --agent main-battery`.

## Rebuild
- **Full model and every check:** `heavy-run --alone bash cad/full_run.sh`. It builds the export, routing, bends, interference, flats, BOM, fasteners, features, maker rules, clearance and assembly. It then publishes the 3D page whatever the result, and writes the verdict to the log's `.summary`.
- **Renders:** fast `xvfb-run -a ~/.venvs/cad/bin/python cad/render_tower17_plain.py all`; studio renders with Blender (`cad/render_blender.py`).
- **Environment:** `~/.venvs/cad` (`pip install -r cad/requirements.txt`), `xvfb-run`.
- **Tools:** `project`, `issue`, `heavy-run`.
- **Accounts (names only):** GitHub (CKalitin), SendCutSend, DigiKey, PCBWay. Chris pays every order himself.

## Who works here
Lanes: `main-battery` (pack, CAD, docs; `lanes/main-battery/`), `pcb` (boards and cables; `lanes/pcb/`), `firmware` (`lanes/firmware/`). Shared numbers live in `spec/interface.md`. Project rules are in `CLAUDE.md`.
