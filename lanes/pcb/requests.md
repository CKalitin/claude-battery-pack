# pcb requests ledger (Chris's words; started 2026-11-30)

| # | Chris's words | Where from | Done-test | Owner | Status |
|---|---|---|---|---|---|
| 1 | "Status of latest PCB Rev?" | typed to pcb, 2026-11-30 | answered | pcb | done |
| 2 | "Send renders." | typed to pcb | layer images and 3D of rev B sent | pcb | done |
| 3 | "What are the other heavy jobs?" | typed to pcb | answered | pcb | done |
| 4 | "Look, refer to the ops agent. Ops agent manages blockers and machine resources. Both of your points fall under its responsibility." | typed to pcb | heavy jobs and the PCBWay attestation go through ops | pcb | standing |
| 5 | "I'm fine with all of PCBs recommended solutions" / "Sensor on board taking over is good" | **relayed by ops** (typed to ops), 2026-11-30 | recorded (decisions B31): BMS fab PCBWay once its price is back; J209 out; no close without Chris's override on an untested precharge | pcb | recorded; **an order still needs Chris's own yes to the total** |
| 6 | "Do another pass for flex PCB harness like issues, with the goal of having a more elegant design and simplifying assembly." | owner-requirements (to main-battery) | flex layout DRC clean, fits the CAD, coupon passes, fab quotes compared | pcb + main-battery | layout done, CAD fit clean, labels; coupon and fab quotes (one fab) open |
| 7 | "Iterate on the flex PCB and my experience plugging in connectors. All runs should be minimal stress on corners and easy to plug in." | owner-requirements (to main-battery) | tail with one 19 mm jog, R 10 corners, FH12 fit check on a real part | pcb + main-battery | layout done, CAD fit clean (main-battery 2026-12-01: 0 interferences), tap and end labels added; FH12 fit by hand and coupon need parts |
| 8 | BMS rev B: "Ensure that all routing and placement is as optimal as possible." / black mask / minimum 0603 | typed earlier | reviews passed, fab files, quotes | pcb | done except PCBWay's parts price |
| 9 | "We can solve this with a fuse on the GND, right? And follow good design principles on copper keep out around holes?" | **relayed by main-battery** (to main-battery), 2026-11-30 | LED board: fuse with read DC rating ≥ fault current, keep-outs checked, fault paths written down | pcb + main-battery | fuse chosen; board re-routing; +5V/DATA paths open ⚠️ |
| 10 | "Should we fuse every LED board connection? or is that too much?" | typed to pcb, 2026-11-30 | answered with a recommendation; change only on Chris's word | pcb | answered: ground fuse only; Chris to say |
| 11 | "are you 'Waiting on: PCBWay: BMS file review 1-2 days'?" | typed to pcb, 2026-11-30 | answered from the live page | pcb | answered |
| 12 | "do we have a render of the led board yet?" | typed to pcb, 2026-11-30 | render sent | pcb | sent |
| 13 | "Are the islands of interrupted copper that is missing a bad thing? fill with copper maybe a bad idea, but rerouting so we don't have empty islands might be a good one?" | typed to pcb, 2026-12-01 | strips kept as joined 5 V copper, no long bridges, gates pass | pcb | done on the board |
| 14 | "Apply this logic to the BMS board as well where applicable, wrt islands" | typed to pcb, 2026-12-01 | empty pockets filled with grounded copper where a via fits, checks pass, fab files regenerated | pcb | done on the board; **PCBWay/NextPCB re-upload pending, before any order** |
| 15 | "What is the coupon?" | typed to pcb, 2026-12-01 | answered | pcb | done |
| 16 | "I don't want anything on the wire, can we integrate into PCB? PCBs are easier to make than wire harnesses" | **relayed by main-battery**, 2026-12-01 | B+ 5 A and LOAD+ 2 A fuses on the BMS at J203, gates pass, netlist diff shows only this, fresh interlock review, new BOM and quote | pcb + main-battery | on board, pass 8 edits done, second review pending |
| 17 | "If fuse necks and the bending aren't established, I want to derisk instead of ordering a flex PCB. Integrate fuses onto BMS board or another solution." then "No, I'm fine with flex, just so long as it's not high risk." | typed to pcb, 2026-12-01 | flex with no fusible neck: every tap has a rated catalog fuse whose sheet covers the fault; largest bend radius that fits, within a maker's or fab's published limit; checked by main-battery in CAD | pcb + main-battery | T2/T4 tabs narrowed after compliance check; scope now: keep the flex, chip fuses replace necks (rigid board dropped) |
| 18 | "What is cost and ship time for these in flex PCB fuses prorotype? Is there lots of prior art to base your design on? If cheap and lots, we can try a prototype of that instead of SMD fuse." | typed to pcb, 2026-12-01 | live coupon price and lead time from at least two fabs; prior art with sources and numbers; a recommendation. No order | pcb | answered: 53.11 USD JLC, concept common, numbers not; see the issue |
| 19 | "2 weeks is super expensive, I want the battery complete in 3. Reevaluate." | typed to pcb, 2026-12-01 | dated lead time for every board and critical part against about 22 Dec 2026, with sources; fastest path for the flex and what changes; no order | pcb + main-battery | schedule.md written; waiting on Chris (issues) and the BMS review |
| 20 | "Bigger back button and have the header always open, so I can always click back" | typed to pcb, 2026-12-01 | read as the Issues page (ops owns it): passed to ops word for word; ops confirms done | ops | done by ops (live, 246d12c); reload the page |

## checkpoint (session cron; recreate after any restart with CronCreate, "23,53 * * * *", recurring)
| Prompt |
|---|
| Checkpoint check-in: read lanes/pcb/STATUS.md and lanes/pcb/requests.md, check jobs and messages, work ≤ 45 min, commit, update STATUS, end; if all waiting, say who and what in one line; spend nothing, speak for nobody. |
