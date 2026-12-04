# Phase 7: Wiring and harness routing

**Entry:** phases 1, 3 and 6 (positions, clearance sets, order).

## Work
1. Route every lead as a real solid (spline), not a straight line: bend radius ≥ 3 × OD (in-house), the first/last mm straight along the connector axis, clearance to parts and to other wires.
2. **Lengths from the routed centre line**, plus service loops for lid-mounted ends (main-battery W6: +150 mm); margins written and provisional lengths marked.
3. **Unfused tap runs** within the project's limit (main-battery W3: ≤ 178 mm, ABYC E-11 via secondary sources ⚠️), or a fuse on a board at the source. Parts on PCBs over parts on wires: no inline fuses or holders.
4. **Every plug:** seen from above, pull room along the mating axis, finger room beside the latch; flag receptacles' exit direction checked against neighbouring tabs (a 90° flag exits in its blade plane).
5. **Live leads** in the mains set, LV leads in the LV set; the clearance check sees every one.
6. Ties every 50 mm, heads up; ties don't hit parts.
7. Harness drawings (vendor-built) match the model: lengths, terminations, connectors, which end the vendor terminates.

## Exit checks
- [ ] Router converged; bends ≥ 3 × OD or listed with reason; ties placed.
- [ ] Plug audit: each plug's view, pull and finger numbers.
- [ ] Harness drawings and BOM agree with the model's lengths and parts.
