# Part 2: the one-evening build (25 Dec 2026)

**8.0 h from talk to first power is reachable in the likely case, 9.0 h to lid on and tools away. The bad case is 13.0 h and 14.8 h, so it needs a planned stop.** Two people, 65 min of breaks included. All minutes are human hand-work estimates; nothing has been timed.

- It holds only if the cells are clamped, unjoined, and already standing in the shell. From loose cells it is about 10.2 h (bad 16.9 h).
- Prep is about 28 h of one person's work: 21.5 h plus about 6.6 h making the leads Chris agreed to build. With the evening that is about 37 h, not 20 h. Making the vendor's eight cables at home too adds about 3 h.
- The 27 kg live lift is gone. The heaviest live-side lift is the wired unit, about 4.6 kg.
- Hard blocker, not in any of these hours: gate 12.5 needs a released pack image and the section 7 records. Without them the contactor may not close.

Sources: [csv] = `estimate-independent.csv`; [m] = my estimate. The full timetable is `schedule.txt`, made by `schedule.py`.

## The order
1. Prep: clamp the cells, each still single at 3.2 V. Lower the unjoined stack (about 22 kg, no pack voltage) into the shell and fit its four hold-downs from below.
2. Prep: wire deck 1, charger, bay, deck 2, inverter, BMS and relay as one unit on the bench. Test it dead, then rehearse its drop onto the dead stack.
3. Evening: fit the bars in the shell, bar B last. Lower the unit, close the plates, mains tests, main fuse, first close.

Model measurements behind it (STLs of 25 Dec, not a full assembly run):
- Cell nuts are at y ±33.5 mm and the walls at about ±81 mm, so a 36 mm driver fits upright over every nut. Wall top is 124 mm above the nuts.
- The four deck-1 screws are reached from the end gaps with an L-key whose long leg is cut to about 35 mm. Free swing is 190° to 285°.
- The fan can sit on the rear plate from prep on. Only its own lead lies in the slide path.
- The unit's centre of mass is only about 7 mm inside the line between two deck-2 posts (part masses partly my estimates). So don't hang it from the posts: use two flat ribbons under deck 1, drawn out upwards. ⚠️ Not proven; the rehearsal decides.

## 1. The evening
Clock from the start. A = builder, B = second person.

| Likely | Bad | A | B |
|---|---|---|---|
| 0:00 | 0:00 | safety talk 12 | same |
| 0:12 | 0:20 | gate, 8 signs and voltages 14 | lay out bars and nuts, check covers 14 |
| 0:26 | 0:42 | both pack bars 22 | hands parts, moves covers |
| 0:48 | 1:18 | series bars A, A, then B 56. **13 V from 1:44 (bad 2:53)** | same |
| 1:44 | 2:53 | break 10 | break |
| 1:54 | 3:03 | flex 28 | unit: ribbons, plugs tugged, ring caps 20 |
| 2:22 | 3:51 | meal 30, module covered | meal |
| 2:52 | 4:21 | tighten 16 nuts and 5 taps again 24; gate 12 | clear the bench, sling the unit 12 |
| 3:28 | 5:19 | **stop 1 possible.** Lower the unit 20 | same |
| 3:48 | 5:54 | deck-1 screws 16; main fuse block, no fuse 13; main − joint 8 | chassis wire 8; rear plate 17; LED board 14 |
| 4:35 | 7:17 | **stop 2.** Break 15 | break |
| 4:50 | 7:32 | front plate and feet 24 | same |
| 5:14 | 8:14 | C02 gate 17; J2, J3 and flex tail 8; inspection 15 | earth leads 7; lid leads 9; chassis ring 6 |
| 5:54 | 9:23 | earth path 8; 500 V test 13 | same |
| 6:15 | 10:01 | gate before the fuse 17; fuse, strap, B+ ring 23; J1 and button 9 | count tools 8; write up 5 |
| 7:04 | 11:23 | break 10 | break |
| 7:14 | 11:33 | gate before first close 32 | reads the list aloud |
| 7:46 | 12:33 | first close 9; polarity 5. **First power 8:00 (bad 12:58)** | first close 9 |
| 8:00 | 12:58 | small load 10; lid 18; antenna 3; one close with the lid on 20 | lid 18; tidy 20 |
| 9:01 | 14:50 | end | end |

**Stops.** Stop 1 (3:28): bars on and tightened, under covers and a box marked "LIVE, 13 V, no fuse". Stop 2 (4:35): unit fixed, no main fuse, J1 out, top boxed.
**Go / no-go.** Past stop 2 the likely case still needs 4.4 h and the bad case 7.5 h. If stop 2 comes later than 5:30, stop there and finish another evening. Don't start the fuse gate (6:15) after 22:00. My limits.
**Start time.** A 13:00 start gives 13 V at about 14:45 and first power at about 21:00. An 18:00 start puts first power at 02:00: don't.

Not in that evening: wall power, first charge, 400 W run, 175 A run (13.6 to 13.11).

## 2. Prep
| Block | Likely h | Bad h | Source |
|---|---|---|---|
| Tools, work area, counting parcels (2, 3, 4) | 2.6 | 4.4 | [csv] |
| Cells: inspect, meter, order (5) | 0.7 | 1.2 | [csv] |
| Test the bought parts (8) | 1.1 | 1.9 | [csv] |
| Leads: label, splice, check (6, without making) | 1.0 | 1.7 | [csv] |
| Shell, bay and decks (9) | 7.4 | 12.3 | [csv] |
| Stack, clamp, deck height (10) | 2.7 | 4.7 | [csv] |
| Stack into the shell; wire the unit (11) | 3.1 | 5.4 | [csv], two steps split by me |
| Lid with its mains tests (12) | 1.8 | 3.5 | [csv] |
| Line the walls 10, ribbons and cut keys 20, rehearse the drop 30 | 1.0 | 1.8 | [m] |
| **Sum** | **21.5** | **36.7** | |
| Make the leads Chris agreed to build (C03, C10 to C15, C17): 20 steps, 9.5 h in the plan | about 6.6 | about 11 | [m]: 0.7 and 1.2 of the plan, the ratio seen in sections 9 and 10 |
| **Prep total** | **about 28** | **about 48** | |

**The other eight cables (C02, C04 to C09, C16) aren't in this sum.** If they are home-made too, add about 3 h, bad 5 h [m]; the plan has no steps for making them.

Board soldering, flashing and testing are extra (26 h in the plan's own figures). The sum counts each step once; about 2.6 h of it needs a second person too.

**Pieces that fit an evening each:** counting and part tests 3.7 h; cells 0.7 h; cables 3 × 2.2 h plus checks 1 h; shell 3.5 h; bay and decks 3.9 h; stack 2.7 h; unit wiring 3.1 h; lid 1.8 h; rehearsal 1 h. The bay's own 24 h wait falls between two of them.

**Can prep shrink?**

| Change | Saves | Price or twin |
|---|---|---|
| Ready-made leads | about 6.6 h | USD 500 to 550, about 3 weeks (both estimates in `ranked-changes.md`) |
| Cut-off wheel for the rods | 25 min | tool, price not looked up |
| Open and count each parcel only when its step comes | about 25 min [m] | twin: the "have ready" list. Risk: a missing part shows late, so still count SendCutSend, cells and fuses on arrival |
| Drop the dry run 10.1 | 8 min | twin: the rehearsal on the dead stack |

With all of it: prep about 20.5 h, whole job about 29.5 h. **20 h in total isn't reachable.** Shell, bay and decks (7.4 h) and the unit's wiring (3.1 h) stand in the way, and each serves a requirement.

## 3. Second tightening after 24 h: not needed as a wait
- **No maker or standard found asks for it on these joints.** The plan calls it our own rule (13.10). The EVE LF280K sheet limits torque to 6 N·m; the search summary showed no retightening rule (sheet not opened).
- [Xbrele, a switchgear maker's blog](https://xbrele.com/busbar-bolted-joint-best-practices/): "Do not apply a blanket 48–72-hour or 30-day re-torque schedule." It defers to the equipment maker.
- [EPRI 3002011484](https://restservice.epri.com/publicdownload/000000003002011484/0/Product) recommends the right torque with a Belleville washer. It lists low-resistance measurement among the inspection methods.
- [Reyher's guide](https://www.reyher.de/fileadmin/user_upload/Downloadbereich/Produkte/Sichern_von_Schraubverbindungen_P6_EN1_ks.pdf), page 4: settling can cost a joint all its preload. DIN 127 split washers, the kind we use, only get "squashed flat" and can't compensate. DIN 6796 discs can, against settling but not creep. Its "24 hours" is glue curing, not bolts.

**Settling is real, so replace the wait, not the tightening:**
1. Tighten all 16 nuts and 5 taps again the same evening, after the meal and before the unit covers them (24 min, in the timetable). ⚠️ No source says how much settling is over by then.
2. On a later evening, at least 24 h on, tighten the six nuts reachable from the top (13.10).
3. Watch the buried joints by measurement. At a steady 40 A, log each group's voltage step, on the first load run and again after the first full charge. Compare the groups with each other and with the first run. This finds a bad joint, not a slightly loose one: two studs share each group's current.
4. If a group drifts: J1 and strap out, unit off, look. About 2.5 to 3 h [m].

**Until 2 and 3 are done:** 40 A at most, someone in the room whenever it charges or runs, main fuse out when left alone.

**Better washers, worth a look, not a condition.** With 4 N·m (about 3.3 kN), 3 µm of settling would cost about 31 % of the clamp force with split washers and about 2 % with steel DIN 6796 discs (`disc.py`, assumes K 0.2). The discs in the McMaster cart (91477A161, 25 for USD 3.63) are 18-8 stainless, and Reyher says such steel only partly has the spring. Spring-steel M6 discs are needed; no Canadian source or price found. A 14 mm disc fits at all 16 studs (8.2 mm to the nearest part). What it rests on still needs design: its edge overhangs our 12 mm flat washer.

## 4. The lift
- **27 kg live on straps: I don't recommend it.** Two people, unfused 13 V, about 1.5 mm of clearance and no proven strap path is too much for one evening.
- **Instead:** the unjoined stack goes in during prep, about 22 kg, one person at each end, straps under the end plates and out at the ends (step 11.2). Any contact is then one cell at 3.2 V. That can still burn, so the tops stay under film and card.
- **In the evening:** the 4.6 kg unit on two ribbons. A holds the ribbon ends at the rear, B at the front, B steadies the contactor side. It goes straight down, no tilt; C12 is tied inwards. The ribbons come out upwards, one at a time.
- **What covers the copper:** Mylar cap and Kapton on the bars, wraps on both raised ends, lined walls, side slots filled. The unit's rings are capped and its fuse is out.
- **If the ribbons fail in rehearsal:** deck 1 with the bay goes down first and deck 2 separately, about 45 min more [m]. If the stack can't go in unjoined, use today's step 11.2 at 22 kg live, not the 27 kg.

## 5. Merged or dropped, with the twin
| Check | What happens | Twin |
|---|---|---|
| 10.11, 24 h wait | same evening | points 2 and 3 of section 3; weaker for the buried nuts |
| 10.1 dry run | dropped | rehearsal on the dead stack |
| 12.10, 12.21: strap out and in again | dropped | mains tests are done before the strap first goes in; 12.1 and 12.5 still gate it |
| 12.16 polarity, 12.17 all earth paths | in prep, on the wired lid | in the evening one 10 A test from earth pin to shell covers the only new joint |
| 12.18 insulation at 500 V | kept, evening | – |
| 11.18, C04 and C05 meter readings | in prep, on the unit | plugs tugged and labels read again before the drop |
| 12.19 earth test after 24 h | later evening, before wall power | – |
| 11.19, 12.1, 12.5 gates | kept whole | – |

**Features kept, not cut:** charger, inverter and its fan on the rear plate, own BMS and flex with five thermistors, Tesla shunt, contactor, LED board, Wi-Fi antenna, isolation sensing, full hole grid, SB175. I didn't audit every small feature against the requirements list, so I name none as "nobody asked".

## 6. Money and things not ordered
| Item | Price | Status |
|---|---|---|
| Bench supply, 10 A | CAD 317.43 | in no order |
| Insulation tester | CAD 93.58 | in no order |
| Powerpole crimper | about CAD 35 | in no order |
| Luggage scale | CAD 22.99 | in no order |
| Two 2.5 mm L-keys, one cut to 35 mm leg | under CAD 10 [m] | not confirmed |
| Two flat ribbons, two lifting straps, wall lining | about CAD 30 [m] | not confirmed |
| 12 V load of 1 to 5 A with an SB175 plug | about CAD 40 [m] | in no order; without it 13.4 falls away, first power doesn't |
| Spring-steel M6 discs | not found | optional |

About CAD 470 for the listed tools and CAD 80 of my estimates. No cut part and neither released order changes.

## Please run in `assembly_v17.py`
1. Shell with plates parked 32.55 mm out, fan on the rear plate.
2. Clamped stack without bars, straight down; floor sheet; four hold-downs from below.
3. Pack bar −, pack bar +, A, A, B; a 36 mm driver and socket on each of the 16 nuts between the walls.
4. Flex, then the whole wired unit as one body, straight down.
5. Side key with a 36 mm leg at the four deck-1 screws; bay screws; 5191 with its key; main − nut.
6. Rear plate with its fan, LED board and diffuser, front plate.
7. C16 plug into the inverter with the lid beside the shell; then strap, fuse, B+ ring, lid.

## Open points
- ⚠️ C15: with the inlet already in the lid, the lid stays tied to the unit by about 295 mm of cable while it is lowered, and B has to hold it. If the rehearsal shows this is awkward, the inlet goes into the lid in the evening: about 25 min more, and polarity and insulation are tested after it.
- ⚠️ Does "only dead sub-assemblies" allow the clamped, unjoined stack in the shell? I read it as yes, since your order allows single cells at 3.2 V. If not, add about 2.2 h.
- ⚠️ Home-made cables conflict with Chris's own words of 18 Dec (MB-44, `decisions.md`): "crimping JSDs and minifits, I'm not going to do that". He agreed to the rings, splices and high-current leads. C02, C04 to C09 and C16 were left to the vendor. I found no later word from him, so ops's decision needs his yes for those eight.
- ⚠️ `parts.csv` has no spare 250 A fuse or spare cell; one mistake there ends the evening.
