# Request ledger (Chris's words; re-read at every checkpoint)
| Date | Chris's words | What done means (measurable) | Status |
|---|---|---|---|
| 2026-11-30 | "the control board is also under your purview. Ensure that all routing and placement is as optimal as possible… min metal and fasteners etc for a given function" | BOM-per-function table; parts, unique parts, connectors, area vs rev A; placement and routed layout reviewed by an independent reviewer; no function a pin or firmware can replace | **Open.** Schematic 170/65/9 (rev A 200/78/11); not routed; layout not reviewed |
| 2026-11-30 | "Have a review agent that is optimized to think like me… go through each iteration" | one fresh review per iteration, findings closed with evidence | Passes 1–3 done; a pass after routing is due |
| 2026-11-30 | overnight brief: extreme iteration on module mounting, beautiful CAD and renders, simulations, constrained | cassette justified by sims; renders of the current model | Cassette done; renders stale; iteration 4 unchecked |
| 2026-11-30 | "if I laid the battery on its side, would it be fine or not?" | side-load FE, fix adopted | Hand model only; candidates in structure.md |
| 2026-11-30 | "Widening the deck seems ok." | deck 1 wider than the ±79 footprint (exception granted); modelled, checked | To do: lip opening ±83.15 limits it to ±82.5 |
| 2026-11-30 | "I want USB to power the board when I'm flashing code" / "Keep all five, obviously." | VBUS path kept, USB-only flash works on the bench; 5 NTCs | In schematic; bench-check 5b |
