## 1. Start here

This plan takes the pack from closed parcels to its first full charge and discharge. You need no other document.

**In an emergency: next page.** Read it once now, before you need it.

### Can it be built in one night?

**No.** The hands-on work adds up to about **{total} hours**, by my estimate for one person doing each step for the first time. Nobody has timed any of it. ⚠️ About half is building, half is checks and tests (page 3). On top come waits that no extra hands can shorten.

**What can be one night is putting it together.** If everything before it is finished, the module, decks, power bay, inverter, board and leads go into the case in about {h:J+K} hours. Two evenings are better: {h:J} hours for sitting J, {h:K} for sitting K. That builds the pack but doesn't prove it: closing it with its mains tests takes another {h:L} hours, and first power and charge {h:M}.

{contents}

{emergency}

### Where the {total} hours go

{hours}

"Building" can't be left out. "Checks" are the inspections, meter readings, trial crimps and tests that find a fault before it burns something or strands the build; I don't recommend skipping any. "Can wait" is for after the pack is in use.

**What would save time** (my estimates ⚠️):

- **A second person** has to be there for {person} steps anyway, and can count parcels while you crimp or tap. That saves you up to about {h:B} hours, but none of the waits.
- **Ready-made power leads and earth leads** would remove most of sitting D, about 8 of its {h:D} hours. No price has been asked, and the vendor would need drawings for them.
- **Building the firmware images** (7.13 and 7.14, {h:=7.13-7.14} hours) can be done for you on the server.

### The waits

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

1. **The control board.** PCBWay has built the first one and finishes the rest after our OK. It was due to ship about 8 January. That will be later now, and there is no new date yet. ⚠️ <!-- src: pcb 3211, PCB-40, 2 Jan 2027 -->
2. **A released pack image** of the firmware. There is none yet. The images marked "bench only" never drive the contactor in the pack. ⚠️
3. **That image flashed, read back and compared,** on the bench, with no cells near (section 7).

The eight vendor cables are the fourth unknown: they aren't ordered yet, so they have no date. The board's tests need five of them (C02, C04, C05, C07 and C08).

### The sittings

{sittings}

Every sitting ends in a state you can leave alone overnight. From the middle of H on, that means covered, labelled and out of reach: the module is live and has no switch.

**The earliest finish.** Everything up to J can be done before the control board arrives. After it, about {h:I+K+L+M} hours are left. At 4 hours an evening that is about {e:I+K+L+M} evenings from the day the board and its cables are here. ⚠️ It assumes that nothing fails and nothing is missing.

### What you can do now, to the end of December

In this order. None of it needs a parcel that hasn't come.

1. Read sections 2 and the emergency page. ({h:=2} h)
2. Go through the tool list in 3.2 and mark each tool "have it", "borrow" or "buy". One of them blocks a whole sitting: the Powerpole crimper, unless a shop makes C13 and C14.
3. Set up the work area (3.7).
4. Check, order and mark the cells (section 5), then store them again. ({h:C} h)
5. Count what is already here: cells, inverter, shunt (4.2).
6. With a bench supply: the inverter alone (8.3, 8.4) and the shunt (8.8).
7. Look at the plug on the shunt's own cable and note how many ways it has, 8 or 10 (6.23).
8. Open the fuse parcel from Fisheries Supply if it has come (4.5). The pack can't be finished without its three fuses.
9. When DigiKey's parcel is here: trial crimps with pull tests (6.1 to 6.5), the same week. Every later cable depends on them, and a failed Powerpole sample (6.5) means waiting days for other wire or a cable shop.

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
