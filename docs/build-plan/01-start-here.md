## 1. Start here

This plan takes the pack from closed parcels to its first full charge and discharge. You need nothing else beside it: no other document, no drawing. Every step says what to pick up, which way round it goes, how tight, what proves it's right, and what to do if it isn't.

**In an emergency turn to the next page.** Read it once now, before you need it.

### Can it be built in one night?

**No.** The hands-on work adds up to about **{total} hours**, by my estimate for one person doing each step for the first time. Nobody has timed any of it. ⚠️ On top come waits that no extra hands can shorten.

**What can be one night is the assembly itself.** If everything before it is finished, section 11 puts the pack together in about {h:11} hours: module into the case, decks, power bay, inverter, board, leads. Better in two evenings: {h:11.1-11.10} hours to the end of step 11.10, and {h:11.11-11.22} hours for the rest. After that night the pack is built but not proven. Closing it, testing its mains wiring and the first charge take another {h:12} and {h:13} hours.

| Wait | How long | Who requires it | Can other work go on? |
|---|---|---|---|
| Power bay: contactor and SB175 nuts, from 9.19 | 24 h | our own rule, no maker's text | yes |
| Case earth joints, second test, from 9.13 | 24 h | our own rule: the coat under the rings creeps | yes |
| Cell module: all cell nuts and flex screws, from 10.10 | 24 h | our own rule; the cell maker gives none | yes, away from the module |
| Lid earth joint, second test, from 12.14 | 24 h | our own rule | very little |
| Second tightening, from 12.21 | 24 h, and after the first load | our own rule | that's when the first tests run |
| First full charge | about 7 h at 20 A | physics: 210 Ah at 20 A, and slower at the end | stay with it |

<!-- src: docs/torque.md Order line; sections 9, 10, 12, 13; docs/README charge estimate 7 h. 2P x 105 Ah = 210 Ah; cells arrive part charged -->
"Our own rule" doesn't mean you may skip it. Copper, washers and coat settle in the first day, and after the next step you can't reach those nuts any more. The number 24 is custom, not a measurement.

### First power waits for three things

1. **The control board.** It ships about 8 January and should arrive about 11 January. ⚠️
2. **A released pack image** of the firmware. There is none yet. The images marked "bench only" never drive the contactor in the pack. ⚠️
3. **That image flashed, read back and compared,** on the bench, with no cells near (section 7).

The eight vendor cables are the fourth unknown: they aren't ordered yet, so they have no date. The board's tests need five of them (C02, C04, C05, C07 and C08).

### The sittings

| | Work | Section | Hours | Waits for |
|---|---|---|---|---|
| **A** | Tools, work area, safety | 2, 3 | {h:2+3} | nothing |
| **B** | Open and count each parcel | 4 | {h:4} | each parcel |
| **C** | Sort and mark the cells | 5 | {h:5} | nothing, they're here |
| **D** | Trial crimps, then your own cables | 6.1 to 6.24 | {h:6.1-6.24} | DigiKey, Powerpole crimper; C10 also the vendor's C05 |
| **E** | Test the bought parts alone | 8 | {h:8} | each part, a bench supply |
| **F** | Flex and LED board | 7.1 to 7.5 | {h:7.1-7.5} | those boards, about 31 December to 8 January |
| **G** | Metal, earth joints, power bay, decks | 9.1 to 9.21 | {h:9.1-9.21} | SendCutSend, from 5 January |
| **H** | Cell module, then its 24 h | 10 | {h:10} | F and G |
| **I** | Control board: solder, flash, test | 7.6 to 7.40 | {h:7.6-7.40} | the board, five vendor cables |
| **J** | Assembly, first half | 11.1 to 11.10 | {h:11.1-11.10} | G and H, a second person |
| **K** | Board onto deck 2, contactor lead, assembly, second half | 9.22 to 9.25, 11.11 to 11.22 | {h:9.22-9.25+11.11-11.22} | I |
| **L** | Fuse, strap, first close, lid, mains tests | 6.25 to 6.28, 12 | {h:6.25-6.28+12} | K |
| **M** | First power, first charge, load test | 13 | {h:13} | L, a released pack image |

Every sitting ends in a state you can leave alone overnight. From the middle of H on, that means covered, labelled and out of reach: the module is live and has no switch.

**The earliest finish.** Everything up to J can be done before the control board arrives. After it, about {h:7.6-7.40+9.22-9.25+11.11-11.22+6.25-6.28+12+13} hours are left. At 4 hours an evening that is about {e:7.6-7.40+9.22-9.25+11.11-11.22+6.25-6.28+12+13} evenings from the day the board and its cables are here. ⚠️ It assumes that nothing fails and nothing is missing.

### What you can do now, to the end of December

In this order. None of it needs a parcel that hasn't come.

1. Read sections 2 and the emergency page. ({h:2} h)
2. Go through the tool list in 3.2 and mark each tool "have it", "borrow" or "buy". Three of them block whole sittings: the 10 A bench supply, the Powerpole crimper and the insulation tester.
3. Set up the work area (3.7).
4. Check, order and mark the cells (section 5), then store them again. ({h:5} h)
5. Count what is already here: cells, inverter, shunt (4.2).
6. With a bench supply: the inverter alone (8.3, 8.4) and the shunt (8.8).
7. Look at the plug on the shunt's own cable and note how many ways it has, 8 or 10 (6.23).
8. Open the fuse parcel from Fisheries Supply if it has come (4.5). The pack can't be finished without its three fuses.
9. When DigiKey's parcel is here: trial crimps with pull tests (6.1 to 6.5). Every later cable depends on them.

### How to read a step

- **The line under the title** gives the time and what is live.
- **Why** is there when the reason isn't obvious.
- **Have ready** lists the parts. A code in square brackets, such as [M1], is the part's name in the tables of section 15, and on the bag you labelled in 4.1.
- **Bold torque** is the setting. Tighten, then paint a stripe across nut and stud.
- **Check** proves the step. No check, no next step.
- **Gate** means there is no easy way back after it. Fill in every box. One box outside its limit stops the work.
- **`____`** is a reading to write down.
- **⚠️** marks a number or a step that nobody has proven: calculated, estimated, or read from a drawing but never tried. This design has never been built, so there are many. Trust your meter over the page.

**If something doesn't fit,** stop and write down what you see. Don't file, bend, drill or force a bought part, and don't "make it work" near the cells.
