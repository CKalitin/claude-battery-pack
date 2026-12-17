Current task: NVS calibration store (plan phase 8): pure part done (st_cal), next the NVS glue and the bring-up console commands
Blockers: none
Next step: apply rail_3v3 and ntc_off (pc_temp), imd_r0 to the IMD check; then the idle timer when FW-4 is answered
Last result: calibration review 1 folded: one shunt-sign source (Kconfig; cal field dropped, blob v2), shunt gain ±3 % and offset ±300 mA so limits can't be hidden, a rejected blob warns at boot and shows in /status cal.rejected, saturation safe to negate, cal show quick; test_cal 28/0, selftest 184/0, bringup 94/0, 3 builds pass
