# Part 2: the one-evening build (25 Dec 2026, after the break review)

**First power after 8.5 h likely, 13.9 h bad; lid on and tools away after 9.6 h and 16.0 h.** The bad case needs a planned stop. Two people, 65 min of breaks included. All minutes are human hand-work estimates; nothing has been timed.

- Before the review it was 8.0 and 13.0 h. The added time is mostly the inlet going into the lid, five earth readings instead of one, and the fan. The pack bars staying on saves 22 min.
- It holds only if the cells are clamped, unjoined, in the shell, with both pack bars on (ops's decision, 24 Dec, with conditions; not Chris's word).
- Prep is about 28 h of one person's work: 21.6 h plus about 6.2 h making the leads Chris agreed to build. With the evening about 38 h, not 20 h. By task: `prep.md`.
- The 27 kg live lift is gone. The heaviest live-side lift is the wired unit, about 4.6 kg.
- Hard blocker, not in any of these hours: gate 12.5 needs a released pack image and the section 7 records. Without them the contactor may not close.

Sources: [csv] = `estimate-independent.csv`; [m] = my estimate. The full timetable is `schedule.txt`, made by `schedule.py`.

## The order
Step by step in `order.md`. In short:
1. Prep: clamp the cells, each still single. Lower the unjoined stack into the shell, black caps on every stud.
2. Prep: wire deck 1, charger, bay, deck 2, inverter, BMS and relay as one unit, bay screws tight. Test it dead.
3. Prep: rehearse the drop with both pack bars loose, mark them, tighten them, lower the unit once more, take it off again. Cover, sign, voltages written down, series bars in another room.
4. Evening: measure first. Series bars, bar B last. Flex. Lower the unit. Close the plates, mains tests, main fuse, first close.

The measurements behind it are in `part1b.md`.

## 1. The evening
Clock from the start. A = builder, B = second person.

| Likely | Bad | A | B |
|---|---|---|---|
| 0:00 | 0:00 | safety talk 12 | same |
| 0:12 | 0:20 | **eight voltages against the prep list, pack + to pack − about 0 V** 20; pack-bar nuts checked 6 | fetch the series bars, lay out nuts, check covers 14 |
| 0:38 | 1:02 | series bars A, A, then B 56. **13 V from 1:34 (bad 2:37)** | same |
| 1:34 | 2:37 | break 10 | break |
| 1:44 | 2:47 | flex, ten readings 31 | unit: ribbons, plugs tugged, ring caps 20 |
| 2:15 | 3:40 | meal 30, module covered | meal |
| 2:45 | 4:10 | tighten 16 nuts and 5 taps again 24; gate 12 | clear the bench, sling the unit, **count 16 caps**, towels out 17 |
| 3:21 | 5:08 | **stop 1 possible.** Lower the unit on two pins 20 | same |
| 3:41 | 5:43 | deck-1 screws 14; main fuse block, no fuse 13; main − joint 8 | inlet over the wall 5; rear plate 17; fan screws 10; chassis wire 8; LED board 14 |
| 4:44 | 7:35 | **stop 2.** Break 15 | break |
| 4:59 | 7:50 | front plate and feet 24 | same |
| 5:23 | 8:32 | C04 again 3; C02 gate 17; J2, J3 and flex tail 8; inspection 15 | earth leads 7; lid leads 9; inlet into the lid 25; four earth rings 10 |
| 6:14 | 10:00 | five earth paths 20; mains-to-earth check 13 | same |
| 6:47 | 11:00 | gate before the fuse 17; fuse, strap, B+ ring 23; J1 and button 9 | count tools 8; write up 5 |
| 7:36 | 12:22 | break 10 | break |
| 7:46 | 12:32 | gate before first close 32 | reads the list aloud |
| 8:18 | 13:32 | first close 9; polarity 5. **First power 8:32 (bad 13:57)** | first close 9 |
| 8:32 | 13:57 | small load 10; **ribbons out** 6; lid 18; antenna 3; one close with the lid on 20 | ribbons 6; lid 18; tidy 20 |
| 9:37 | 16:01 | end | end |

**Stops.** Stop 1 (3:21): bars on and tightened, under covers and a box marked "LIVE, 13 V, no fuse". Stop 2 (4:44): unit fixed, no main fuse, J1 out, top boxed.
**Go / no-go.** Past stop 2 the likely case still needs 4.9 h and the bad case 8.4 h. If stop 2 comes later than 5:30, stop there and finish another evening. Don't start the fuse gate (6:47) after 22:00. My limits.
**Start time.** A 13:00 start gives 13 V at about 14:35, the fuse gate at 19:47 and first power at about 21:30. An 18:00 start puts first power at 02:30: don't.

Not in that evening: wall power, first charge, 400 W run, 175 A run (13.6 to 13.11).

## 2. Prep
| Block | Likely h | Bad h | Source |
|---|---|---|---|
| Tools, work area, counting parcels (2, 3, 4) | 2.6 | 4.4 | [csv] |
| Cells: inspect, meter, order (5) | 0.7 | 1.2 | [csv] |
| Test the bought parts (8) | 1.1 | 1.9 | [csv] |
| Leads: label, splice, check (6, without making) | 1.0 | 1.7 | [csv] |
| Shell, bay and decks (9) | 7.4 | 12.3 | [csv] |
| Stack, clamp, deck height, one gate, both pack bars (10) | 3.0 | 5.1 | [csv] |
| Stack into the shell; wire the unit (11) | 2.9 | 5.1 | [csv], two steps split by me |
| Lid without its inlet (12) | 1.1 | 2.1 | [csv], two steps split by me |
| Wall lining, towels, ribbons, pins, cut key 20; **ops's conditions** (caps, films, sign, voltages) 24; rehearsal 45; second landing 20 | 1.8 | 3.3 | [m] |
| **Sum** | **21.6** | **36.8** | |
| Make the leads Chris agreed to build (C03, C10 to C15, C17): 19 steps, 8.9 h in the plan | about 6.2 | about 11 | [m]: 0.7 and 1.2 of the plan, the ratio seen in sections 9 and 10 |
| **Prep total** | **about 28** | **about 48** | |

**The other eight cables (C02, C04 to C09, C16) come ready-made from the vendor** (Chris, 18 Dec; upheld by ops). Price and delivery are in `prep.md`.

Board soldering, flashing and testing are extra (26 h in the plan's own figures). The sum counts each step once; about 2.6 h of it needs a second person too.

What can shrink, and by how much: `prep.md`.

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
- **Instead:** the unjoined stack goes in during prep, about 22 kg, one person at each end, straps under the end plates and out at the ends (step 11.2). Any contact is then one cell at 3.2 V. That can still burn, so the caps and film stay on.
- **In the evening:** the 4.6 kg unit on two ribbons. They run crosswise under deck 1 at x −84 to −59 and x 60 to 85, so they share the load evenly. A holds both ends of the rear one, B of the front one. Two pins guide the last 75 mm. **The ribbons stay in until the last gate before the lid,** so the unit can come up again in one piece.
- **What covers the copper:** Kapton on bars and nuts, a Kapton cap on the + end only, Kapton on the wall lips. The − end must be bare: the shunt lands on it. The Mylar film lies under the bars and covers nothing. The unit's rings are capped and its fuse is out.
- **If the ribbons fail in rehearsal:** deck 1 with the bay goes down first and deck 2 separately, about 45 min more [m].

## 5. Merged or dropped, with the twin
| Check | What happens | Twin |
|---|---|---|
| 10.11, 24 h wait | same evening | points 2 and 3 of section 3; weaker for the buried nuts |
| 10.1 dry run | kept | the rehearsal doesn't cover the series bars |
| 12.10, 12.21: strap out and in again | dropped | mains tests are done before the strap first goes in; 12.1 and 12.5 still gate it |
| 12.16 polarity | in prep, on the finished leads | the inlet is only screwed in that evening, not rewired |
| 12.17 earth paths | kept, evening, five readings | – |
| 12.18 mains-to-earth check | kept, evening | – |
| 11.18, C05 meter readings | in prep, on the unit | plugs tugged and labels read again before the drop |
| C04 | prep, and again after the front plate | – |
| 12.19 earth test after 24 h | later evening, before wall power | – |
| 11.19, 12.1, 12.5 gates | kept whole | – |

**Features kept, not cut:** charger, inverter and its fan, own BMS and flex with five thermistors, Tesla shunt, contactor, LED board, Wi-Fi antenna, isolation sensing, full hole grid, SB175. I didn't audit every small feature against the requirements list, so I name none as "nobody asked".

## 6. Money and things not ordered
| Item | Price | Status |
|---|---|---|
| Bench supply | owned, 5 A | none needed (Chris, 29 Dec) |
| Insulation tester | dropped | Chris, 29 Dec; meter check and GFCI outlet instead |
| Powerpole crimper | about CAD 35 | in no order |
| Luggage scale | CAD 22.99 | in no order |
| Two 2.5 mm L-keys, one cut to a 36 mm leg (Bondhus 12254, USD 3.80) | under CAD 10 [m] | not confirmed |
| 3/8 inch extension, 75 mm or more; magnet on a stick | about CAD 20 [m] | in no order |
| **M4 threaded steel rod for the two guide pins**, 100 and 115 mm | about CAD 5 [m] | in no order |
| Two flat ribbons, two lifting straps, two towels | about CAD 30 [m] | not confirmed |
| 12 V load of 1 to 5 A with an SB175 plug | about CAD 40 [m] | in no order; without it 13.4 falls away, first power doesn't |
| Spring-steel M6 discs | not found | optional |

About CAD 470 for the listed tools and CAD 105 of my estimates. Two small cut changes are decided and in the model (`part1b.md`).

## Open points
- ⚠️ Do the black caps still push on with the film under them? Try one at P1.
- ⚠️ The inlet hangs over the wall on C15 from the landing until it goes into the lid, about 2 h. Pins taped, no cord near it.
- ⚠️ `parts.csv` has no spare 250 A fuse or spare cell; one mistake there ends the evening.
