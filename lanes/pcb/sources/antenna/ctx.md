## Your words
- "The antenna is a big physical part. It makes the design look ugly … I'm fine with putting something through the back grill, through one of the holes, but making something massive, I'm not okay with."

## Why Wi-Fi needs an opening at all
- The box is all aluminium, and Wi-Fi's wave is 125 mm long. The Ø4.8 grill holes let air through but block about 25 dB of Wi-Fi (99.7 %), so an antenna just put inside works only in the same room (B).
- A slot behaves differently. One about half a wavelength long (59 mm) lets the wave through almost as if it were open. That's option D: join 8 grid holes in one row into a 59 × 4.8 mm slot, with a small flat antenna inside behind it.
- The front charge-bar slot can't be used for this: the LED board sits right behind it.

## The options to scale
![Side views, all to the same scale](antenna_sizes.png)
![Today: the whip on the rear plate, folded up](rear_now.jpg)

| | Outside the plate | Range ⚠️ | Parts | Cost (CAD) |
|---|---|---|---|---|
| Now (whip, folded) | 34 mm out, 51 mm up | rooms away | socket, 2 nylon washers, whip | 22 |
| D slot | nothing; one 59 mm slot in the grid | about 3–10 dB below today: probably the next room ⚠️, test | flat antenna with its own cable, spacer | ≈ 5–10 ⚠️ part picked after your answer |
| **A stub** | 32 mm out, 12 mm tall | close to today if the plate helps it ⚠️ | socket, washers, stub | 33 |
| B inside | nothing | same room only ⚠️ | flat antenna, spacer | ≈ 5–10 |
| C wire | ≈ 31 mm thin wire | unknown | the cable alone | ≈ 10 |

## What each one is
- **D:** the antenna runs across the slot, centred on it, about 10 mm behind the plate on a plastic spacer. The spacer also keeps it off the case: the antenna's ground is the pack negative, and the case must stay isolated from it. D removes the socket and nylon washers, the one place where the pack negative reaches the outside of the case.
- **A:** Abracon PRO-EX-348, Ø12 × 28 mm, 3.3 dBi, RP-SMA plug: it screws onto today's socket. It's a quarter-wave antenna, and Abracon measured it on an aluminium plate, which acts as its other half. Here the socket is insulated from the plate by the nylon washers, so the plate only couples through them (about 8 pF). That should help, but it's not proven.
- **B:** the same flat antenna and spacer as D, behind the plain grill.
- **C:** strip about 31 mm of the cable's end to a bare wire, sleeve it, and push it out through one grill hole. Without a metal sheet as its other half, the cable's shield inside the box becomes that half, so its range can't be predicted. No bought antenna is thin enough for a Ø4.8 hole.
- **Keep today's whip folded flat:** free, but it's still 83 mm lying along the plate.

## Where an antenna could go inside (main-battery measured the model, 19 Dec)
- D needs about 25 mm of free depth behind the plate, with about 10 mm of space to any metal around the antenna. Nowhere has that.
- The best spot is just under the lid (y −7.5, z 322.5): 28.5 mm deep with only plastic behind it, but the lid's metal is 7.7 mm above.
- The next best is above the cell tops: 27.5 mm deep, but the cell terminals and busbars are 2–10 mm away.
- Everywhere else, the plate is less than 17 mm from the cells, end plates or shunt bar. The fan's area is all grill.
- So D still works only squeezed under the lid, and how far it reaches there can't be predicted. B fails for the same reason.

## Your requests on this card (19 Dec)
- "Show me a render of option D": flat views of the plate posted above.
- "it isn't centered. That's ugly … I need to know what's on the other side of it. I need some more CAD": the slot is now on the centre line. main-battery is building D in the full pack model: a rear view, a section through the slot, and a view from inside. Coming to this thread in about 1 hour.
- What D now involves: the only antenna that fits under the lid is a tiny flexible one (Abracon AANI-FB-0154-1, 15.5 × 6.5 mm), on a plastic spacer, with an extension cable and one extra connector joint. Its range near the lid's metal is untested.

## D can't be built from stocked parts (found 19 Dec, while modelling the mount)
- The tiny antenna is stocked only with a 93.5 mm cable. Its board connector is 195 mm away along the route.
- Its 150 and 200 mm versions aren't stocked; other lengths mean emailing Abracon for a custom part.
- Joining two of these small cables needs an in-line jack-to-plug piece. None is stocked: every cable of this kind is plug-to-plug, and the only jacks are on bulky adapters (Ø8 × 20 mm) that add two more joints.
- So D needs a custom part or an extra adapter board.
- Your question: "Do the others come with their own wire that's longer?" Yes, in effect. A keeps today's separate 300 mm cable from the board to the socket, and any screw-on antenna fits it. C's wire is the end of a cable stocked in any length. D's antenna has its short cable built in.
- Rescues checked: moving the board's antenna connector (the board is already being built, ships about 8 Jan) or turning the board round (every connector and harness moves) both fail.

## The plate isn't cut yet
- The SendCutSend order is unpaid and waits on MB-49 (your cell-stud measurement, about 21 Dec). main-battery changes the rear plate in the same rebuild at no cost.

## After you pick
- **A:** one part changes on the parts list (the stub replaces the whip); nothing else.
- **D:** main-battery cuts the slot under the lid and drops the socket hole; I pick the flat antenna and the spacer, and write a range test. If the test fails, drill one grid hole out to Ø8.3 at home and fit A.
- **B or C:** as D, without the slot.
- Whichever you pick: test Wi-Fi range from the rooms you'll use before closing the lid for good.
- Your question: "Could we do wire through one grill hole and then like tape it up to the side?" Through one hole, yes (C). Taped flat, no: within about 1 mm of the metal plate the wire's signal is cancelled by its own reflection, so it barely radiates ⚠️ estimate. A wire bent out 7–10 mm and then along the plate on a plastic standoff (an inverted L) would work, but its range is unknown until measured.
