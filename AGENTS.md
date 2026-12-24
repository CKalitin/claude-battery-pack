# Claude battery pack: rules for this project

General rules (Chris's global rules file, skills `mech-design`, `mech-review`, `hardware-rules`) apply too and are not repeated here. Chris's dated requirements and decisions: `docs/owner-requirements.md` and `decisions.md`.

## What it is
Claude designs a complete ~1 kWh+ 12 V LiFePO4 battery pack (4S2P EVE LF105) end to end, for Christopher Kalitin. Current version **v17 option D**: everything above the cells fits within the cells' top-face footprint; MEAN WELL charger and inverter inside.

## Read first
1. `lanes/main-battery/HANDOFF.md` and `STATUS.md` (or `lanes/pcb/` for the PCB agent, `lanes/harness/` for the harness agent).
2. `README.md`, `decisions.md`, `docs/owner-requirements.md`.
3. `versions/v17-option-d/README.md`: build order, open items, checks; `bom.md`, `scs_dxf/`.
4. Subsystem write-ups in `docs/` (cells, tesla-shunt, converters, afe, enclosure, harnesses, power-train, structure, cooling, maker-rules, budget).
5. Model: `cad/tower17.py`, `bay17.py`, `features17.py`, `harness17.py`, `flats17.py`; checks `run_tower17.py` (interference, ALLOW list), `clearance_v17.py`, `assembly_v17.py`, `makers17.py`; BOM `bom_v17.py`.

## Design rules (from Chris)
- **SendCutSend order stays under USD 2,000** (sponsorship). Re-total `cad/bom_v17.py` after any SCS part change; quote bent parts from DXF flats with bend lines (`cad/flats17.py`), never from STEPs.
- Every fabricated part comes from SendCutSend or a catalog. No parts that need emailing a vendor, no sketchy datasheets. Give buy links.
- Busbars on top; prefer busbars over cables.
- Purchased parts (shunt, Blue Sea blocks, converters, relay, SB175, cells) are never modified: no new holes, cuts or bends. Fasten only through their own holes, and model a fastener in every current-carrying factory hole.
- Every part installable top-down in the README order. A clean interference check does not prove that.
- No dead space. Keep the full rear hole grid.
- The pack has no name. Never "Tower A"; say "the pack" or "Claude battery pack".
- Do checks yourself (datasheets, vendor sites, browser); don't ask Chris to check things. Flag every unconfirmed value ⚠️.
- Terse answers, conclusion first, units on every value.

## Checks after a change
- Every interference pair is fixed or listed, with its reason, in `run_tower17.py`'s ALLOW list.
- Any bay or harness change: `assembly_v17.py` (every part swept along its insertion path, every nut gets a socket, strap and every MRBF fuse come out with all leads in place).
- Any power-bay change: `clearance_v17.py`: no pack copper through chassis metal; + to − ≥ 10 mm; pack copper to chassis ≥ 7 mm; mains to LV ≥ 6 mm.
- Power leads moved: `run_tower17.py --export`, `wire_router.py`, `route_arcs.py` on the moved leads, then `SKIP_ROUTE=1 bash cad/full_run.sh`, through `heavy-run --alone`.

## Document every exploration
Every choice explored is written down, including the branches that lost (pattern: `docs/cells.md`): requirements with their source; candidates, including ones not tried, with numbers; the path taken; sources with ✓ / ⚠️; traps found and the rule each made; buy links with dated prices; open items. A subsystem gets `docs/<topic>.md`; a one-off choice a decision-table row; version changes `versions/<v>/README.md`. Extend an existing doc rather than start a new one.

## Rendering
- **Fast render** (default, every iteration): `xvfb-run -a ~/.venvs/cad/bin/python cad/render_tower17_plain.py [views]`, about 10 s a view, to `versions/v17-option-d/renders/v17p_*.jpg`.
- **Beautiful render** (milestones, when Chris asks): Blender Cycles, `cad/render_blender.py` (usage in its header).
- Labels only through `cad/labels.py add_labels`. Both read `cad/out_tower17/stl` (gitignored; rebuild with `run_tower17.py`). One heavy job at a time.

## Agents and files
- `main-battery` owns everything except the boards and the cables: CAD, docs, top-level files, `spec/interface.md` (the single source of shared numbers), `lanes/main-battery/`. `harness` owns the cable sheets (`lanes/pcb/cables/`), the home-build buy list (`lanes/pcb/reports/home-build-buy-list.md`), cable quotes and orders, and `lanes/harness/`. `pcb` owns the boards and the rest of `lanes/pcb/`, and writes requests to `spec/requests/pcb-<name>.md`. Never edit another agent's files; message it when your change affects its work.
- Commit messages start with your agent name. `git pull --no-rebase --no-edit` before pushing; stage specific files.
- **This repo is public.** Private details (vendor mail, order numbers, addresses, names) go in `~/private-info/battery/`, never here. Prices may stay. No DigiKey stock counts (their API agreement bars passing on API data): write "in stock, <date>". Never rewrite the public history.
- Environment: `pip install -r cad/requirements.txt` (venv `~/.venvs/cad`); renders need `xvfb-run`. On the small VM a rebuild next to a render gets OOM-killed: run one at a time.
