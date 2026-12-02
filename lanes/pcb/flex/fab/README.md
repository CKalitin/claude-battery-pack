Flex fab package (2026-12-01, flex.kicad_pcb md5 in lanes/pcb/STATUS.md). 2 layers, 35 um copper, rolled-annealed preferred, 25 um PI base, 25+25 coverlay both sides, black print. User.1 = FR4 stiffener 0.2 mm (rings), User.2 = PI stiffener, User.3 = bend lines. **Narrowest copper 0.10 mm: five fuse necks (NK1-NK5) over the ring stiffeners: they must print 0.08-0.12 mm; do not widen or compensate them. Coverlay stays over the necks.** Fit TH1-TH5 only; F1-F5 not fitted (Chris 2026-12-01: "baseline no chip fuses and only the flex pcb as a fuse"). Form over a 14 mm rod (R 7) at both bends. Screws M3 x 5, no threadlocker. No flex goes on the pack until necks of the same batch have been opened on the bench. If they fail: cut the thin copper line (marked CUT), check the tap reads open, then solder F1-F5. Nothing tested on a real part.


**Colour (Chris, 2026-12-01): "I want all PCBs black, and flex can be usual orange flex colour."** BMS and LED: black solder mask, white silk, on every quote and order. Flex: the usual orange polyimide / yellow coverlay is fine. Read it back before any order.

**2026-12-01, tail 2 (flex.kicad_pcb md5 08095e83):** the flex in this folder is now the tail 2 board (fan box y −40..40, 106° corners, box 454.5 × 110.7 mm, area 6055 mm²), identical to the independently reviewed `fan-study/flex2.kicad_pcb` (outline and 7218 tracks; CPL unchanged). Earlier uploads and cart items are the old, 5.9 mm short flex: do not order them.
- Stiffeners: PI on the B.Cu side (face opposite the contacts) at J201 so the finished tip is **0.30 ± 0.05 mm** total; FR4 0.2 mm on the rings (User.1). ⚠️ PI thickness to be confirmed by the fab against that total.
- On assembly: bus_A's −x end deburred, 0.06 mm polyimide tape over it (`../hand/README.md`); 2.6 mm slack kept; the rear-plate strip is main-battery's MB-16.
- Nothing is ordered without Chris's OK. The neck width 0.08...0.12 mm is wider than the time target allows (≤ 0.108 mm for 100 ms at 3.3 V).

**NextPCB, tail 2 flex, 5 bare (2026-12-01, cart P-E115379ASA5, not ordered):** 207.71, DHL estimate 25.45, 7-day build (233.16 is a sum, not shown). Read back: 454.5 x 110.6 (they parse 110.6), yellow coverlay both sides, black print (no orange option), RA, 1 oz, ENIG 1 u", FR4 and PI stiffeners 0.2 each "Required (auto-confirms after 7 days)", E-test. ⚠️ Whether PI 0.2 gives the 0.30 tip is only asked in the note, not confirmed. Old flex P-E115379ASA3 (165.29) stays: do not order.

NextPCB mail 2026-12-01 22:01 UTC: "verified your files" for P-E115379ASA5; it does not mention the 0.30 mm tip, the PI thickness or the 0.08...0.12 mm necks, so those stay unconfirmed. Not paid.

**2026-12-02, tail 3 live (flex.kicad_pcb md5 4e3b16ca):** Docan cells with 20 mm studs (Chris, MB-5 "Yes grow."): cell module 5.5 mm lower, so the straight riser is 5.5 mm longer (bend 1 end 28.08 → bend 2 start 142.88 = 114.8 mm). Nothing else changed: same tracks except the riser lanes, CPL identical, box **460.0 × 110.7 mm**, DRC 0 / 0, gates OK. main-battery's full run with it is clean (tag v17-docan-clean). The cart item P-E115379ASA5 is tail 2 (5.5 mm short): don't pay it.

**NextPCB, tail 3 flex x5 (2026-12-02, cart P-E115379ASA8, no order):** 201.81 + DHL 25.45, 7-day build; read back 460 x 110.7, yellow coverlay, RA, stiffeners and special request stored. ASA5 (tail 2) is superseded.

NextPCB mail 2026-12-02 10:04 UTC: files for P-E115379ASA8 (tail 3) verified, payable. Not paid; tip and neck widths still not confirmed by them.
