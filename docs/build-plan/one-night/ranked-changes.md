# One night: what is possible, and what each change buys (24 Dec 2026)

All minutes are the BUILDER's, likely case, from the independent estimate (estimate.csv), which was judged from the step text. Nothing has been timed. (g) = guess by the design helper. Breaks and tiredness are not in the session times.

## Answer
A strict single night with only board work before it is NOT possible by any safe set of changes we found.
- Now: 1,306 min, 21.8 h of the builder's own work; 27 h by the clock with breaks and tiredness.
- After design changes: about 21.2 h. Moving work onto a bench doesn't delete it.
- If two people shared everything perfectly, about 17 h would still be the floor.
- Cutting everything that serves neither safety nor a request of Chris: at most 195 min.
- Also dropping charger, inverter, own BMS, contactor and shunt: about 9.6 h left.

## Versions
| | Earlier days | Then | Longest session |
|---|---|---|---|
| (a) strict single night | board work only | 21 h, does not fit | 21 h |
| (b1) sub-assemblies before, one session | about 12.7 h | 9.3 h likely, about 16 h bad case | 9.3 h |
| (b2) sub-assemblies before, two sessions, power unit | about 12.7 h | 3.5 h, a covered stop of a day, 6.1 h | 6.1 h (10.7 h bad case, with a stop inside it) |
| (b3) as b2 without the design change | less, not summed | 3.5, 4.2 and 4.4 h | 4.4 h |

The target of 420 min for module, assembly, closing and first power is missed: 534 is the best we found.
RECOMMENDED: b2. Live bars come first in session 1. The stop after it (module in the shell, bars covered, no fuse in) gives the second tightening its full day, so the doubtful "tighten again after 3 h" isn't needed.
Earlier days are dead metal and single cells at 3.2 V. They can be cut into pieces of any length.

## Ranked changes
| # | Change | Saves | Cost | Delivery | Recheck | Safety |
|---|---|---|---|---|---|---|
| 1 | Clamp the cells, set the deck height on an earlier day, no bars on | 117 off the night | 0 | none | sign and voltage gate again on the night | better: live bars start with a rested person |
| 2 | One power unit: deck 1, bay, deck 2, inverter, board, leads, wired and tested dead on the bench, lowered once | 116 off the night, and 35 (g) by testing it there | under USD 20 (g) | with SendCutSend | new screw positions in end plates and deck 1, notch in deck 2, stiffness, sweep, grip | more tests without a battery; one heavier lowering over covered live copper |
| 3 | Chris's choice: drop both mains converters | up to 306 overall, most of it earlier days | saves money | none | large redesign | no mains in the pack; charging through the SB175 only |
| 4 | Chris's choice: bought BMS instead of our boards, contactor, shunt, flex | up to 228 overall | not priced | not looked up | large redesign | loses telemetry and possibly the 300 A burst |
| 5 | Ready-made leads, all of them | about 2 h by our own estimate, not in the 21.8 h (it assumes them) | USD 500 to 550 a set (an estimate) | about 3 weeks (estimate) | drawings rev AI | crimps pull-tested by the vendor |
| 6 | Bought red box instead of the cut shell (Chris's choice) | up to 57 | not priced | - | redesign | none |
| 7 | Remove checks another check already covers; marks, trial fits, thread trial | up to about 125, mostly earlier days | 0 | none | each one read again before it goes | I accept only those whose twin is named |
| 8 | Cut-off wheel for the four rods | 25, second person | tool | local shop | none | away from the cells |
| 9 | Window cover per bar from spare Mylar | 10 (g) | 0 | none | must not slip | better |
| 10 | End plate and floor fit one way round (one foot 6 mm instead of 10) | 8 (g), and a 2 h rework risk | cut shape | with SendCutSend | foot strength | none |

NOT cut, against the feature reviewer's list: the second tightening. No maker asks for the 24 h, but no source says a joint like ours needs no second tightening either; in b2 it costs little.

## Safety changes, do them in any version
- **Bar order:** both pack bars first, then A1 and A2, series bar B last. B then has one free place. Today, bar B on the wrong studs is a 6.4 V dead short. No part changes.
- **In-bar:** an ear of 14 x 4 mm so it can't go in flipped, which would bypass the 250 A fuse.
- **In-bar gap, DESIGN ERROR, confirmed in the model:** right way round it runs 1.3 mm beside the pack + bar for about 27 mm, same height. The pack + bar's slots let it slide about 2.8 mm. If they touch, the 250 A fuse is bypassed and nobody notices. Fix: move the in-bar's edge away until the gap is more than the travel, plus tape. Needed in every version.
- **Tape on both faces of bars A,** so there is no wrong face.

## SendCutSend changes, all before he pays (order stays on hold)
Series bars 25.5 mm wide so the M3 holes come tapped; in-bar ear; end-plate foot; lid earth stud moved about 45 mm to the rear so four single rings fit; for the power unit: a second deck-1 screw position and a notch in deck 2. Limit USD 2,000, now 1,878.26: about 122 left.

## Questions for Chris (one issue)
1. b2 (recommended), b3, or fewer features?
2. Ready-made leads, about USD 500 to 550?
3. Yes to two firmware limits: 40 A until the joints are measured under load; every charge stops after 8 h (the cell maker's limit)?
