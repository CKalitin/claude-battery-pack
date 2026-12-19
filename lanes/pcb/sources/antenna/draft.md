ISSUE: The Wi-Fi antenna sticking out of the rear plate (TE Linx ANT-2.4-LCW-RPS, 83 mm × Ø9.4) looks too big. The antenna has to be outside the aluminium box for Wi-Fi to reach other rooms, but it can be much shorter. Pick one before main-battery changes the CAD and the parts list.

QUESTION: Which Wi-Fi antenna should the pack have?
A: Stubby antenna, 28 mm, on the same socket. Abracon PRO-EX-348, Ø12 × 28 mm, 3.3 dBi, CAD 17.43, 2,259 in stock. Swap one part: the plate, board and cable don't change. Range: like today, still to be tested in the real box.
B: No antenna outside. A flat antenna inside, behind the grill. Nothing sticks out, and the socket, nylon washers and Ø8.3 hole go. But the grill blocks about 26 dB (99.7 % of the signal), so Wi-Fi works only near the pack, in the same room.
C: A bare wire through one grill hole. Strip about 31 mm of the antenna cable's end to a thin wire, sleeve it, and push it out through a Ø4.8 grill hole. It's about 1.5 mm thick and 31 mm long, and the socket and washers go. Hand-made and untuned: range is unknown until tested. No bought antenna is thin enough for a Ø4.8 hole.
RECOMMEND A
WHY: It's a third of today's length and changes nothing else. B loses Wi-Fi beyond the room, and C is a hand-made antenna whose range nobody can predict.

CONTEXT:
## Why the antenna is outside at all
- The box is all aluminium. The Ø4.8 grill holes let air through but not Wi-Fi: the wave is 125 mm long, much bigger than the holes. main-battery estimated the grill blocks about 26 dB (MB-34, 4 Dec).
- The ESP32's own tiny antenna only works with open space around it. Inside the box it's behind that same grill (option B).
- A basic 2.4 GHz antenna is about 31 mm (a quarter wave). The ESP32's on-board one is folded up small and uses its circuit board as the other half. Today's 83 mm whip is a half-wave antenna in a plastic sleeve, with a hinge.
## The sizes
![All four options side by side, to scale](antenna_sizes.png)
![Today: the hinged whip on the rear plate, folded upright](rear_now.jpg)
| | Sticks out | Parts outside | Range | Cost (CAD) |
|---|---|---|---|---|
| Now (LCW whip) | 83 mm | socket + whip | rooms away (2.8 dBi) | 6.03 |
| A stubby | 28 mm | socket + stub | expected similar (3.3 dBi); ⚠️ test | 17.43 |
| B inside | 0 | none | same room only | ≈ 5 ⚠️ part not picked |
| C wire | ≈ 31 mm | thin wire | unknown | ≈ 0 (the cable you already buy) |
## What changes after you pick
- A: swap one part on the parts list. main-battery updates the model.
- B: main-battery drops the socket and hole (or plugs it if the rear plate is already cut); I pick the inside antenna and its spot.
- C: main-battery drops the socket; I write the stripping and sleeving steps and a range test. The sleeve matters: the cable's outer conductor is the pack negative and must not touch the case.
- Whichever you pick: test Wi-Fi range with the real box before closing the lid for good.

EXTRA:
- Why not delete (Chris's rule, 19 Dec): B is the delete-first option. It's not the pick because Wi-Fi beyond the room is lost.
- Other parts checked (DigiKey CA, 19 Dec): Taoglas GW.26.0151 (Ø7.9 × 30 mm, but 49 % efficient and needs a ground plane); TE ANT-2.4-WRT-MON-UFL (27 mm dome, needs a Ø10.8 hole in solid plate, so a rear-plate change); TE ANT-2.4-PW-QW-UFL thin whip (105 mm long, needs a ¼ in hole: fails both goals).
- ⚠️ A: Abracon doesn't say whether the stub needs a ground plane. The socket is insulated from the plate (nylon washers keep the pack negative off the case), so the plate may not help it. Hence the range test.
- ⚠️ Check that the PRO-EX-348 is RP-SMA with the same gender as today's whip before ordering.
- Sources: Linx LCW product brief (83.1 × 9.4 mm, 2.8 dBi); Abracon PRO-EX-348 datasheet; MB-34 for the 26 dB grill figure.
