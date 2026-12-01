# BMS connector move (Chris on PCB-15, locked 2026-12-01)

Positions (pack x, -y edge, all Mini-Fit Jr): J205 LED 97.4...108.1 (dx +84.75 mm), J204 coil 87.6...94.1 (+3.35), J203 power 69.4...84.3 (-23.5). J201, J202, J206, J207, J208, H201-H204 unchanged.

Work plan (board md5 066c80a9 is the base; copies only until the gates pass):
1. F201 and F202 turned 180 deg: pin 1 (unfused, from J203) is at the RIGHT end today (x 105); after the move J203 is on the left, so B+ board copper would be about 35-40 mm against the 22 mm left by W3 (ordered 156 + board <= 178). Turned, it is about 17 mm. Their +BATT / LOAD_P ends move to the right (D301, D902 at x 91-98.5 stay near).
2. R911 (10R 5W, body 26 x 9.5) to the free block x 28...60, y 13.5...34 (from the top edge), centre about (43, 26): 20 mm from Q902 and clear of the ESP32 (x 2...22) by about 8 mm. The empty middle (x -43...2) proposed first would put 70-110 mm of precharge copper on the board; not used.
3. eFuse group (U1201, U1202, D1201, C1201-C1205, R1201, R1203, R1204): either stays at x -14...3 with a long LED_5V_SW run, or goes to R911's old slot x 58...68, y 44...62 (10 x 18 mm, about 167 mm2 needed). Second choice first: shorter 2.8 A copper, next to the buck.
4. Rip and re-route the right part; widths for 2.8 A LED, 5.5 A coil and B+ as in the rules; then DRC, clearance (meas_zones.py), W3 measurement, net comparison, gates, fresh independent review, fab files.
Not started: routing. Risks to check: H202 screw head at (105, 38) vs J205 body (y >= 42.7), creepage at the LOAD_P/B+ nodes, heat of R911 beside parts.

## Done on a copy, 2026-12-01 (gen/pass5/step1_place.py; not live)
- J203/J204/J205 at the locked positions; F201 turned 180 deg and 3.5 mm down, D902 9.9 mm up, F202 left as is (LOAD_P end already on the left); R911 vertical at (43.0, 27.0), pin 1 down (the only clear spots found, 1.08 mm to foreign copper); Q902, R910, C904 up 0.9 / 1.0 / 0.5 mm out of J203's courtyard.
- eFuse group stays; LED_5V_SW runs 3 mm on B.Cu along the bottom edge (about 110 mm, 14 mohm, 40 mV at 2.8 A) to J205 pin 1.
- B+ pour re-cut on F.Cu and In2: J203.2 to F201's near clip 20.4 mm straight (W3 limit 22 with 156 ordered).
- DRC 0 errors before routing; 13 open connections for the router (LOAD_P, Q902-D, GV14_X2, LED_DATA_5V, Pin_4, two stubs).

## Parked 2026-12-01: the locked order fails
main-battery's full run: J203 at 69.4...84.3 puts its plug and the B+ / LOAD+ / GND leads over the 2151 inverter fuse's lift-out prism (x 59.9...82.9, y -60.9...-33.1 to the lid); the earlier J205 70...81 fails the same way; the charger fuse prism is x 33.7...56.7. On the -y edge plugs and leads fit only at x >= 83 or x <= 33. Options asked in PCB-15: A J203 82.5...97.4, J205 97.6...108.3, J204 about 14.8...21.3; B J203 92.9...107.8, J205 82.2...92.9, J204 same; C unchanged. The placed copy (gen/pass5/step1_place.py) is for the failed order.


Option A measured 2026-12-01: J203 pin 2 at (89.96, 50.56) to F201 pin 1 (99.1, 27.5) as it stands: 24.8 mm straight (limit 32 with B+ ordered 146).

## Layout A placed on a copy (Chris 2026-12-01: "Decision: A"; gen/pass5/stepA_place.py)
J203 82.5...97.4 (dx -10.4), J205 97.6...108.3 (+84.95), J204 14.8...21.3 (-69.45; the old J205 slot); F201, F202, D902 unchanged; R911 vertical at (43.0, 27.0), pin 1 down; a 2 mm +BATT feed from J204 pin 1 to the In2 plane (4 vias, x 25.6...26.6); LED_5V_SW 3 mm on B.Cu along the bottom edge; B+ pour re-cut (about 27 mm of copper from J203.2 to F201.1, limit 32 with 146 ordered). DRC 0 errors before routing, 11 nets to the router (LOAD_P, Q902-D, GV14_X2, LED_DATA_5V, Pin_4).
