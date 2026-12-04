# Phase 5: Fasteners and joints

**Entry:** phase 4 flats exist.

## Work, per joint
1. **Stack:** head, washers, clamped parts (with coat), nut/insert/tapped thread. Write the stack height.
2. **Engagement:** thread engagement ≥ 1 × d in steel nuts, ≥ 1.5–2 × d in aluminium taps; tapped sheet only where the fab taps that thickness.
3. **Length:** chosen from stock lengths (ISO/ASME series) so the protrusion past the nut is 1–3 threads; never a length that doesn't exist.
4. **Hole and fit:** every round hole matches a row in a fastener table typed from the standard (ISO 273 clearance, tap drill), with coat added (+0.26 mm on Ø). A hole in no row FAILS. Where holes locate parts (patterns on two parts, a bought part's flange pitch), write the tolerance stack: hole position, pitch tolerance, coat, cut tolerance; the screw still passes at the worst case.
5. **Torque:** from the maker (bought parts' stud limits, e.g. a 0.5 N·m inlet flange) or the standard; locking method chosen so it can't use up a small torque limit (a nyloc's prevailing torque can).
6. **Tool access:** a straight driver or socket path to every head and nut, with the tool's real diameter, in the installed state.
7. **Earth joints:** every PE joint is bare metal to bare metal (capped PEM, masked area); the ring lug sits directly under the nut on the bare face, not on coat.
8. **Electrical joints:** current through bolted copper: contact area, disc springs/washers per the maker, no insulators in the clamp path unless rated.
9. **Count:** fewest fasteners per function; one size where possible.

## Exit checks
- [ ] Fastener table check PASS (every hole matched), proven to fail on a planted odd hole.
- [ ] Per-joint table: stack, length (stock), engagement, torque with source, tool.
- [ ] Hardware BOM lists every fastener with length and qty + spares.
