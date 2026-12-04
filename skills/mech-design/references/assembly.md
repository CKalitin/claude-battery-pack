# Phase 6: Assembly sequence

**Entry:** phases 3–5.

## Work
1. Write the order (version README): each step names the parts, the direction they move and the tools.
2. **Sweep every rigid part** along its insertion path through everything already installed. **Wires, ties and flex circuits are obstacles** for rigid parts; a rigid part may pass a wire only if the wire is in place and moves aside in a way that is physically possible and written down.
3. **Flexible parts** (leads, flex PCB tails) are not swept, but each deflection is listed (repo: `DEFLECT`) with the move that makes room, and that move must be doable by a hand: no "bend the tail up and back over the plate top" that the material can't do.
4. **Terminated ends** (moulded plugs, lugs, crimped receptacles) pass every hole and cut-out on their route in the order they are fitted. A moulded C13 at the far end of a lead can't be pulled through a C14 cut-out.
5. **Tool paths** for every fastener at the step it is tightened (socket/driver cylinder, real size).
6. **Service:** the owner's service actions (fuse lift-out, strap removal, lid off) each pass with only the named parts moved.
7. Time it: the owner's budget is about one night of wrench work.

## Exit checks
- [ ] Assembly check PASS: every step's sweeps, every tool path, every service removal.
- [ ] Every ALLOW/DEFLECT entry has a written, physically possible reason; none hides a whole family (prefix matches only the part meant).
- [ ] Positive control: a planted part that blocks a step makes the check FAIL.
