# Phase 5a: Loads and heat

**Entry:** phases 3–5 (layout, part thicknesses, fasteners known). Re-run after any change to a load path or a heat source.

## Work
1. **Load cases from phase 0**, each with its governing source cited (a team or competition rule with clause, a standard, a maker's limit, an owner requirement). Name the cases that bound the scope and say why; a scenario is not a bound. Typical: shock (e.g. 5 g forward/vertical, main-battery: UBC Solar via Formula Student 8.4.B), handling and lying on a side, lifting, vibration (first mode), cell swelling end-of-life force, bolt preload, terminal pull limits.
2. **Per case: hand calc or FE**, with every input and its source (material property and temper, thickness, coat, friction coefficient, maker's force limit). Write the load path part by part to the fixed base.
3. **Friction counts only with a calc at the governing load**, and only where the governing rule accepts friction (some, e.g. Formula Student EV 5.5.12, require a physical test). An unmeasured coefficient is ⚠️ with both bounds.
4. **Thermal, per heat source** (converters, contactor coil, busbar necks, fuses, cells): dissipation at the worst case, the cooling path (airflow, conduction), and the maker's derating curve or forced-air condition. State the margin or the shortfall.
5. **Worst case stated** per case: which input at which bound.
6. **Open items** go to the release list: each with the bench test that would close it (what, how, pass level). They block release unless the owner accepts them in an issue.

## Exit checks
- [ ] Table: case → governing source → method (calc/FE file) → result → limit → margin (≥ 1) or ⚠️ with the bench test named.
- [ ] Every heat source vs the maker's derating, with the cooling condition the maker assumes.
- [ ] FE (if used) has a mesh/sanity check against a hand calc on one case.
- [ ] Open items listed for release.
