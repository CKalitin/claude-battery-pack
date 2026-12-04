# Phase 1: Interface lock

Owner rule (2026-11-30): "Lock interfaces before detailed work": dimensions, mounting and connector locations (chosen to minimise wire-run length) first, then electrical simplification, then PCB routing. The system owner gets its way on interfaces when that is the better overall design. Re-spins are fine when they improve the design.

**Entry:** phase 0 gate.

## Work
1. **Envelope** inside the dominant constraint. Everything that sticks out is an accepted, listed exception with its owner decision.
2. **Mounting:** how each sub-assembly is constrained in all six degrees of freedom ("the module must be constrained (obviously)"), and by which part. Friction counts only with a calc at the governing load (phase 5a), and a test where the governing rule asks for one.
3. **Connector positions:** each on the edge nearest the device it serves; one connector per destination; mating axis, latch side and pull room chosen now. Wire-run length per connector written down.
4. **Board outlines and keep-outs** sent to the PCB owner. Connectors are locked first; the PCB owner places the rest and routes ("Your job is to insist on proper component placement, PCB is to route it and push back when required").
5. **One source file** for every shared position (main-battery: `spec/interface.md` plus constants in `cad/tower17.py`). Cheap to change: the fast check runs off it before the full chain.
6. Tell every agent whose work an interface touches, in the same step.

## Exit checks
- [ ] Envelope check CLEAN (example, main-battery: clearance_v17 rule 4, footprint x ±156, y ±79).
- [ ] Each connector: position, axis, latch side, run length to its device, in the source file.
- [ ] Each sub-assembly's six DOF constrained by a named part, each with a load path.
- [ ] Partner agents acknowledged the positions.
