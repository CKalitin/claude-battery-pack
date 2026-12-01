# BMS connector move (Chris on PCB-15, locked 2026-12-01)

Positions (pack x, -y edge, all Mini-Fit Jr): J205 LED 97.4...108.1 (dx +84.75 mm), J204 coil 87.6...94.1 (+3.35), J203 power 69.4...84.3 (-23.5). J201, J202, J206, J207, J208, H201-H204 unchanged.

Work plan (board md5 066c80a9 is the base; copies only until the gates pass):
1. F201 and F202 turned 180 deg: pin 1 (unfused, from J203) is at the RIGHT end today (x 105); after the move J203 is on the left, so B+ board copper would be about 35-40 mm against the 22 mm left by W3 (ordered 156 + board <= 178). Turned, it is about 17 mm. Their +BATT / LOAD_P ends move to the right (D301, D902 at x 91-98.5 stay near).
2. R911 (10R 5W, body 26 x 9.5) to the free block x 28...60, y 13.5...34 (from the top edge), centre about (43, 26): 20 mm from Q902 and clear of the ESP32 (x 2...22) by about 8 mm. The empty middle (x -43...2) proposed first would put 70-110 mm of precharge copper on the board; not used.
3. eFuse group (U1201, U1202, D1201, C1201-C1205, R1201, R1203, R1204): either stays at x -14...3 with a long LED_5V_SW run, or goes to R911's old slot x 58...68, y 44...62 (10 x 18 mm, about 167 mm2 needed). Second choice first: shorter 2.8 A copper, next to the buck.
4. Rip and re-route the right part; widths for 2.8 A LED, 5.5 A coil and B+ as in the rules; then DRC, clearance (meas_zones.py), W3 measurement, net comparison, gates, fresh independent review, fab files.
Not started: routing. Risks to check: H202 screw head at (105, 38) vs J205 body (y >= 42.7), creepage at the LOAD_P/B+ nodes, heat of R911 beside parts.
