Current task: NVS calibration store (plan phase 8): pure part done (st_cal), next the NVS glue and the bring-up console commands
Blockers: none
Next step: imd_r0 waits for the bench IMD ratio; idle timer when FW-4 is answered; meanwhile HTTP auth for state-changing endpoints (phase 8)
Last result: rail review folded: calibration can only make ESP NTC readings hotter (rail below 3300 mV refused by cal and ignored by pc_temp; worst case was 60 °C read as 56.5 °C), open-wire note fixed (caught by the -40 °C check, ADC ceiling ⚠️); box air passed review; test_temp 19/0, cal 28/0, core 199/0, 3 builds pass
