# Claude battery pack v17: studio renders of every view (16 Dec 2026)

What this is:
- Blender (Cycles) renders of the current model of the v17 pack, option D: 4S2P EVE LF105, 12.8 V, 210 Ah.
- 39 views, grouped by area: the outside, the inside, the current path, the cell module and the boards.
- The model is the one that passed every check on 16 Dec: no part overlaps another, every clearance meets its rule, and every part goes in top-down in the written order.
- Views 1, 2, 7 and 8 are rendered at 64 samples, the rest at 32 samples with denoising. All 39 were checked for streaks and speckle at reduced size, and two close-ups at full size: none found.
- In the current-path views (14–17) the cells are cut down to their poles, and the contactor, SB175 and relay housings are see-through. Views 15 and 17 are colour-coded, with the key below each image.

Not in the model yet:
- The two WAGO 221-412 lever connectors for the lid's AC joints. A fit search is running now.
- The box-air temperature probe (TEWA TT02) and its tie point.

## The outside: red shell, black end plates, fan and antenna at the rear

![1. Front three-quarter view](v17b_01_hero.png)

![2. Rear: fan grille and antenna](v17b_02_rear.png)

![3. Lid from above](v17c_lid.png)

![4. Rear plate: fan behind the grille, antenna](v17c_fan_rear.png)

![5. Underside at a corner](v17b_08_feet.png)

![6. Underside: rubber edge-trim feet on the legs](v17c_feet_bot.png)

## Inside: two decks over the cell module, wiring on top

![7. Lid off, from above](v17b_03_open.png)

![8. Shell off: decks, wiring and cell module](v17b_04_harness.png)

![9. From above, shell and lid off](v17b_05_top.png)

![10. Section through the pack](v17b_09_section.png)

![11. Deck 1 (charger) and deck 2 (inverter) on their posts](v17c_decks.png)

![12. Front harness](v17c_harness_front.png)

![13. Rear harness](v17c_harness_rear.png)

## The current path: cells to fuses, contactor, shunt and service connector

![14. High-current path, cells cut to their poles](v17b_11_current.png)

![15. High-current path, colour-coded](v17b_11_current_code.png)

![16. How the current reaches the charger and inverter, from the rear](v17b_12_conv.png)

![17. The same, colour-coded](v17b_12_conv_code.png)

![18. Power bay: fuse blocks, contactor, shunt](v17c_powerbay.png)

![19. Contactor and SB175 service connector](v17c_contactor_sb.png)

![20. MRBF main fuse](v17c_mrbf.png)

![21. Blue Sea 5191 fuse block](v17c_fuse5191.png)

![22. Shunt and node B (Klauke up-turned rings)](v17c_shunt.png)

![23. Charger relay](v17c_relay.png)

![24. Charger mounting on deck 1](v17c_charger_mount.png)

## The cell module: 8 cells clamped between end plates, busbars on top

![25. Cell module](v17b_06_module.png)

![26. Cell module exploded](v17b_07_exploded.png)

![27. Module corner: cell terminals and end plate](v17b_10_corner.png)

![28. Busbars](v17c_busbars.png)

![29. Busbar joint](v17c_bus_joint.png)

![30. End plate](v17c_endplate.png)

![31. Side bumper on the wall, the module's side stop](v17c_sidestop.png)

![32. Flex sense board on the busbars](v17c_flex.png)

![33. Flex sense tap](v17c_flex_tap.png)

![34. Flex tail bend up to the BMS](v17c_flex_bend.png)

## The boards: BMS on top, LED board behind the front plate

![35. BMS board from above](v17c_bms.png)

![36. BMS fuses F201 (5 A) and F202 (2 A)](v17c_bms_fuses.png)

![37. BMS connectors](v17c_bms_conn.png)

![38. LED board](v17c_led.png)

![39. LED board, back](v17c_led_back.png)
