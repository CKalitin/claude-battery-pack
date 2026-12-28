# Build plan of the pack, v17 option D: outline (24 Dec 2026)

**One evening is not possible.** The README has 24 h waits before a second tightening (cell bars, contactor and SB175 nuts, earth joints), and the BMS board arrives about 8 Jan. The plan is split into sittings, each ending in a safe state where the pack can be left alone.

## Sittings (order of work; hours are filled in from the step list, as estimates)
| Sitting | Work | Waits for |
|---|---|---|
| A | Open, count and check every order; meter and order the cells; tools and work area | each parcel |
| B | Cables made at home: trial crimps, pull tests, C03, C10 to C15, C17 | DigiKey, Newark, tools |
| C | LED board and flex: solder, then bench test | LED board and flex, shipped 25 Dec, no delivery date yet |
| D | Metal and copper: tap, chase, clean, dry fit; earth joints; power bay on the bench; start of its 24 h wait | SendCutSend, from 5 Jan |
| E | Charger, inverter, relay and contactor alone on the bench | their parcels |
| F | BMS board: hand soldering, firmware, bring-up steps 0a to 21b | BMS, about 8 Jan; scope and hot air |
| G | Cell module: clamp, bars, 24 h wait. Live from here | D |
| H | Module into the shell, decks, power bay, leads, boards | F, G, vendor cables |
| I | Fuse, strap, polarity, earth test, lid, mains tests | H |
| J | First power, first charge, load test, last tightening | I |

## Parts of the document
1. **Start here:** answer, calendar, sittings with hours, what can start now, how to read a step
2. **Safety:** what is live at each step, what must never touch, tools, clothing, fire, when to stop
3. **Tools and supplies:** each tool, its setting, where it is used, where it comes from
4. **Opening the orders:** per parcel, each part with count, how to recognise it, what to measure, reject limits
5. **Cells:** checks, order in the stack, pairing
6. **Cables:** every cable C01 to C17, end by end: cut, strip, crimp, pull test, label, continuity
7. **Boards:** flex, LED board, BMS hand soldering, firmware, bring-up with expected readings
8. **Bench checks of bought parts:** charger, inverter, contactor, relay, shunt, fuses
9. **Metalwork and sub-assemblies:** tapping, cleaning, earth joints, build stand, power bay
10. **Cell module**
11. **Assembly**, README steps 1 to 14
12. **Closing:** fuse, strap, J1, polarity, earth test, lid, mains tests, antenna
13. **First power:** staged, with expected reading and stop condition at each stage; first charge; load test; second tightening
14. **Opening it again**, and a fault table: what you see, likely cause, what to do
15. **Tables:** torque card, parts by order and step, tick list per sitting
16. **Not proven yet**, and sources of every number

## How each step is written
Have ready (part, number, count, which order), tool and bit, what to do, torque, which way round, the check that proves it, what goes wrong and the way back, what is live, time.

## How it is checked
- A script compares the parts used in the steps with the orders: nothing ordered and unused, nothing used and unordered, counts right.
- A script compares every torque in the steps with the torque table.
- Fresh reviewers check numbers against the sources; a fresh first-time builder walks through it holding only the plan.
