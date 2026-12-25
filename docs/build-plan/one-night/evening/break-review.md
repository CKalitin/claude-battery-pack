**Verdict: the order can work, but not as written: no BLOCKER, 11 MAJOR, all fixed by text, reordering, one bought extension and 16 stud caps. Cut part change: none.**

Independent review, 24 Dec 2026. Positions in mm, model axes, from `cad/out_tower17/stl`. "11.4" etc. = build-plan step. Nothing has been built. MAJOR = settle before the evening; none of it holds up the SendCutSend order.

## MAJOR

**1. E5: once the ribbons are out, the unit can't be lifted again as one piece.** With both plates home, only 19.5 mm (front) and 9.8 mm (rear) stay open beside deck 1 (deck x ±156, plate faces 175.5 and −165.8), too narrow for a hand. A fault below then means parking the plates again or taking the unit apart from above, over live bars.
*Fix:* leave both ribbons in, ends taped outside the walls, until the last gate before the lid. Draw them out then.

**2. E5: part 2 doesn't say where the ribbons go, and "rear" and "front" suggest the ends, where they get trapped.** Under deck 1 (z 215.3) there are 1.3 mm over the cell studs (214.0), and the raised bar ends pass through the deck. A crosswise 25 mm ribbon is trapped at every place I tried rearward of x −84 or forward of x 85.
*Fix:* ribbons at most 25 mm wide, non-conductive, no hem or knot, crosswise at **x −84 to −59** and **x 60 to 85** (13 mm free height). The calculated centre of mass is x 0, so they share the load evenly. On the strip side the rear one runs inside C12, which reaches y −82.5 there. The mass sits about 46 mm above the ribbons, so it can roll: rehearse.

**3. E5: the rehearsal misses the tight parts.** Part 2 rehearses on the "dead stack", without bars. The tight fits are all on the pack bars:
- − raised end to the deck window: 0.6 mm at the rear
- M8 bolt in the shunt hole: 0.3 mm all round
- + bolt head to the bay plate's stop: 1.1 mm (`bay17.py` line 44)

If a bar is off, the unit doesn't seat, over 13 V.
*Fix:* two rehearsals, because no bar may be in the shell in prep. (a) On the open bench, do 10.6 with the **whole unit** instead of deck 1 with the bay, both pack bars loose, then mark the bars. (b) In the **empty** shell, lower the unit on its ribbons until deck 1 is below the lip, then lift it out. So P3 comes before P1.

**4. E5: "wraps on both raised ends" is wrong for the − end.** The shunt lands on that face (bar top and shunt underside both z 253.0). A wrap left there is clamped into the main − joint and can't be reached. The + wrap has only 2.0 to 3.5 mm to the deck window, so the cardboard allowed in 10.8 can catch.
*Fix:* − wrap off just before lowering, Kapton stays on the bolt head and the side faces. + end: Kapton only, with a pull tab, on until E9.

**5. E5 and E11: the fan has no place on deck 2's rear wing.** In the old order that wing was empty. Now it holds the relay (top z 306), C11 (to 323), C13 (to 307) and C14 (to 321). The 110 mm lead ends in a plug under the board; a pull there can't be repaired in place.
*Fix:* tape the fan upright in its **final** position behind deck 2 (2.3 mm to the deck, 0.8 mm to the bay plate, 1.8 mm to C12). It goes down with the unit, and the rear plate slides up to it.

**6. E7: three of the five loose bay screws lie under leads.** (−55, −72) is under C13 and C14, (40, −72) under C04 and C11, (90, −73) under C04. The other two have 3.1 and 3.2 mm from axis to the nearest part, less than a 1/4 inch bit shank needs (3.2 to 3.7).
*Fix:* **delete the step.** Tighten all five on the bench. The whole unit still floats on deck 1's screw holes (Ø4.3 on M4) until E6. Try it in the rehearsal. Put E6 after the M8 bolt is through the shunt.

**7. E9 and E7: the torque wrench needs an extension that isn't in the tool table.** The M10 nut seats at z 255.5. The board's edge is 14.6 mm from its axis and J5's header reaches z 337, so the wrench head must sit above about 340: some 85 mm over the seat. In the old order this nut came before deck 2. A 17 mm deep socket alone is probably shorter (length not published). 11.9 mentions an extension; `03-tools.md` 3.1 doesn't list one.
*Fix:* buy a 3/8 inch extension, 75 mm or longer, and tape it. Cover the board's edge: a 23.5 mm socket passes it by 2.9 mm. It serves node A too.

**8. E5: C15 ties the lid to the unit during the lift.** Both people already hold two ribbon ends each. Nobody is left for the lid, and the lead's other end can't be reached in the pack.
*Fix:* don't put the inlet in the lid in prep. Tape it to the unit, hang it over the wall after landing, fit it as in 12.13. Part 2 puts that at about 25 min.

**9. Before mains: one 10 A test isn't enough.** Part 2 says earth pin to shell "covers the only new joint". It doesn't:
- All four lid rings sit under one nut (12.14). Adding the chassis ring reopens the outlet's and the charger's joints too.
- Both plates move 32.55 mm that evening with their earth leads on. Body A is earthed only through the rear plate (12.9).

*Fix:* make the four-ring stack once, in the evening. Then measure at 10 A for 60 s: inlet pin, outlet earth, charger case, body A and body B, each to the front stud. Repeat after 24 h, before wall power (12.19).

**10. After E5: C04 must be measured again.** If C04's black wire is pinched against pack − or the case, the contactor closes and neither board nor button can open it (11.20). Part 2 moves this reading to prep, but lowering the unit is what can pinch it: C04 runs down the strip-side wall.
*Fix:* after E14, pull J4, measure pin 2 to pack − and to the case (both open), plug it back. About 2 min.

**11. P1 to E3, cells waiting in the shell (condition added 24 Dec): it can be done, but not with what is listed.** The conditions: every terminal insulated the whole time, shell marked, voltages written down before and on the evening, bars kept elsewhere.
- *What exists:* four spare films, 130 × 195. Two overlapped cover the 291 mm stack. They only lie on the stud tops and cover all or half at once. No stud caps found in the plan, tool list or bill of materials I searched.
- *What stays bare:* the stud and its disc (about 18 mm across). The film under the bars has 24 mm holes, so it doesn't cover them.
- *Room:* enough. Walls are 48.6 mm from every stud axis, studs 36.6 mm apart, so a cap comes off by hand.
- *One bar at a time:* works. A series bar needs four caps off, a pack bar two; all others stay on.

*Fix:* 16 soft push-on caps for M6 studs, 20 mm long inside, plus two films over them, taped down at the edges, plus a sign on the shell. Take caps off only for the bar in hand. Read voltages as in 10.7, one cell's two caps off at a time, on the day the stack goes in and again on the evening. **Count 16 caps back before E5:** deck 1 has 1.3 mm over the studs, so a forgotten cap keeps the unit from seating. Don't use Kapton on the discs instead: its glue would sit on the contact face.

## MINOR

- **E1 to E3, dropped washer:** neighbouring bars are 11.6 mm apart and an M6 washer is 12.0 wide, so it can bridge two bars, up to 6.4 V with no fuse. Keep the neighbouring bar covered while washers go on.
- **E1 to E3, dropped nut:** it falls into the 20 mm slot between cells and wall, onto a rod or the painted floor. One contact there is no short. Part 2 fills the slots, but `order.md` has no step to put the filler in or take it out, and it isn't in the tool list. Add both, **out before E5**. Add a magnet on a stick; check first that the nuts are magnetic.
- **Wall lining:** deck 1 has 3.7 mm to the wall lip (y 82.7), less at the earth parts. Kapton only on the lip while the unit goes down, no cardboard.
- **C12** reaches y −82.7, exactly the lip. Tie it inwards on the bench. `order.md` doesn't say so.
- **E6, starting the screw:** under the bay plate at (151.9, −48) there are 22.8 mm above the seated head. An 18 mm short leg fits only after about 6 mm of finger turning. Cut the **short** leg to about 12 mm as well.
- **E6, torque:** 1.2 N·m on a 36 mm leg is 33 N at the end. An L-key can't show it, and I think it matters little: the screws hold 4.4 kg on G10, and 1.2 is our own estimate. Tight by hand, then check with a paper strip under each corner.
- **E4, flex:** 10.10 measures only at the pads beside the screws. The tail is then moved three times and never measured before J1. Read all five lines at the tail's end once before J1 goes in.
- **E9** lists `bs5191*`, which includes the 250 A fuse. Write "without fuse": it belongs in E16, after gate 12.1.
- **E12 against the timetable:** part 2 fits the chassis wire before the rear plate, `order.md` after it. `order.md` is right.
- **E4's row** carries a stray copy of E3's text.
- **"A 36 mm driver fits upright over every nut"** isn't true at bar height: two nuts have 15.0 and 13.8 mm from axis to a raised bar end (z 253). It works if the handle starts above z 268. Check the real tool chain.
- **E14:** the short front earth lead is now shaped by hand beside C15 and deck 2. Do it before C15 is tied.

## Undoing it

| Found | Way back | Safe meanwhile? |
|---|---|---|
| Wrong bar or bad tap, before E5 | that bar off, last one first | yes, covered; 13 V unfused once bar B is on |
| Unit doesn't seat, E5 | straight up on the ribbons | yes, if the + cap is still on |
| M8 bolt turns with its nut, E7 | hold the thread end with pliers, else unit up | yes, + still capped |
| M10 bolt turns, E9 | the same, but + is bare: cap it first | only with the cap on |
| Bad flex or cell nut, after E14 | fuse, strap and J1 out, joints and deck screws undone, plates parked, unit up (part 2 says 2.5 to 3 h) | yes with the fuse out; without ribbons it comes apart over live bars |

## Checked and found fine
- **What goes live:** at node A, only pack −: shunt, − rail, charger − and inverter −. At the M10, only the fuse block's base. With the fuse out and the contactor open I found no load and no closed path to the shell.
- **Decks and bay plate are G10,** so a stud touching deck 1 is no short. The steel charger screws under it are about 13 mm from the nearest stud.
- **Mass of the unit:** 4.4 kg from volumes and makers' weights, without most small parts. Part 2's 4.6 kg holds. The unjoined stack comes to about 18 kg, under the 22 kg stated.
- **Room at the 16 nuts:** 48.6 mm from axis to wall. The flex passes over one nut only after its tail is laid down.
- **Stack lift and hold-downs:** as in today's 11.2, with less voltage.
- **Cut parts:** I looked for a change to deck 1, deck 2, the bay plate, the pack bars, the bodies and the plates. None is needed. A wider − window would help finding 3, but `tower17.py` line 998 keeps that web for the rear standoff screw.

## Not checked
Straight-line sweeps (someone else runs them), real tool sizes, how the ribbons slide, wire stiffness, C01's length (as built), whether the cell nuts are magnetic, SendCutSend's live rules. Hand room is judged from gaps, not tried.

## What main-battery did with it (24 Dec 2026, after the review)
- All findings taken. **3:** the rewrite is overtaken: ops allows both pack bars to stay on, torqued and covered, after a rehearsal on the capped stack in the shell. Its conditions: series bars kept elsewhere, no fuse and no in-bar, cells and pack + to pack - measured first on the evening, both bars' torque checked again.
- **7:** the extension goes on the click wrench only. "No extension bars" in the tool chapter is from the torque screwdriver's manual.
- **11:** nothing to buy. The cells came with a soft black cap over every stud and disc (seen on all of them in the 21 Dec photos, still on in one of 23 Dec). Keep all 16. ⚠️ Their size was judged from a photo, not measured.
