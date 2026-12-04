# The pack's implementation of the phases (main-battery repo, v17, 2026-12-04)

Python: `~/.venvs/cad/bin/python`. Full runs: `heavy-run --alone bash cad/full_run.sh` (log `~/renders/full_run.log`), in the background. Model outputs in `cad/out_tower17/` (gitignored); flats in `versions/v17-option-d/scs_dxf/`.

| Phase | Script | What it checks | What it does NOT check |
|---|---|---|---|
| 1, 3 | `cad/tower17.py` | the model; shared positions as constants (with `spec/interface.md`) | — |
| 1–8 | `cad/run_tower17.py` | builds STEP/STLs; interference check with its `ALLOW` list | sub-threshold overlaps (a 0.06 mm touch passed once); manufacturability |
| 3 | `cad/clearance_v17.py` | + to − ≥ 10; pack copper to chassis ≥ 7; envelope x ±156, y ±79; lid-top parts; mains (`MAINS`) to LV (`LV`) ≥ 6 | parts in no set (add new live/LV parts to the sets; lid reviews B1, B3) |
| 4 | `cad/flats17.py` | writes DXF flats (CUT + BEND), sizes, cut lengths; DFM report | before pass 11 it measured only some holes against bends; slots were not passed for the body halves |
| 4 | `cad/bendcheck17.py` | every bend line ends at an edge or in a relief (probes across t + R + 0.5 mm); every hole/slot ≥ ½ die from every bend | coat; webs; the fab's live rules (upload) |
| 5 | `cad/fasteners17.py` | every round hole in every DXF against ISO 273 / tap-drill / PEM tables typed from standards | stack, length, engagement, torque, tool access (assembly_v17 does tool paths) |
| 6 | `cad/assembly_v17.py` | top-down sweeps per README step; socket/driver paths; fuse lift-out and Z-strap removal; `DEFLECT` list for flexible parts | wires/ties/flex as obstacles where ALLOW hides them (audit M12); whether each DEFLECT move is physically possible (adversarial A2) |
| 7 | `cad/harness17.py`, `cad/wire_router.py`, `cad/ties17.py` | leads as solids along routed splines; lengths; ties every 50 mm | real terminal shapes are envelopes ⚠️ |
| 7 | `cad/bends17.py` | lead bend R / OD ≥ 3 | strain on the flex PCB |
| 7 | `cad/plugaudit17.py` | per plug: view from above, pull distance, finger room | latch force, real hand |
| 8 | `cad/full_run.sh` + `cad/run_summary.py` | all stages; verdict lists every FAIL line, missing stages, needs 2 × OVERALL: PASS | anything no stage checks |
| 10 | `cad/bom_v17.py` | SCS BOM scaled from v16 live quotes (⚠️ until re-quoted); `docs/hardware-bom.md` for hardware | live price: use the SCS cart |
| 11 | `cad/render_tower17_plain.py` (fast), `cad/render_blender.py` (beautiful) | looks | — |

Positive controls on record: run_summary flags the old deck-2 web FAIL; bendcheck17 fails the unrelieved bus_pack_pos of 2026-12-02 and passes the fixed one.

Docs: `docs/owner-requirements.md`, `docs/chris-taste.md` (reviewer taste), `docs/v16-decisions.md` (decision table + SCS limits), `docs/requests.md`, `docs/reviews/` (every review pass), `versions/v17-option-d/README.md` (assembly order).
