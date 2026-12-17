/* pc_temp against pcb's tables (ntc.md §4, §4a). */
#include <stdio.h>
#include <stdlib.h>
#include "../core/pc_temp.h"
static int n, fails;
#define NEAR(what, got, want, tol) do { n++; if (abs((got) - (want)) > (tol)) { fails++; printf("FAIL %s: got %d want %d\n", what, got, want); } } while (0)
int main(void) {
    /* §4a: BQ reports -> true, dC */
    const int bq[][2] = {{-202, -200}, {2, 10}, {226, 250}, {396, 450}, {458, 530}, {509, 600}};
    for (int i = 0; i < 6; i++) NEAR("BQ 1 kΩ removed", pc_dc_from_bq_dk(bq[i][0] + 2732), bq[i][1], 3);
    /* §4: ESP32 33 k column, V -> T */
    const int esp[][2] = {{2320, -200}, {1930, -100}, {1540, 0}, {1460, 20}, {770, 250}, {420, 450}, {270, 600}};
    for (int i = 0; i < 7; i++) NEAR("ESP 33 k divider", pc_dc_from_esp_mv(esp[i][0]), esp[i][1], 8);   /* table is to 10 mV: <= 0.8 K */
    { int a = pc_dc_from_esp_mv(1000), b = pc_dc_from_esp_mv_rail(1000 * 3400 / 3300, 3400); n++; if (a - b > 2 || b - a > 2) { fails++; printf("FAIL rail: same NTC on a 3.4 V rail reads %d vs %d\n", b, a); } }
    n++; if (pc_dc_from_esp_mv_rail(1000, 3400) <= pc_dc_from_esp_mv(1000) || pc_dc_from_esp_mv_rail(1000, 3200) != pc_dc_from_esp_mv(1000)) { fails++; printf("FAIL rail: higher rail reads hotter; a rail below 3300 is ignored\n"); }
    { const int mv = 3400 * 9000 / (33000 + 9000), dflt = pc_dc_from_esp_mv(mv), low = pc_dc_from_esp_mv_rail(mv, 3135); n++; if (low != dflt) { fails++; printf("FAIL rail: a rail stored low (3135) reads exactly as uncalibrated, never colder (%d vs %d)\n", low, dflt); } }
    n++; if (pc_dc_from_esp_mv_rail(3100, 3465) != PC_T_BAD) { fails++; printf("FAIL rail: open wire at the ADC ceiling (3.1 V) on a 3465 rail reads BAD\n"); }
    n++; if (pc_dc_from_esp_mv_rail(3360, 3400) != PC_T_BAD || pc_dc_from_esp_mv_rail(1000, 9999) != pc_dc_from_esp_mv(1000)) { fails++; printf("FAIL rail: open near the rail, nonsense rail falls back\n"); }
    n++; if (pc_dc_from_esp_mv(3300) != PC_T_BAD || pc_dc_from_esp_mv(0) != PC_T_BAD || pc_dc_from_bq_dk(0) != PC_T_BAD) { fails++; printf("FAIL open/short not BAD\n"); }
    printf("%d checks, %d failures\n", n, fails); return fails != 0;
}
