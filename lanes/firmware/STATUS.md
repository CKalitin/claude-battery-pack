Current task: NVS calibration store (plan phase 8): pure part done (st_cal), next the NVS glue and the bring-up console commands
Blockers: none
Next step: cal_nvs.c (namespace "cal") and the console handlers in bringup.c; apply cal_shunt_ma in main.c core_tick; builds; fresh review
Last result: st_cal: shunt correction (offset, gain, sign, 64-bit, saturating), short names; bring-up parser "cal show | cal name=int | cal name=clear"; test_cal 28/0, test_bringup 94/0
