/* NTC conversions for the safety core: everything in 0.1 °C (dC), PC_T_BAD for an open or shorted sensor.
 * Source: lanes/pcb/bms/design/parts/ntc.md §4, §4a, §5 (pcb, 2026-12-03): 10 kΩ / B 3435 K NTCs;
 * ESP32 channels = 33 kΩ from 3V3, NTC to GND, 10 kΩ series after the node (no error);
 * BQ TS pins = internal 18 kΩ model with 1 kΩ in series, so the BQ reads cold (22.6 °C at 25 °C, 50.9 °C at 60 °C): removed here. */
#ifndef PC_TEMP_H
#define PC_TEMP_H
#ifndef PC_T_BAD
#define PC_T_BAD (-32768)
#endif
int pc_dc_from_bq_dk(int dk);      /* BQ temperature register (0.1 K) -> true cell temperature, 1 kΩ removed */
int pc_dc_from_esp_mv(int mv);     /* calibrated ESP32 ADC mV on a 33 k divider -> temperature, 3V3 taken as 3300 mV */
int pc_dc_from_esp_mv_rail(int mv, int rail_mv);   /* the same with the measured 3V3 (cal rail_3v3); a rail below 3300 or above 3465 mV is taken as 3300, so a bad cal can only read hotter */
#endif
