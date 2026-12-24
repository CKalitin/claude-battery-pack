# Independent gap measurement, final CAD (read-only)
Measure, from the exported STLs, the smallest worst-case gap of every pair class below. You did not draw these parts. Do not read cad/worst_gaps17.py, any clearance output or earlier gap table until your own numbers are written down; then compare and explain every difference over 0.2 mm.

STLs: /home/claude/agents/main-battery/cad/out_tower17/stl (use only after ~/renders/full_run.log shows the export finished; note their time).
Axes: +x front, +y converter side, z up, mm.

Classes and floors (worst case, tolerances and play of slotted or clearance holes taken against you):
1. pack + to pack − bare metal: 7 mm. 2. pack copper to chassis metal: 3 mm. 3. across the main fuse (5191): 2 mm. 4. across each 2151 fuse. 5. mains to low voltage and to chassis.
Changed parts to look at hardest: in-bar, Z-strap, strap foot, G10 key (a stop: say whether it really limits the movement), series bars with slots, lid earth stud at (123, 39) with four rings, C02's B+ ring with a bare barrel (ring_pos_bplus: treat the barrel as bare metal, ignore the Kapton).
State the tolerance and play you used for each part and where it comes from (SendCutSend cut tolerance, hole or slot minus stud, bends).
Give the two entries earlier described only as "over 2" as numbers: find them after your own table is done.
Controls: move one part 1 mm toward another in memory and show your number changes by 1 mm; one pair with a gap you can work out by hand.
Report: table of class, pair, nominal, worst case, floor, pass or fail, position; then what you could not measure. Write it to docs/reviews/worst-gaps-2026-12-24.md. Change nothing else, commit nothing.
