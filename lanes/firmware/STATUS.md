Current task: NVS calibration store (plan phase 8): pure part done (st_cal), next the NVS glue and the bring-up console commands
Blockers: none
Next step: cal_nvs.c (namespace "cal"), bring-up "cal set/clear/show", apply shunt offset/gain/sign and 3V3 in the HAL; then a fresh review
Last result: st_cal: 6 bench values (shunt offset, gain, sign; IMD r0; TH1301 offset; 3V3), versioned blob with CRC, ranges; anything torn or foreign loads as uncalibrated; test_cal 23/0
