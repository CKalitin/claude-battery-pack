/* pc_temp against pcb's tables (ntc.md §4, §4a). */
#include <stdio.h>
#include <stdlib.h>
#include "../core/pc_temp.h"
#include "../core/pack_core.h"
#include <math.h>
static int n, fails;
#define NEAR(what, got, want, tol) do { n++; if (abs((got) - (want)) > (tol)) { fails++; printf("FAIL %s: got %d want %d\n", what, got, want); } } while (0)
int main(void) {
    /* §4a: BQ reports -> true, dC */
    const int bq[][2] = {{-202, -200}, {2, 10}, {226, 250}, {396, 450}, {458, 530}, {509, 600}};
    for (int i = 0; i < 6; i++) NEAR("BQ 1 kΩ removed", pc_dc_from_bq_dk(bq[i][0] + 2732), bq[i][1], 3);
    /* §4: ESP32 33 k column, V -> T */
    const int esp[][2] = {{2320, -200}, {1930, -100}, {1540, 0}, {1460, 20}, {770, 250}, {420, 450}, {270, 600}};
    for (int i = 0; i < 7; i++) NEAR("ESP 33 k divider", pc_dc_from_esp_mv(esp[i][0]), esp[i][1], 8);   /* table is to 10 mV: <= 0.8 K */
    { int a = pc_dc_from_esp_mv(1000), b = pc_dc_from_esp_mv_rail(1000 * 3350 / 3300, 3350); n++; if (a - b > 2 || b - a > 2) { fails++; printf("FAIL rail: same NTC on a 3.35 V rail reads %d vs %d\n", b, a); } }
    n++; if (pc_dc_from_esp_mv_rail(1000, 3350) <= pc_dc_from_esp_mv(1000) || pc_dc_from_esp_mv_rail(1000, 3200) != pc_dc_from_esp_mv(1000)) { fails++; printf("FAIL rail: higher rail reads hotter; a rail below 3300 is ignored\n"); }
    { const int mv = 3350 * 9000 / (33000 + 9000), dflt = pc_dc_from_esp_mv(mv), low = pc_dc_from_esp_mv_rail(mv, 3135); n++; if (low != dflt) { fails++; printf("FAIL rail: a rail stored low (3135) reads exactly as uncalibrated, never colder (%d vs %d)\n", low, dflt); } }
    n++; if (pc_dc_from_esp_mv_rail(3100, 3350) != PC_T_BAD) { fails++; printf("FAIL rail: open wire at the ADC ceiling (3.1 V) on a 3350 rail reads BAD\n"); }
    n++; if (pc_dc_from_esp_mv_rail(3310, 3350) != PC_T_BAD || pc_dc_from_esp_mv_rail(1000, 9999) != pc_dc_from_esp_mv(1000)) { fails++; printf("FAIL rail: open near the rail, nonsense rail falls back\n"); }
    /* Board 70 °C trip across the 3V3 rail corners (pcb bringup.md step 6: +3V3 3.28-3.35 V): an ideal NTC (10 k, B 3435) on a 33 k divider */
    { double worst_cold = 0, worst_cal = 0; const double t = PC_HOT_BOARD_DC / 10.0, r = 10000.0 * exp(3435.0 * (1.0 / (t + 273.15) - 1.0 / 298.15));
      for (int real = 3280; real <= 3350; real += 5) { const int mv = (int)lround(real * r / (33000.0 + r));
          const double uncal = PC_HOT_BOARD_DC - pc_dc_from_esp_mv(mv), cal = PC_HOT_BOARD_DC - pc_dc_from_esp_mv_rail(mv, real);   /* cal: the bench stores the measured rail (refused below 3300) */
          if (uncal > worst_cold) worst_cold = uncal;
          if (real >= 3300 && fabs(cal) > worst_cal) worst_cal = fabs(cal);
          if (real < 3300 && cal > 1) worst_cal = 99; }
      n++; if (worst_cold > 10) { fails++; printf("FAIL rail corners: uncalibrated, a real 70 °C reads %.1f K cold (limit 1.0 K)\n", worst_cold / 10); }
      n++; if (worst_cal > 2) { fails++; printf("FAIL rail corners: calibrated, 70 °C off by %.1f K (limit 0.2 K), or a rail below 3300 reads cold\n", worst_cal / 10); }
      printf("rail corners at 70 °C (rail error only; ESP32 ADC error, about 1-2 K at 0.2 V ⚠️, is not modelled): uncalibrated worst %.1f K cold, calibrated worst %.1f K\n", worst_cold / 10, worst_cal / 10); }
    n++; if (pc_dc_from_esp_mv(3300) != PC_T_BAD || pc_dc_from_esp_mv(0) != PC_T_BAD || pc_dc_from_bq_dk(0) != PC_T_BAD) { fails++; printf("FAIL open/short not BAD\n"); }
    printf("%d checks, %d failures\n", n, fails); return fails != 0;
}
