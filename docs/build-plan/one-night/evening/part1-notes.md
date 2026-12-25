# Part 1 notes: cut parts for the one-evening build (24 Dec 2026, Vancouver)
Answer: NO change. Scripts here: reach.py, holes.py, access2.py (stops after the 5191 lines: networkx missing), drop2.py. STLs: cad/out_tower17/stl (25 Dec 03:11 UTC).
Method: wire and test deck 1, bay, deck 2 as one unit in prep; build module on open bench; land unit on it on the BENCH; side key on the 4 deck-1 screws; lower everything into the shell once; rear plate, LED, front plate after.
- Deck-1 screws, side lane outwards 70 mm, 10 wide: nothing over 3 of them up to z 262; (151.9,-48) has bay plate at 246.6, screw head top 223.8, so 22.8 free. Vertical driver blocked on 2 (shunt, bay+contactor), 4.0 mm from deck 2 on a third.
- Bay screw (86,-25) is under J3's plug; deck 2/inverter 3.5 from its axis. J3 (and J2) plugged after landing.
- Node A: hole r 4.3, bolt r 4.0. Bay holes 4.4 on M4 (bay17.py). Bay screws loose while landing = same float as today's step 5.
- Nut columns node A, M10: only leads near. 5191 plan box vs deck 2: boxes come within 3 mm, no part over it seen; today's step 8 -> 9 order is the reverse, so sweep it.
- Drop into shell, plates parked: rigid least gap 1.5 (deck 1, charger past pe_nut_BR), side pads 0.25 (they are the stops). C12 (w_p2) sits under the -y lip: tie it inwards. C15 excluded: hold it up in front of deck 2. Straight drop only, no tilt.
- LED/diffuser after: 0.5 diffuser to body A, 2.5 LED header to C04.
- Minutes (estimate-independent.csv, likely, builder): 11.7 16, 11.8 3, 11.11 20, 11.12 13, 11.16 8, 11.17 11, 11.18 26, 11.19 17, 11.20 about 18 of 23 = 132; less about 10 extra = about 120. Helper 11.22 22.
