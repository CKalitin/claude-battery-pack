# Phase 3: Layout and clearance budget

**Entry:** phases 1–2.

## Work
1. **Type the clearance rules with sources** before measuring: e.g. pack + to − ≥ 10 mm, pack copper to chassis ≥ 7 mm, mains-live to LV ≥ 6 mm, mains to chassis, insulated wire to sharp edge. Separate by distance, not plastic ("plastic can tear").
2. **Classify every part into the rule sets** (+ copper, − copper, chassis, mains-live, LV, insulated). A new part that is in no set is a check not run: fail the run on unclassified conductive parts. Connector bodies that contain live terminals belong to the live set. The LED board, antenna, buttons, relays and contactor housings are LV.
3. **Budget the stack-ups** (heights, gaps) with tolerances of sheet thickness, powder coat (≈ 0.05–0.13 mm per side), G10 (±10 %), and the owner's look rules.
4. **No dead space.** Every volume has a function or the envelope shrinks. Symmetry and alignment are part of the look: centre what reads as centred (the owner asked for the fan centred on the back plate).
5. **Busbars on top**, shortest conductor length, fewest joints.
6. **Fast render** each layout move and look at it: the owner judges looks from renders.

## Exit checks
- [ ] Clearance rules typed with sources; each part in exactly one set (or listed as insulated/neutral with a reason).
- [ ] Clearance check CLEAN, and its positive control fails on a planted part placed 1 mm off.
- [ ] Envelope CLEAN; exceptions listed with the owner decision.
- [ ] Fast render looked at; asymmetry, near-touches and dead volume noted and fixed.
