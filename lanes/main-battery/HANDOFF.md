# main-battery handoff (24 Dec 2026, 04:00 UTC, rewritten)
**Goal:** the Claude battery pack, v17 option D. See `README.md`, `decisions.md`, `versions/v17-option-d/README.md`.

**Current answer:** NOT ready to order. Both final reviews (`docs/reviews/2026-12-24-final-*.md`) say NOT RELEASABLE. MB-31, MB-44, MB-48 on hold. The full list for Chris (risks, fixed, worries, what he measures) is the last post on MB-52.

## Hold
**No CPU-heavy work, one-process included, until ops says continue** (game stream). C13 routing is frozen (SIGSTOP). Then: `cad/out_tower17/paused_route/resume.sh` (kills the expired time limiter first), about 15 min. Job gone after a reboot: `ROUTE_OUT=<arcs_r.json there> route_arcs.py 1 w_p3,w_p3b`.

## Next steps
1. Results land in the scratchpad's `arcs_r.json` (C11 `w_p1b` done, C13 `w_p3`, `w_p3b`). Merge with C14's second wire, `w_p4b`, from `paused_route/ear_route.json`, into `cad/harness17_arcs.json`.
2. Lists still without the new parts (`spacers_inv`, `screw_nodeC`, `washer_nodeC`, `lug_*_inv_b`, second PP45s and wires): features17, assembly_v17, clearance_v17, fasteners17, bom_v17, export_web17, maker-rules row 72. Deck 2 cable-tie anchor holes at (-47, -23) fail the register.
3. Antenna to the lid at (56, -47): conditions in `docs/harnesses.md` H7; `ant_parts`, plate_rear, `lid()`, `flats17.lid_flat`, README 10a/10b/14/18, `spec/interface.md` lines 31 and 62 (tell pcb).
4. Full run (`SKIP_ROUTE=1 bash cad/full_run.sh`, `heavy-run --alone`), then lengths C06, C09, C13, C14, C16 to pcb, new SCS cart, fresh review.
5. Later: one-evening build plan (decisions.md, 24 Dec).

**CAD edits above are uncommitted** (tower17, bay17, harness17, route_arcs, export_web17). Never add `out/`.

**MB-28 (DigiKey) is off hold:** rebuild the cart (no checkout): old 12 lines less S17 and S18 (`docs/hardware-bom.md`), pcb's 11 (`lanes/pcb/sourcing/hand-fit-digikey.md`), 180BBS x2, CFM-8015CF-130-301 x1. Expect CAD 265.28 before tax. Urgent: 4 x DMN61D8L-7, exactly 4 left. Then `issue state MB-28 review`.

## Facts
- Cells: 291.4 mm in total; flex needs >= 290.7 clamped and a suitable order (`docs/cells.md`).
- C14: node B at 110 deg and a new M4 thread at (-45.5, -66.5), ring PN10-8R-L at -10 deg (changed after ear_route.json: re-run `ear_check.py`, `ear_route.py` with that ring). C13: 2151 inverter stud at 237 and 315 deg. Wires stacked in the slot at y -27, z 283.8, 288.9, 294.0.
- Leads are true arcs, R 13.4, corner points in `cad/harness17_arcs.json`; "ends moved" means re-run `route_arcs.py`.
- Review leftovers: SB175 D-flat direction, relay twist test, clearance WARNING must fail, PE rule prints 2 not 2.5, A2 bend, stack-tolerance and G10-fit checks.

## Waiting on Chris (MB-52)
Cell and inverter measurements listed there. If CN500-1 beeps to DC minus, delete C16's FG wire. Send pcb the clamped length.

This repo is PUBLIC: private details only in `~/private-info/battery/`. Never rewrite its history.
