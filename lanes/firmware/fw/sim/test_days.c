/* core/pc_days.c: 10 min records, the flash log (on a simulated flash that behaves like NOR: erase sets, write only clears), the clock, reading back. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../core/pc_days.h"
static int n, f; static void ck(const char *w, bool ok) { n++; if (!ok) f++; if (!ok || getenv("V")) printf("%s %s\n", ok ? "ok  " : "FAIL", w); }
#define NS 32
static uint8_t fl[NS * PC_DAYS_SECTOR]; static int erases[NS], writes, wfail; static pc_days_q_t q; static pc_days_t d;
static uint8_t out[400000]; static size_t olen; static int held; static bool bad_lock; static void (*hook)(void); static int stop_at, sends;   /* stop_at: the reader is gone at that send */
static void lk(void *c) { (void)c; if (held++) bad_lock = true; }
static void ul(void *c) { (void)c; if (--held) bad_lock = true; }
static bool emit(void *c, const char *s, size_t k) { (void)c; if (held) bad_lock = true; if (++sends == stop_at) return false; memcpy(out + olen, s, k); olen += k; if (hook) hook(); return true; }
static const pc_io_t IO = {lk, ul, emit, NULL};
static bool one(int torn) {   /* one flash job; torn >= 0: power fails after that many bytes */
    pc_days_op_t op; if (!pc_days_op(&d, &op)) return false;
    if (op.off % PC_DAYS_SECTOR + op.len > PC_DAYS_SECTOR || op.off + op.len > sizeof fl) { ck("job inside one sector", false); return false; }
    if (op.erase) { memset(fl + op.off, 0xFF, torn < 0 ? op.len : (uint32_t)torn); erases[op.off / PC_DAYS_SECTOR]++; }
    else { for (uint32_t k = 0; k < op.len && (torn < 0 || k < (uint32_t)torn); k++) fl[op.off + k] &= ((const uint8_t *)op.src)[k]; writes++; }
    if (torn < 0) { if (wfail && !op.erase) { wfail--; fl[op.off + 8] = 0; } pc_days_done(&d, &op, true); }
    return true;
}
static void flush(void) { while (one(-1)) { } }
static void boot(void) { pc_days_init(&d, &q, fl, sizeof fl); }
static void power_cut(void) { memset(&q, 0xA5, sizeof q); boot(); }
static pc_sample_t smp(uint32_t s, int ma) { pc_sample_t x = {.up_s = s, .ms = s * 1000u, .i_ok = true, .c_ok = true, .ma = ma, .cell_mv = {3300, 3300, 3300, 3300}, .cell_dc = {240, 251, 239, PC_HIST_NONE, 240}, .soc10 = 621, .settled = true}; return x; }
static void run(uint32_t from, uint32_t to, int ma) { for (uint32_t t = from; t < to; t++) { pc_sample_t s = smp(t, ma); pc_days_add(&d, &s); } }
static pc_day_t R[8000]; static int nr; static uint32_t hdr_now, hdr_ram;
static void rdall(uint32_t up, uint32_t days) { olen = 0; pc_days_bin(&d, up, days, &IO); memcpy(&hdr_now, out + 16, 4); memcpy(&hdr_ram, out + 8, 4); nr = (int)((olen - PC_HDR) / 48); ck("header and whole records", !memcmp(out, "PCD1", 4) && (olen - PC_HDR) % 48 == 0 && out[20] == 48); memcpy(R, out + PC_HDR, (size_t)nr * 48); }
static bool order(void) { for (int k = 1; k < nr; k++) { const int16_t b = (int16_t)(R[k].boot - R[k - 1].boot); if (b < 0 || (b == 0 && R[k].up_s <= R[k - 1].up_s)) return false; } return true; }
static void fresh(void) { memset(fl, 0xFF, sizeof fl); memset(erases, 0, sizeof erases); writes = 0; power_cut(); }
static uint32_t h_up, h_by = 1; static int h_n; static void h_busy(void) { if (h_n++ >= 60) return; run(h_up, h_up + 600 * h_by, 1000); h_up += 600 * h_by; flush(); }   /* the main task works on between two sends */
static int f_at; static void h_flush(void) { if (!--f_at) flush(); }   /* the queue goes to flash after that many sends */

static void square(uint32_t period_ms) {   /* 0 / 340 W for an hour, 10 ms ticks, through the record only */
    char w[96]; fresh(); pc_mark_t m = {0}; const int V = 13200, on = 25758; double hi_s = 0, wh = 0, hist = 0; bool lev = true;
    for (uint32_t t = 0; t < 3600000; t += 10) { pc_sample_t s = smp(t / 1000, (t + 370) % period_ms < period_ms / 2 ? on : 0); s.ms = t; if (s.ma) for (int g = 0; g < 4; g++) s.cell_mv[g] -= 13; pc_mark(&m, &s); pc_days_add(&d, &s); }
    pc_days_seal(&d); rdall(3600, 14); int sw = 0, pk = 9999;
    for (int k = 0; k < nr; k++) { const pc_day_t *r = &R[k]; const double sh = r->share / 1e4; const bool two = r->lo_da != r->hi_da; if ((r->lo_da != 0 && r->lo_da != 258) || (r->hi_da != 0 && r->hi_da != 258)) lev = false;
        if (r->lo_da == 0 && r->v_lo != V) lev = false;
        if (r->hi_da == 258 && r->v_hi != V - 52) lev = false;
        hi_s += two ? r->cov_s * sh : r->hi_da ? r->cov_s : 0; wh += r->out / 50.; hist += r->bin[5] / 255. * r->out / 50.; sw += r->sw; if (r->peak_w < pk) pk = r->peak_w; }
    snprintf(w, sizeof w, "%u ms period: levels 0 and 340 W with their voltages, %d records", period_ms, nr); ck(w, lev && nr == 6);
    snprintf(w, sizeof w, "%u ms period: share of time (%.0f s of 1800)", period_ms, hi_s); ck(w, fabs(hi_s - 1800) < 9);
    const double truth = on / 1e3 * (V - 52) / 1e3 / 2; snprintf(w, sizeof w, "%u ms period: energy (%.2f Wh of %.2f)", period_ms, wh, truth); ck(w, fabs(wh - truth) < truth * .005);
    snprintf(w, sizeof w, "%u ms period: all of it in the 300-350 W... level (%.1f Wh)", period_ms, hist); ck(w, R[0].bin[5] == 255 && fabs(hist - truth) < truth * .005);
    snprintf(w, sizeof w, "%u ms period: switches (%d)", period_ms, sw); ck(w, abs(sw - (int)(3600000 / (period_ms / 2))) <= 1); snprintf(w, sizeof w, "%u ms period: peak power in full (%d W)", period_ms, pk); ck(w, abs(pk - 339) <= 1);
}

int main(void) {
    square(2000); square(20000); square(180000); square(600000);
    /* one record */
    fresh(); run(0, 600, 10000); ck("a record ends with its slot, not before", q.n == 0); run(600, 601, 10000); ck("... at the first sample of the next", q.n == 1 && d.boot == 1);
    rdall(601, 14); ck("fields", nr == 2 && R[0].up_s == 0 && R[0].cov_s == 599 && R[0].boot == 1 && R[0].out == 1098 && R[0].in == 0 && R[0].peak_w == 132 && R[0].soc10 == 621 && R[0].tmax_dc == 251 && R[0].lo_da == 100 && R[0].hi_da == 100 && R[0].v_lo == 13200 && R[0].unix_s == 0 && hdr_now == 0);
    ck("the unfinished record is sent too", R[1].up_s == 600 && R[1].cov_s == 1);
    fresh(); run(0, 600 * 145, 315); rdall(600 * 145, 14); double s = 0; for (int k = 0; k < nr; k++) s += R[k].out / 50.; ck("standby 4.2 W for a day: energy adds up (remainders carried)", fabs(s - .315 * 13.2 * (600 * 145 - 1) / 3600) < .03);
    fresh(); run(0, 600 * 145, -315); rdall(600 * 145, 14); s = 0; for (int k = 0; k < nr; k++) s += R[k].in / 50.; ck("... charging too", fabs(s - .315 * 13.2 * (600 * 145 - 1) / 3600) < .03);
    fresh(); run(0, 100, 10000); run(400, 600, 10000); pc_days_seal(&d); rdall(600, 14); ck("5 min without samples: not counted as energy", nr == 1 && R[0].cov_s == 298 && abs(R[0].out - 298 * 132 * 50 / 3600) <= 1);
    fresh(); run(0, 600, 10000); run(6000, 6600, 10000); pc_days_seal(&d); rdall(6600, 14); ck("... nor 90 min across records", nr == 2 && R[1].up_s == 6000 && R[0].out + R[1].out == 1198 * 132 * 50 / 3600);
    fresh(); run(0, 600, -20000); pc_days_seal(&d); rdall(600, 14); ck("charging counts as in", R[0].in == 2196 && R[0].out == 0 && R[0].lo_da == -200 && R[0].peak_w == 0 && R[0].bin[9] == 0);
    fresh(); { for (uint32_t t = 0; t < 600; t++) { pc_sample_t x = smp(t, 10000); if (t >= 100 && t < 400) x.i_ok = x.c_ok = false; pc_days_add(&d, &x); } pc_days_seal(&d); rdall(600, 14); ck("5 min without readings: 298 s covered (samples 1 s apart), no energy made up", nr == 1 && R[0].cov_s == 298 && abs(R[0].out - 298 * 132 * 50 / 3600) <= 1); }
    fresh(); { for (uint32_t t = 0; t < 60000; t++) { pc_sample_t x = smp(t / 100, 10000); x.ms = t * 10; if (t >= 20000 && t < 50000) { x.i_ok = false; x.ma = 0; } pc_days_add(&d, &x); } pc_days_seal(&d); rdall(600, 14);
        ck("shunt missing for 5 of 10 min: covered time is what the energy was measured for, 300 s", nr == 1 && R[0].cov_s == 300 && abs(R[0].out - 300 * 132 * 50 / 3600) <= 1 && R[0].v_lo == 13200 && R[0].lo_da == 100); }
    fresh(); { for (uint32_t t = 0; t < 60000; t++) { pc_sample_t x = smp(t / 100, 10000); x.ms = t * 10; if (t >= 20000 && t < 50000) x.c_ok = false; pc_days_add(&d, &x); } pc_days_seal(&d); rdall(600, 14); ck("... the same with the voltages missing", nr == 1 && R[0].cov_s == 300 && abs(R[0].out - 300 * 132 * 50 / 3600) <= 1); }
    fresh(); { for (uint32_t t = 0; t < 60000; t++) { pc_sample_t x = smp(t / 100, 10000); x.ms = t * 10; if (t % 2) x.i_ok = false; pc_days_add(&d, &x); } pc_days_seal(&d); rdall(600, 14); ck("shunt missing at every second sample: no energy, so no covered time", nr == 1 && R[0].cov_s == 0 && R[0].out == 0); }
    fresh(); { for (uint32_t t = 0; t < 120001; t++) { pc_sample_t x = smp(t / 100, 10000); x.ms = t * 10; pc_days_add(&d, &x); } rdall(1201, 14); ck("no gap: 600 s in every record", nr == 3 && R[0].cov_s == 600 && R[1].cov_s == 600 && R[1].out == 1100); }
    fresh(); { for (uint32_t t = 0; t < 1300; t++) { pc_sample_t x = {.up_s = t, .ms = t * 1000, .soc10 = -1, .cell_dc = {PC_HIST_NONE, PC_HIST_NONE, PC_HIST_NONE, PC_HIST_NONE, PC_HIST_NONE}}; pc_days_add(&d, &x); } pc_days_seal(&d); ck("all sensors missing: no record", q.n == 0); }
    fresh(); { for (uint32_t t = 0; t < 600; t++) { pc_sample_t x = smp(t, 0); x.i_ok = false; x.soc10 = -1; for (int k = 0; k < 5; k++) x.cell_dc[k] = PC_HIST_NONE; pc_days_add(&d, &x); } pc_days_seal(&d); rdall(600, 14); ck("missing values are marked", R[0].lo_da == PC_HIST_NONE && R[0].hi_da == PC_HIST_NONE && R[0].soc10 == 0xFFFF && R[0].tmax_dc == PC_HIST_NONE && R[0].v_lo == 13200); }
    fresh(); { for (uint32_t t = 0; t < 600; t++) { pc_sample_t x = smp(t, 10000); x.c_ok = false; pc_days_add(&d, &x); } pc_days_seal(&d); rdall(600, 14); ck("voltages missing are marked", R[0].v_lo == 0xFFFF && R[0].v_hi == 0xFFFF && R[0].lo_da == 100 && R[0].out == 0); }
    fresh(); { for (uint32_t t = 0; t < 60000; t += 10) { pc_sample_t x = smp(t / 1000, t >= 20000 && t < 20020 ? 250000 : t >= 40000 && t < 41000 ? 30000 : 0); x.ms = t; pc_days_add(&d, &x); } pc_days_seal(&d); rdall(60, 14); ck("peak: a 20 ms inrush is spread over 0.5 s, a 1 s load is seen in full, with its time", R[0].peak_w == 396 && R[0].peak_at_s == 40); }
    fresh(); run(0, 100, 0); run(50, 60, 90000); run(100, 101, 0); pc_days_seal(&d); rdall(200, 14); ck("time running back is ignored", nr == 1 && R[0].out == 0 && R[0].cov_s == 100);

    /* the log: wrap, wear, reboot */
    fresh(); run(0, 600 * 100 + 1, 1000); ck("100 records wait while nothing may be written", q.n == 100 && writes == 0); flush(); ck("then 100 writes of one record, no erase of blank sectors", q.n == 0 && writes == 100 && erases[0] == 0 && erases[1] == 0);
    uint32_t t = 600 * 100 + 1; for (int k = 0; k < 144 * 40; k++) { run(t, t + 600, 1000); t += 600; flush(); }
    rdall(t, 99); { int mx = 0, mn = 99; for (int k = 0; k < NS; k++) { if (erases[k] > mx) mx = erases[k]; if (erases[k] < mn) mn = erases[k]; } ck("40 days: the ring holds more than 14 days, in order", nr >= 14 * 144 && nr <= (int)(NS * PC_DAYS_PER_SEC) + 1 && order() && R[nr - 1].up_s >= t - 601); ck("... and wears every sector alike", mx - mn <= 1 && mx <= 3); }
    boot(); ck("reboot: next boot number", d.boot == 2); rdall(10, 99); const int full = nr; ck("... nothing lost that was written", full >= 14 * 144 && order() && R[full - 1].boot == 1);
    run(0, 1201, 1000); rdall(1201, 99); ck("reboot mid-day: the new boot follows, its time starts again", R[nr - 1].boot == 2 && R[nr - 3].up_s == 0 && order());
    fresh(); run(0, 3000, 1000); pc_days_seal(&d); boot(); ck("reset without power loss: waiting records are kept", q.n == 5 && d.boot == 2); flush(); power_cut(); rdall(5, 14); ck("... and then written", nr == 5);
    fresh(); run(0, 3000, 1000); pc_days_seal(&d); { static pc_days_q_t k; k = q; flush(); q = k; } boot(); ck("reset between the write and forgetting it: not written twice", q.n == 0); rdall(5, 14); ck("... five records", nr == 5);
    fresh(); run(0, 3000, 1000); pc_days_seal(&d); q.r[2].out ^= 1; boot(); ck("a waiting record spoilt by the reset is dropped, the others kept", q.n == 4); q.head ^= 1; boot(); ck("spoilt queue head: queue dropped", q.n == 0);
    fresh(); run(0, 600 * (PC_DAYS_QUEUE + 5) + 1, 1000); ck("queue full after 2 days closed: the oldest go, a gap", q.n == PC_DAYS_QUEUE); flush(); rdall(600 * (PC_DAYS_QUEUE + 5) + 1, 99); ck("... in order, across the queue's wrap", nr == PC_DAYS_QUEUE + 1 && R[0].up_s == 5 * 600 && order());
    fresh(); run(0, 600 * 83 + 1, 1000); flush(); run(600 * 83 + 1, 600 * 88 + 1, 1000); ck("83 records written, 5 wait: two fit in the sector", q.n == 5 && d.pos == 83); flush(); power_cut(); rdall(5, 14); ck("... the rest goes to the next one, all 88 there", nr == 88 && order() && d.sec == 1 && d.pos == 3);

    /* spoilt flash */
    bool ok = true; for (int cut = 0; cut <= 48 && ok; cut++) { fresh(); run(0, 600, 1000); pc_days_seal(&d); flush(); run(600, 3600, 1000); pc_days_seal(&d); one(-1); one(-1); one(cut); power_cut(); const int whole = 3 + (cut == 48); rdall(5, 14); if (nr < whole || nr > whole + (cut == 47)) ok = false; run(0, 600, 2000); pc_days_seal(&d); flush(); rdall(700, 14); if (R[nr - 1].boot != 2 || R[nr - 1].lo_da != 20 || nr < whole + 1) ok = false; }
    ck("half-written, cut after 0 to 48 bytes: whole records stay, the torn one is skipped, writing goes on behind it", ok);
    fresh(); for (uint32_t k = 0; k < sizeof fl; k++) fl[k] = (uint8_t)rand(); power_cut(); rdall(5, 14); ck("a log of rubbish reads as empty", nr == 0 && d.boot == 1); memset(fl, 0, sizeof fl); power_cut(); rdall(5, 14); ck("... so does one of zeros", nr == 0 && d.boot == 1); run(0, 601, 1000); flush(); power_cut(); rdall(5, 14); ck("... is erased before use", nr == 1 && erases[0] == 1);
    fresh(); run(0, 600 * 90 + 1, 1000); flush(); power_cut(); fl[48 * 10 + 5] ^= 4; rdall(5, 14); ck("one flipped bit costs one record", nr == 89);
    fresh(); run(0, 600 * 85 + 1, 1000); flush(); memset(fl + PC_DAYS_SECTOR, 0, PC_DAYS_SECTOR); power_cut(); run(0, 601, 1000); one(1000); power_cut(); run(0, 601, 1000); flush(); rdall(700, 14); ck("erase cut short: erased again and used", erases[1] == 2 && nr == 87);
    fresh(); wfail = 1; run(0, 601, 1000); flush(); rdall(601, 14); ck("a write that reads back wrong is done again further on", nr == 2 && writes == 2 && q.n == 0);
    fresh(); wfail = 99; run(0, 601, 1000); flush(); ck("flash that never works: 4 tries, then left alone, record kept in RAM", writes == 4 && q.n == 1 && d.stopped); wfail = 0; rdall(601, 14); ck("... and still shown", nr == 2);
    fresh(); run(0, 600 * 200 + 1, 1000); flush(); rdall(600 * 200 + 1, 14); ck("flash works: the answer says so", nr == 201 && hdr_ram == 0); wfail = 99; run(600 * 200 + 1, 600 * 206 + 1, 1000); flush(); wfail = 0; rdall(600 * 206 + 1, 14); ck("flash fails after 200 records: all 200 still shown, and the 6 from RAM; the answer says recording stopped", writes == 204 && nr == 207 && order() && hdr_ram == 1);
    run(600 * 206 + 1, 600 * 210 + 1, 1000); flush(); ck("... no more writes in this boot", writes == 204 && q.n == 10); boot(); flush(); rdall(5, 14); ck("... the next boot tries again, nothing lost", nr == 210 && q.n == 0 && order() && hdr_ram == 0);
    fresh(); run(0, 600 * 100 + 1, 1000); for (int k = 0; k < 100; k++) { wfail = k % 4 != 3; one(-1); } wfail = 0; flush(); ck("three bad writes in a row, again and again: not stopped, all there", !d.stopped); rdall(600 * 100 + 1, 14); ck("... in order", nr == 101 && order());
    for (int bad = 0; bad < 5; bad++) { fresh(); run(0, 3001, 1000); for (int k = 0; k < bad; k++) one(-1); wfail = 1; flush(); rdall(3001, 14); ck("one of five records reads back wrong: written again, each shown once, none lost", nr == 6 && writes == 6 && order()); }
    pc_days_init(&d, &q, NULL, 0); { pc_days_op_t op; run(0, 601, 1000); ck("no log partition: RAM only, nothing to write", !pc_days_op(&d, &op) && q.n >= 1); rdall(601, 14); ck("... and the answer says so", hdr_ram == 1); }
    fresh(); run(0, 600 * 50 + 1, 1000); { bool ok2 = true; for (int k = 1; k < 5; k++) { sends = 0; stop_at = k; olen = 0; pc_days_bin(&d, 600 * 50 + 1, 14, &IO); if (sends != k) ok2 = false; } stop_at = 0; ck("the reader is gone: nothing more is sent, from the header on", ok2 && !held); }

    /* clock */
    const uint32_t U = 1800000000u;
    fresh(); run(0, 1801, 1000); flush(); ck("no clock: undated", !pc_days_unix(&d, 5)); ck("a clock learned late ...", pc_days_clock(&d, 1801, U + 1801)); rdall(1801, 14); ck("... dates the whole boot, also what is written already", nr == 4 && R[0].unix_s == U && R[1].unix_s == U + 600 && hdr_now == U + 1801);
    run(1801, 2401, 1000); flush(); power_cut(); rdall(5, 14); ck("... also after a reboot", nr == 4 && R[0].unix_s == U && R[3].unix_s == U + 1800 && !hdr_now);
    run(0, 601, 1000); rdall(601, 14); ck("the new boot is undated until a browser comes", R[4].boot == 2 && !R[4].unix_s && R[0].unix_s == U);
    pc_days_clock(&d, 601, U + 90000); rdall(601, 14); ck("off time shows: dates jump, no records between", nr == 6 && R[4].unix_s == U + 90000 - 601 && R[3].unix_s == U + 1800);
    pc_days_clock(&d, 601, U + 90000 + 7200); rdall(601, 14); ck("clock forward 2 h: this boot moves, the old one doesn't", R[4].unix_s == U + 97200 - 601 && R[0].unix_s == U && R[4].up_s == 0);
    pc_days_clock(&d, 601, U + 90000 - 7200); rdall(601, 14); ck("clock back 2 h: the same", R[4].unix_s == U + 82800 - 601 && R[0].unix_s == U && order());
    pc_days_clock(&d, 601, U + 1000); rdall(601, 14); ck("clock back into the earlier boot: that one loses its date, nothing overlaps", !R[0].unix_s && !R[3].unix_s && R[4].unix_s && nr == 6);
    ck("clocks that can't be right are refused", !pc_days_clock(&d, 601, 0) && !pc_days_clock(&d, 601, PC_UNIX_MIN - 1) && !pc_days_clock(&d, 601, PC_UNIX_MAX + 1) && pc_days_clock(&d, 601, PC_UNIX_MIN) && pc_days_unix(&d, 601) == PC_UNIX_MIN);
    pc_days_clock(&d, 601, U + 14 * 86400 + 700); rdall(601, 14); { int old = 0; for (int k = 0; k < nr; k++) old += R[k].boot == 1; ck("older than 14 days: left out", old == 2 && R[0].up_s == 1200); }
    fresh(); run(0, 601, 1000); pc_days_clock(&d, 601, U); run(601, 700, 1000); pc_days_seal(&d); flush(); power_cut(); run(0, 601, 1000); pc_days_seal(&d); flush(); power_cut(); run(0, 601, 1000); pc_days_clock(&d, 601, U + 9000); rdall(601, 14);
    ck("an undated boot between two dated ones stays undated and in its place", nr == 6 && R[0].unix_s && R[2].boot == 2 && !R[2].unix_s && !R[3].unix_s && R[4].boot == 3 && R[4].unix_s);
    fresh(); run(0, 601, 1000); pc_days_clock(&d, 601, U + 601); run(601, 1201, 1000); pc_days_clock(&d, 1201, U + 6201); run(1201, 1801, 1000); pc_days_seal(&d); flush(); power_cut(); rdall(5, 14); ck("clock corrected during a boot: after the reboot every record has the last one", nr == 4 && R[0].unix_s == U + 5000 && R[1].unix_s == U + 5600 && R[2].unix_s == U + 6200);

    /* boot number wrap; reading while the main task works */
    fresh(); d.boot = 65535; run(0, 601, 1000); pc_days_seal(&d); flush(); power_cut(); ck("boot number wraps", d.boot == 0); run(0, 601, 1000); pc_days_seal(&d); flush(); power_cut(); rdall(5, 14); ck("... order kept", d.boot == 1 && nr == 4 && R[0].boot == 65535 && R[3].boot == 0);
    fresh(); run(0, 600 * 200, 1000); h_up = 600 * 200; hook = h_busy; olen = 0; pc_days_bin(&d, h_up, 99, &IO); hook = NULL; nr = (int)((olen - PC_HDR) / 48); memcpy(R, out + PC_HDR, (size_t)nr * 48); { bool all = nr >= 200; for (int k = 0; k < 200 && all; k++) all = R[k].up_s == 600u * (uint32_t)k; ck("records that move to flash while being read: each once, none lost", all && order()); }
    { bool all = true; for (int k = 1; k <= 6; k++) { fresh(); run(0, 600 * 5 + 1, 1000); all = all && q.n == 5; f_at = k; hook = h_flush; olen = 0; pc_days_bin(&d, 600 * 5 + 1, 99, &IO); hook = NULL; nr = (int)((olen - PC_HDR) / 48); memcpy(R, out + PC_HDR, (size_t)nr * 48); all = all && q.n == 0 && nr == 6 && order(); }
      ck("records already read from the queue, then moved to flash: not sent again", all); }
    for (int at = 0; at < 6; at++) { fresh(); h_by = at < 3 ? 1 : 20; t = 0; while (t < 600 * 85 * 40 || d.pos != (at < 3 ? 80 : 50)) { run(t, t + 600, 1000); t += 600; flush(); } h_up = t; h_n = at < 3 ? at * 20 : 60 - (at - 1); hook = h_busy; olen = 0; pc_days_bin(&d, t, 99, &IO); hook = NULL; nr = (int)((olen - PC_HDR) / 48); memcpy(R, out + PC_HDR, (size_t)nr * 48);
        bool all = nr > 30 * 85; int gaps = 0; for (int k = 1; k < nr; k++) gaps += R[k].up_s != R[k - 1].up_s + 600; ck("the log wraps into the sector being read: only that sector's records are missing", all && order() && gaps <= 1 && R[nr - 1].up_s + 600 >= h_up); }   /* the last three: 20 records written at once, past the place being read */
    ck("lock taken and given in pairs, never held while sending", !held && !bad_lock);
    printf("%d checks, %d failures\n", n, f); return f != 0;
}
