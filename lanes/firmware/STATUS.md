Current task: NVS calibration store (plan phase 8): pure part done (st_cal), next the NVS glue and the bring-up console commands
Blockers: none
Next step: fresh review of the calibration store; then apply rail_3v3 and ntc_off (pc_temp), imd_r0 to the IMD check
Last result: calibration store wired: cal_nvs.c (namespace "cal", never erases NVS), bring-up "cal show / name=int / name=clear" (saves only if the NVS write succeeds), shunt correction applied to the core current, "shunt" prints raw and calibrated; 3 builds pass
