/* core/pc_hist.c: rings, levels of a switching load, both output formats. The bytes also go through test_hist.py, which reads them as the page does. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../core/pc_hist.h"
static int n, f; static void ck(const char *w, bool ok) { n++; if (!ok) f++; if (!ok || getenv("V")) printf("%s %s\n", ok ? "ok  " : "FAIL", w); }
static uint8_t out[400000]; static size_t olen; static int held, locks; static bool bad_lock; static void (*hook)(void); static int stop_at, sends;   /* stop_at: the reader is gone at that send */
static void lk(void *c) { (void)c; if (held++) bad_lock = true; locks++; }
static void ul(void *c) { (void)c; if (--held) bad_lock = true; }
static bool emit(void *c, const char *s, size_t k) { (void)c; if (held) bad_lock = true; if (++sends == stop_at) return false; memcpy(out + olen, s, k); olen += k; out[olen] = 0; if (hook) hook(); return true; }
static const pc_io_t IO = {lk, ul, emit, NULL};
static pc_hist_t h;
static pc_sample_t smp(uint32_t ms, int ma) {   /* four pairs with 0.4 to 0.55 mΩ, five temperatures */
    pc_sample_t s = {.up_s = ms / 1000, .ms = ms, .i_ok = true, .c_ok = true, .ma = ma, .soc10 = 621};
    for (int g = 0; g < 4; g++) s.cell_mv[g] = 3300 + g - ma * (40 + 5 * g) / 100000;
    for (int k = 0; k < 5; k++) s.cell_dc[k] = 240 + k;
    return s;
}
static uint32_t u32(const uint8_t *p) { return p[0] | p[1] << 8 | p[2] << 16 | (uint32_t)p[3] << 24; }
static int i16(const uint8_t *p) { return (int16_t)(p[0] | p[1] << 8); }
static int col(uint32_t row, int c) { return i16(out + PC_HDR + row * i16(out + 20) + 2 * c); }
static void bin(uint32_t up, uint32_t span) { olen = 0; pc_hist_bin(&h, up, 1800000000u, span, 7, &IO); }
static bool save(const char *name) { FILE *q = fopen(name, "wb"); if (!q) return false; const bool ok = fwrite(out, 1, olen, q) == olen; return fclose(q) == 0 && ok; }
static uint32_t h_up; static void h_minutes(void) { hook = NULL; for (int k = 0; k <= 120; k++) { pc_sample_t s = smp((h_up + (uint32_t)k) * 1000, 77000); pc_hist_add(&h, &s); } }   /* two minutes pass during one send */
static int blip(uint32_t len_ms) { pc_hist_init(&h); for (uint32_t t = 0; t <= 60000; t += 10) { pc_sample_t s = smp(t, t >= 30000 && t < 30000 + len_ms ? 26000 : 0); pc_hist_add(&h, &s); } bin(60, 86400); return col(0, PH_SW); }

/* 0 / 340 W square wave, voltages lagging the current by 189 ms like the BQ scan, sensor noise. All of it must come back from the rows alone. */
static void square(uint32_t period_ms, uint32_t on_ms, uint32_t phase_ms) {
    char w[96]; pc_hist_init(&h); const int on = 25800; double truth = 0, wh = 0; const uint32_t T = 3600000; uint32_t edges = 0; int was = -1;
    for (uint32_t t = 0; t <= T; t += 10) {
        const int i = (t + phase_ms) % period_ms < on_ms ? on : 0, iv = t < 190 ? i : (t - 190 + phase_ms) % period_ms < on_ms ? on : 0;
        pc_sample_t s = smp(t, iv), c = smp(t, i); s.ma = i + rand() % 401 - 200; if (t < T) { truth += (double)i * (c.cell_mv[0] + c.cell_mv[1] + c.cell_mv[2] + c.cell_mv[3]) * 1e-6 / 360000; if (was >= 0 && i != was) edges++; was = i; }
        pc_hist_add(&h, &s);
    }
    bin(3600, 3600); int sw = 0; double hi_t = 0; bool lev = true, sag = true; int seen = 0;
    for (uint32_t k = 0; k < 60; k++) {
        const int lo = col(k, PH_LO), hi = col(k, PH_HI); const double sh = col(k, PH_SHARE) / 1e4; double vl = 0, vh = 0;
        sw += col(k, PH_SW);
        const bool two = hi != lo; if ((abs(lo) > 3 && abs(lo - 258) > 3) || (abs(hi) > 3 && abs(hi - 258) > 3)) lev = false;
        if (two) hi_t += 60 * sh; else if (hi > 3) hi_t += 60;
        for (int g = 0; g < 4; g++) { vl += col(k, PH_CL + g); vh += col(k, PH_CH + g);
            if (two) { seen++; const int d = col(k, PH_CL + g) - col(k, PH_CH + g), want = 25800 * (40 + 5 * g) / 100000; if (abs(d - want) > 1) sag = false; } }
        wh += ((1 - sh) * lo * vl + sh * hi * vh) * 1e-4 / 60;
    }
    snprintf(w, sizeof w, "%u ms period: only 0 and 340 W, nothing between", period_ms); ck(w, lev);
    snprintf(w, sizeof w, "%u ms period: share of time (%.1f s of %.1f)", period_ms, hi_t, 3600.0 * on_ms / period_ms); ck(w, fabs(hi_t - 3600.0 * on_ms / period_ms) <= 3600 * .005);
    snprintf(w, sizeof w, "%u ms period: energy (%.2f Wh of %.2f)", period_ms, wh, truth); ck(w, fabs(wh - truth) <= truth * .005);
    snprintf(w, sizeof w, "%u ms period: sag of every pair at the high level (%d rows)", period_ms, seen / 4); ck(w, sag && seen);
    snprintf(w, sizeof w, "%u ms period: every switch counted (%d of %u)", period_ms, sw, edges); ck(w, abs(sw - (int)edges) <= 1);
    bin(3600, 600); lev = true; for (uint32_t k = 0; k < 600; k++) for (int e = 0; e < 2; e++) { const int x = col(k, e ? PH_HI : PH_LO); if (abs(x) > 3 && abs(x - 258) > 5) lev = false; }
    snprintf(w, sizeof w, "%u ms period: 1 s rows hold the levels too", period_ms); ck(w, lev);
}

int main(void) {
    square(2000, 1000, 370); square(20000, 10000, 3300); square(180000, 90000, 41000); square(600000, 300000, 77000); square(20000, 3000, 0);
    /* boundaries, wrap, gaps */
    pc_hist_init(&h); bin(5, 600); ck("nothing recorded: 5 rows, all empty", olen == PC_HDR + 5 * 28 && col(0, PH_LO) == PC_HIST_NONE && col(4, PH_CH + 3) == PC_HIST_NONE);
    bin(0, 600); ck("second 0: header only", olen == PC_HDR);
    for (uint32_t t = 0; t < 30 * 3600; t++) { if (t >= 100000 && t < 100120) continue; pc_sample_t s = smp(t * 1000, (int)(t / 60 % 300) * 100); pc_hist_add(&h, &s); }
    const uint32_t up = 30 * 3600 - 1; bin(up, 86400); ck("24 h: 1440 rows of 40 bytes", olen == PC_HDR + 1440 * 40 && !memcmp(out, "PCH1", 4) && u32(out + 4) == 60 && i16(out + 20) == 40 && i16(out + 22) == 7);
    ck("header: first row, now, clock", u32(out + 8) == (up / 60 - 1440) * 60 && u32(out + 12) == up && u32(out + 16) == 1800000000u);
    bool ok = true; for (uint32_t k = 1; k < 1440; k++) { const uint32_t m = up / 60 - 1440 + k; if (m == 1667) continue; if (col(k, PH_LO) != (int)(m % 300)) ok = false; } ck("every minute at its own place after the wrap", ok);
    ck("oldest row still held", col(0, PH_LO) == (int)((up / 60 - 1440) % 300));
    ck("a minute without data is empty, its neighbours are not", col(1667 - (up / 60 - 1440), PH_LO) == PC_HIST_NONE && col(1667 - (up / 60 - 1440), PH_SOC) == PC_HIST_NONE && col(1666 - (up / 60 - 1440), PH_LO) != PC_HIST_NONE);
    ck("charge and temperatures", col(1400, PH_SOC) == 621 && col(1400, PH_T) == 240 && col(1400, PH_T + 4) == 244); save("hist_24h.bin");
    bin(up, 600); ck("10 min: 600 rows of 28 bytes at 1 s", olen == PC_HDR + 600 * 28 && u32(out + 4) == 1 && col(599, PH_LO) != PC_HIST_NONE);
    bin(up, 601); ck("601 s: minute rows", u32(out + 4) == 60 && olen == PC_HDR + 10 * 40); bin(up, 999999); ck("never more than 1440 rows", olen == PC_HDR + 1440 * 40);
    olen = 0; pc_hist_json(&h, up, 600, &IO); save("hist_fine.json"); olen = 0; pc_hist_json(&h, up, 86400, &IO); save("hist_coarse.json");
    { pc_sample_t s = smp((up + 7 * 86400) * 1000u, 5000); s.up_s = up + 7 * 86400; pc_hist_add(&h, &s); s.up_s += 60; pc_hist_add(&h, &s); bin(s.up_s + 60, 86400); int k = 0; for (uint32_t q = 0; q < 1440; q++) k += col(q, PH_LO) != PC_HIST_NONE; ck("a week without data: no old row shows through", k == 1);
      s.up_s -= 1000; s.ma = 99000; pc_hist_add(&h, &s); s.up_s += 1060; s.ma = 5000; pc_hist_add(&h, &s); bin(s.up_s, 86400); ck("time running back is ignored", col(1439, PH_MAX) == 50); }
    /* missing sensors */
    pc_hist_init(&h); for (uint32_t t = 0; t <= 60000; t += 10) { pc_sample_t s = {.up_s = t / 1000, .ms = t, .soc10 = -1}; for (int k = 0; k < 5; k++) s.cell_dc[k] = PC_HIST_NONE; pc_hist_add(&h, &s); }
    bin(60, 86400); ok = olen == PC_HDR + 40; for (int c = 0; c < PH_N; c++) ok &= col(0, c) == PC_HIST_NONE; ck("every sensor missing: every value marked", ok);
    olen = 0; pc_hist_json(&h, 60, 600, &IO); save("hist_empty.json");
    pc_hist_init(&h); for (uint32_t t = 0; t <= 60000; t += 10) { pc_sample_t s = smp(t, 10000); s.i_ok = false; s.cell_dc[2] = PC_HIST_NONE; pc_hist_add(&h, &s); } bin(60, 86400);
    ck("no shunt: voltages stay, currents marked, one NTC marked", col(0, PH_LO) == PC_HIST_NONE && col(0, PH_SW) == PC_HIST_NONE && col(0, PH_CL) == 3296 && col(0, PH_CH) == 3296 && col(0, PH_T + 1) == 241 && col(0, PH_T + 2) == PC_HIST_NONE);
    pc_hist_init(&h); for (uint32_t t = 0; t <= 60000; t += 10) { pc_sample_t s = smp(t, 10000); s.c_ok = false; pc_hist_add(&h, &s); } bin(60, 86400);
    ck("no cell readings: current stays, voltages marked", col(0, PH_LO) == 100 && col(0, PH_HI) == 100 && col(0, PH_CL) == PC_HIST_NONE && col(0, PH_CH + 3) == PC_HIST_NONE);
    /* rounding, sign, clamp */
    pc_hist_init(&h); for (uint32_t t = 0; t <= 60000; t += 10) { pc_sample_t s = smp(t, t / 10 % 2 ? -12460 : -12440); pc_hist_add(&h, &s); } bin(60, 86400);
    ck("charging is negative; rounded to nearest, half away from zero", col(0, PH_LO) == -125 && col(0, PH_MIN) == -125 && col(0, PH_MAX) == -124 && pc_rdiv(-15, 10) == -2 && pc_rdiv(15, 10) == 2 && pc_rdiv(14, 10) == 1);
    pc_hist_init(&h); for (uint32_t t = 0; t <= 60000; t += 10) { pc_sample_t s = smp(t, -9000000); s.cell_mv[0] = 3300; pc_hist_add(&h, &s); } bin(60, 86400); ck("an impossible current is clamped, not taken for 'missing'", col(0, PH_LO) == -32767);
    /* a spike, a taper, a ramp, three levels */
    pc_hist_init(&h); for (uint32_t t = 0; t <= 60000; t += 10) { pc_sample_t s = smp(t, t == 30000 ? 90000 : 10000); pc_hist_add(&h, &s); } bin(60, 86400);
    ck("one 10 ms spike: seen in the highest current, not a switch, 0.02 % of the time", col(0, PH_MAX) == 900 && col(0, PH_LO) == 100 && col(0, PH_SW) == 0 && col(0, PH_SHARE) == 2);
    pc_hist_init(&h); for (uint32_t t = 0; t <= 1800000; t += 10) { pc_sample_t s = smp(t, -20000 + (int)(t / 90)); pc_hist_add(&h, &s); } bin(1800, 86400); int sw = 0; for (int k = 0; k < 30; k++) sw += col((uint32_t)k, PH_SW); ck("charge taper, 20 A to 0 in 30 min: no switches", sw == 0);
    pc_hist_init(&h); for (uint32_t t = 0; t <= 60000; t += 10) { pc_sample_t s = smp(t, t < 30000 ? 0 : t < 33000 ? (int)(t - 30000) * 26 / 3 : 26000); pc_hist_add(&h, &s); } bin(60, 86400); ck("a 3 s soft start counts once", col(0, PH_SW) == 1);
    pc_hist_init(&h); double sum = 0; int cnt = 0; for (uint32_t t = 0; t <= 60000; t += 10) { const int i = t / 1000 % 3 == 0 ? 0 : t / 1000 % 3 == 1 ? 8000 : 26000; pc_sample_t s = smp(t, i); if (t < 60000) { sum += i; cnt++; } pc_hist_add(&h, &s); } bin(60, 86400);
    ck("three levels: mean current still exact, lowest and highest true", fabs(col(0, PH_LO) + (col(0, PH_HI) - col(0, PH_LO)) * col(0, PH_SHARE) / 1e4 - sum / cnt / 100) < .11 && col(0, PH_MIN) == 0 && col(0, PH_MAX) == 260 && col(0, PH_HI) == 260);
    pc_hist_init(&h); srand(3); sum = 0; cnt = 0; for (uint32_t t = 0; t <= 60000; t += 10) { const int i = rand() % 60000 - 20000; pc_sample_t s = smp(t, i); if (t < 60000) { sum += i; cnt++; } pc_hist_add(&h, &s); } bin(60, 86400);
    ck("noise over 60 A (more levels than clusters): mean still exact", fabs(col(0, PH_LO) + (col(0, PH_HI) - col(0, PH_LO)) * col(0, PH_SHARE) / 1e4 - sum / cnt / 100) < .15);
    pc_hist_init(&h); for (uint32_t t = 4294900000u, k = 0; k <= 180000; k += 10) { pc_sample_t s = smp(k, k % 20000 < 10000 ? 0 : 26000); s.ms = t + k; pc_hist_add(&h, &s); } bin(180, 86400); ck("millisecond counter wraps (49.7 days): nothing changes", col(0, PH_SW) == 5 && col(1, PH_SW) == 6 && col(2, PH_SW) == 6 && col(1, PH_CL) == 3300);
    ck("a 40 ms blip is no switch, a 70 ms one is two", blip(40) == 0 && blip(70) == 2);
    pc_hist_init(&h); for (uint32_t t = 0; t <= 60000; t += 10) { pc_sample_t s = smp(t, t % 1000 < 500 ? 0 : 26000); pc_hist_add(&h, &s); } bin(60, 86400); ck("on and off every 0.5 s: every switch counted (119)", col(0, PH_SW) == 119);
    pc_hist_init(&h); for (uint32_t t = 0; t <= 60000; t += 10) { pc_sample_t s = smp(t, 10000); if (t >= 20000 && t < 30000) { s.i_ok = false; s.ma = 0; } pc_hist_add(&h, &s); } bin(60, 86400);
    ck("shunt missing for 10 s: no switch, no 0 A made up", col(0, PH_SW) == 0 && col(0, PH_MIN) == 100 && col(0, PH_LO) == 100 && col(0, PH_HI) == 100 && col(0, PH_MAX) == 100);
    pc_hist_init(&h); for (uint32_t t = 0; t <= 60000; t += 10) { pc_sample_t s = smp(t, t % 10000 < 5000 ? 10000 : 11600); pc_hist_add(&h, &s); } bin(60, 86400); ck("10.0 and 11.6 A are one level, 10.8 A", col(0, PH_LO) == 108 && col(0, PH_HI) == 108 && col(0, PH_SHARE) == 0 && col(0, PH_MIN) == 100 && col(0, PH_MAX) == 116);
    pc_hist_init(&h); for (uint32_t t = 0; t <= 86400 + 600; t++) { pc_sample_t s = smp(t * 1000, 10000); pc_hist_add(&h, &s); } h_up = 86400 + 600; hook = h_minutes; bin(h_up, 86400);
    ck("a row overwritten while the answer is sent comes as empty, not as new data at an old time", col(0, PH_LO) == PC_HIST_NONE && col(1, PH_LO) == PC_HIST_NONE && col(2, PH_LO) == 100 && col(1439, PH_LO) == 100);
    pc_hist_init(&h); for (uint32_t t = 0; t < 700000; t += 10) { pc_sample_t s = smp(t, 10000); pc_hist_add(&h, &s); }   /* 700 s are over, the sample at 700.000 s has not come yet */
    bin(700, 600); ck("asked in the first 10 ms of a second: the last 1 s row is a full one, no empty row", (olen - PC_HDR) / 28 == 600 && u32(out + 8) == 99 && col(599, PH_LO) == 100 && col(0, PH_LO) == 100);
    { pc_sample_t s = smp(700000, 10000); pc_hist_add(&h, &s); } bin(700, 600); ck("... after that sample: up to 699 s", u32(out + 8) == 100 && col(599, PH_LO) == 100);
    bin(705, 600); ck("no samples for 5 s: those rows are empty", u32(out + 8) == 105 && col(594, PH_LO) == 100 && col(595, PH_LO) == PC_HIST_NONE && col(599, PH_LO) == PC_HIST_NONE);
    { bool ok = true; int all[3]; for (int w = 0; w < 3; w++) for (int k = 0; k < 400; k += k < 5 ? 1 : 61) { sends = 0; stop_at = k; olen = 0; if (w) pc_hist_json(&h, 700, w == 1 ? 600 : 86400, &IO); else pc_hist_bin(&h, 700, 0, 600, 7, &IO); if (!k) all[w] = sends; else if (sends != (k < all[w] ? k : all[w])) ok = false; }
      stop_at = 0; ck("the reader is gone: nothing more is sent, from the first piece on, in every format", ok && all[0] == 601 && all[1] > 300 && all[2] > 50 && !held); }
    ck("lock taken and given in pairs, never held while sending", locks && !held && !bad_lock);
    printf("%d checks, %d failures\n", n, f); return f != 0;
}
