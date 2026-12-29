/* Host tests on the pack simulator (plan phase 2): the existing boot self-test, unchanged, against a physical model.
   make && ./test_sim */
#include "pack_sim.h"
#include "../selftest/st_boot_aux.h"
#include <stdio.h>
#include <math.h>

static int n, fails;
#define CHECK(name, cond) do { n++; if (!(cond)) { fails++; printf("FAIL %s (%s:%d)\n", name, __FILE__, __LINE__); } } while (0)

static void boot(pack_sim_t *s, st_report_t *r, int *close_ok) { st_hal_t h = sim_hal(s); sim_step(s, 300); /* power-up to boot test */ st_boot(&h, r); *close_ok = st_close_allowed(&h, r); }

int main(void) {
    pack_sim_t s; st_report_t r; int ok;

    sim_init(&s); boot(&s, &r, &ok);
    CHECK("healthy: no fault", !r.latched && r.fault == E_NONE);
    CHECK("healthy: close allowed", ok);
    { static const st_id_t must[] = {ST_B0, ST_B1a, ST_B1, ST_B2, ST_G0, ST_G1, ST_G2, ST_G3, ST_G4, ST_C0, ST_C1, ST_C2, ST_C3, ST_C4, ST_B1b, ST_P1, ST_P2, ST_P4, ST_P3, ST_V1, ST_I1r};
      for (size_t i = 0; i < sizeof must / sizeof *must; i++) { if (r.r[must[i]] != ST_PASS) printf("  healthy: %s = %d\n", st_name(must[i]), r.r[must[i]]); CHECK("healthy: every boot check passes", r.r[must[i]] == ST_PASS); } }
    CHECK("healthy: IMD stays not_tested when uncalibrated", r.r[ST_M2] == ST_NOT_TESTED);
    CHECK("boot never closes the GV14", s.gv14_closes == 0);
    CHECK("pulses <= 50 us", s.max_pulse_us <= 50);
    CHECK("precharge charged LOAD+ to B+ - 1 V", s.load_v >= s.pack_v - 1.0);
    CHECK("R911 energy bounded (<= 10.7 J per attempt)", s.r911_mj <= 10700);
    printf("  healthy boot: %u ms, R911 %d mJ, LOAD+ %.2f V of %.2f V\n", s.now_ms, s.r911_mj, s.load_v, s.pack_v);

    struct { const char *name; int *field; int val; st_code_t code; } F[] = {
        {"Q801 shorted", &s.q801, FET_SHORT, E_X2}, {"Q802 shorted", &s.q802, FET_SHORT, E_GV14}, {"Q801 open", &s.q801, FET_OPEN, E_GV14},
        {"GV14 coil open", &s.gv14_coil_open, 1, E_GV14}, {"relay upper shorted", &s.qr1, FET_SHORT, E_RLY}, {"relay lower shorted", &s.qr2, FET_SHORT, E_RLY},
        {"relay coil open", &s.rly_coil_open, 1, E_RLY}, {"Q901 shorted", &s.q901, FET_SHORT, E_PRE}, {"Q902 shorted", &s.q902, FET_SHORT, E_PRE},
        {"pump coupling shorted (P4)", &s.pump_dc_coupled, 1, E_PUMP}, {"Q901 open", &s.q901, FET_OPEN, E_PRE}, {"K1101 relay missing but expected", &s.k1101_fitted, 0, E_INV},
    };
    for (size_t i = 0; i < sizeof F / sizeof *F; i++) {
        sim_init(&s); *F[i].field = F[i].val;
        boot(&s, &r, &ok);
        if (r.fault != F[i].code || ok) printf("  %s: fault %s, close %d\n", F[i].name, st_code_name(r.fault), ok);
        CHECK(F[i].name, r.latched && r.fault == F[i].code && !ok);
        if (F[i].field == &s.gv14_coil_open) {
            CHECK("open coil: no shutdown request (harmless, must stay diagnosable)", !st_needs_bq_shutdown(r.fault));
            sim_step(&s, 70000);   /* make the sim time match ms_since_cmd: LOAD+ has bled down */
            st_hal_t h = sim_hal(&s); st_report_t r1 = r; r1.latched = false; r1.fault = E_NONE; st_cmd_t k = {.ms_since_cmd = 70000};
            st_code_t c = st_monitor(&h, &r1, k);
            CHECK("open coil at runtime: E_GV14, never E_X2 (pcb review M1)", c == E_GV14);
        }
        if (F[i].field == &s.q801 && F[i].val == FET_SHORT) {
            /* physics: shorted Q801 + healthy BQ (DDSG high) closes the GV14 at power-up, with no precharge (bench-checks "ESP32 AND no fault").
               The boot latches E_GV14; the 1 Hz monitor (main.c) then sees X2 low with nothing commanded -> E_X2 -> RST_SHUT. Checked with ALERT stuck
               and a bad SPI rate as well (they used to hide E_X2: sim review M1, fixed 2026-12-03). */
            CHECK("Q801 short: GV14 was closed uncommanded at power-up (hardware)", s.gv14_closes >= 1);
            sim_step(&s, 20);
            CHECK("Q801 short: after G0b the coil stays OFF (DDSG held as a low GPO, no restore) until SHUTDOWN", !s.gv14_closed && s.gpo_mode);
            CHECK("Q801 short: nothing after G1 ran (no C steps, no precharge)", r.r[ST_C0] == ST_NOT_TESTED && r.r[ST_P1] == ST_NOT_TESTED);
            CHECK("Q801 short: boot says E_X2 (G0 low, G1 high) and asks for SHUTDOWN", r.fault == E_X2 && st_needs_bq_shutdown(r.fault));
            s.gpo_mode = 0; sim_step(&s, 300);   /* runtime case: the BQ's pin config reverted (BQ reset, or the SHUTDOWN didn't take): the coil is energised again */
            st_hal_t h = sim_hal(&s);
            st_cmd_t k = {.bq_alert = true, .spi_bad = true, .ms_since_cmd = 1000};
            st_report_t r0 = r; r0.latched = false; r0.fault = E_NONE;
            st_code_t c0 = st_monitor(&h, &r0, k);   /* no load, inside the weld grace: REG2 off tells it from an open coil (2026-12-29; E_GV14 and a closed contactor until then) */
            sim_step(&s, 20); CHECK("Q801 short, no load, in grace: REG2 off opens the GV14, E_X2", c0 == E_X2 && !s.reg2_on && !s.gv14_closed);
            s.reg2_on = 1; s.load_a = 5; sim_step(&s, 300); CHECK("Q801 short: a BQ reset brings REG2 and the coil back", s.gv14_closed); r0.latched = false; r0.fault = E_NONE;
            st_code_t c = st_monitor(&h, &r0, k);
            CHECK("Q801 short, current flows: monitor gives E_X2 even with ALERT and SPI bad", c == E_X2 && st_needs_bq_shutdown(c));
            s.reg2_on = 1; sim_step(&s, 300);   /* the REG2 write lost: SHUTDOWN is what is left */
            h.bq_shutdown(h.ctx); sim_step(&s, 20);
            CHECK("Q801 short: SHUTDOWN opens the GV14", !s.gv14_closed);
        } else CHECK("no boot fault closes the GV14", s.gv14_closes == 0);
    }
    sim_init(&s); s.otp_reg12 = 0x0D; boot(&s, &r, &ok);
    CHECK("old OTP: E_OTP_REG2, no pulse, no close", r.fault == E_OTP_REG2 && s.pulses == 0 && !ok);
    sim_init(&s); s.bq_silent = 1; boot(&s, &r, &ok);
    CHECK("BQ silent: latched, no close, no pulse", r.latched && !ok && s.pulses == 0);
    sim_init(&s); s.ntc_open[1] = 1; boot(&s, &r, &ok);
    CHECK("open NTC: E_RANGE", r.fault == E_RANGE && !ok);

    /* physics sanity, for the runtime core (phase 3) */
    sim_init(&s); { st_hal_t h = sim_hal(&s); int t = 0;
      h.set(h.ctx, OUT_Q901, true);
      while (s.load_v < s.pack_v - 1.0 && t < 1000) { if (t % ST_PUMP_REARM_MS == 0) h.set(h.ctx, OUT_PUMP_RUN, true); sim_step(&s, 1); t++; }
      h.set(h.ctx, OUT_Q901 | OUT_PUMP_RUN, false);
      printf("  precharge 4.7 mF to B+ - 1 V: %d ms (power-train.md expects < 500 ms)\n", t);
      CHECK("precharge completes < 500 ms", t < 500);
      h.set(h.ctx, OUT_GV14_EN, true); sim_step(&s, 25);
      CHECK("GV14 closes with GV14_EN and DDSG (no fault) after the 20 ms operate time", s.gv14_closed);
      s.load_a = 100; sim_step(&s, 1000);
      CHECK("load current flows when closed", fabs(s.current_a - 100) < 1);
      h.set(h.ctx, OUT_GV14_EN, false); sim_step(&s, 13);
      CHECK("GV14 opens within 12 ms of GV14_EN low", !s.gv14_closed);
      s.q801 = FET_SHORT; sim_step(&s, 25);
      CHECK("shorted Q801 closes the GV14 uncommanded (firmware can only detect it)", s.gv14_closed);
      for (int c = 0; c < 4; c++) { s.cell_soc[c] = 0.0; }
      s.load_a = 0; sim_step(&s, 2100);
      CHECK("BQ CUV after 2 s drops DDSG and opens the GV14 even with Q801 shorted", !s.ddsg_high && !s.gv14_closed && s.alert_low); }
    sim_init(&s); s.load_fuse_open = 1; { st_hal_t h = sim_hal(&s); h.set(h.ctx, OUT_Q901 | OUT_PUMP_RUN, true); sim_step(&s, 10);
      printf("  open load fuse: LOAD+ %.2f V after 10 ms (gate 16 needs this to look different from a charging bus)\n", s.load_v);
      CHECK("open load fuse reads full almost at once", s.load_v > s.pack_v - 1.0); }

    /* BQ Safety Status classification (spec review MAJOR 1): charge stops must not open the GV14 or latch */
    CHECK("bq class: nothing", st_bq_class(0, 0, 0) == ST_BQ_NONE);
    CHECK("bq class: COV is a charge stop", st_bq_class(0x08, 0, 0) == ST_BQ_CHG_STOP);
    CHECK("bq class: OTC, UTC are charge stops", st_bq_class(0, 0x10, 0) == ST_BQ_CHG_STOP && st_bq_class(0, 0x01, 0) == ST_BQ_CHG_STOP);
    CHECK("bq class: COVL is a charge stop", st_bq_class(0, 0, 0x10) == ST_BQ_CHG_STOP);
    CHECK("bq class: CUV is a DSG fault", st_bq_class(0x04, 0, 0) == ST_BQ_DSG_FAULT);
    CHECK("bq class: OTD, UTD, OTINT are DSG faults", st_bq_class(0, 0x20, 0) == ST_BQ_DSG_FAULT && st_bq_class(0, 0x02, 0) == ST_BQ_DSG_FAULT && st_bq_class(0, 0x40, 0) == ST_BQ_DSG_FAULT);
    CHECK("bq class: COV plus CUV is a DSG fault", st_bq_class(0x0C, 0, 0) == ST_BQ_DSG_FAULT);
    CHECK("bq class: reserved bit fails open", st_bq_class(0x01, 0, 0) == ST_BQ_DSG_FAULT && st_bq_class(0, 0x08, 0) == ST_BQ_DSG_FAULT && st_bq_class(0, 0, 0x01) == ST_BQ_DSG_FAULT);
    { int all = 1; for (int a = 0; a < 256; a++) for (int b = 0; b < 256; b++) { st_bq_class_t q = st_bq_class((uint8_t)a, (uint8_t)b, 0);
        int dsg = (a & 0xE7) || (b & 0xEE); if ((q == ST_BQ_DSG_FAULT) != dsg) all = 0; }
      CHECK("bq class: exhaustive A x B against the DSG FET protection masks", all); }
    printf("%d checks, %d failures\n", n, fails);
    return fails != 0;
}
