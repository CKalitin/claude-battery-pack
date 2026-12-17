#include "pc_temp.h"
#include <math.h>
#define B 3435.0
#define T25 298.15
static double r_of_k(double k) { return 10000.0 * exp(B * (1.0 / k - 1.0 / T25)); }
static int dc_of_r(double r) {
    if (!(r > 0)) return PC_T_BAD;
    const double k = 1.0 / (1.0 / T25 + log(r / 10000.0) / B), c = k - 273.15;
    if (c < -40.0 || c > 125.0) return PC_T_BAD;                 /* outside the NTC's range: open or shorted wire */
    return (int)lround(c * 10.0);
}
int pc_dc_from_bq_dk(int dk) {
    if (dk < 2000 || dk > 4500) return PC_T_BAD;                 /* -70 .. +177 °C reported: not a sensor */
    return dc_of_r(r_of_k(dk / 10.0) - 1000.0);                  /* the BQ saw NTC + 1 kΩ (ntc.md §4a) */
}
int pc_dc_from_esp_mv_rail(int mv, int rail) {
    if (rail < 3300 || rail > 3350) rail = 3300;                  /* never below nominal: a rail stored too low reads cold (review: 60 °C read 56.5 °C), so cal can only make readings hotter; 3350 = cal_set max */
    if (mv <= 20 || mv >= rail - 50) return PC_T_BAD;             /* short reads 0 V; open reads the rail, but the S3 ADC tops out near 3.1 V ⚠️, so an open wire is caught by the -40 °C range check instead (test_temp) */
    return dc_of_r(33000.0 * mv / ((double)rail - mv));
}
int pc_dc_from_esp_mv(int mv) { return pc_dc_from_esp_mv_rail(mv, 3300); }
