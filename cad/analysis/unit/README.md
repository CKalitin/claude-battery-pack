# One power unit: deck 1, power bay and deck 2 lowered as one piece (study, 24 Dec 2026)

**Answer: it works with changes, in partial checks. Not merged: Chris's choice of build (MB-58) decides whether it is wanted.** Reason to look: it moves most of the work above the cells to earlier days, away from live copper.

- **Dropped 24 Dec, 21:34:** charger and inverter stay inside (Chris), and the cut parts stay as they are (agent). The unit changed four cut parts, left only 0.3 mm of play at node A (needs 2 mm), and still took two sessions.
- **Checked:** mesh sweep of the lowering path, tool columns, own plate model, clearances at the new screws. **Not run:** `assembly_v17.py`, `clearance_v17.py`; the changed cut parts were not uploaded or priced.
- **Turn it on:** apply `unit.patch` (made on the bay of 24 Dec, before the G10 key and FOOT y −9), then `V17_UNIT=1`.

| Topic | Result |
|---|---|
| Weight | about 4.6 kg ⚠️ (some weights estimated), centre (2.5, 0, 264) |
| Lowering gaps | node-A bolt to shunt 0.3 mm; pack − riser to deck window 0.6, 1.5 after widening it; 5191 bolt to deck 1.2; M10 head to bay plate 1.1 |
| Guide | two temporary M4 pins, about 100 mm, in the standoffs at (151.8, 55) and (−149.1, 48), swapped for screws after landing. The pack + bar must sit within about 0.5 mm of nominal |
| Stiffness, 3 g sideways | 0.44 mm and 6.4 MPa (0.48 mm and 7.4 MPa today); the contactor edge can lift 0.10 mm, node A 0.07 mm |
| Grip | no safe existing one. Four 2.5 mm cords through six Ø5 holes and two notches, two per person, pulled out after landing ⚠️ not swept |
| Screws | rear pair needs a 2.5 mm bit with at least 106 mm exposed; ours have 50.8 mm |
| Order | LED board only after the unit (its header blocks deck 1); strap last |
| Cut parts that change | end plates (one more T-slot), deck 1 (two screws moved, window 1.4 mm wider, six holes, two notches; thinnest web 1.9 mm), deck 2 (two rear corners), bay plate (two notches) |
| Bought parts added | two standoffs with shims and nuts, long bit, pins, cord |

**Still open:** tolerance stack at node A and the M10 head (dry fit); tilt while lowering; fan lead long enough to hold the fan aside; the full check scripts. Numbers: `results.txt`.
