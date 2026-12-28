/* Host tests for st_bringup.c (fw/spec/bringup-fw.md rules 1-5). */
#include <stdio.h>
#include <string.h>
#include "st_bringup.h"
static int n, fails;
#define T(cond, what) do { n++; if (!(cond)) { fails++; printf("FAIL %s (line %d)\n", what, __LINE__); } } while (0)
static bu_in_t sim(void) { bu_in_t i = {.sample_ok = true, .alert = false, .cell_mv = {3200, 3200, 3200, 3200}, .stack_mv = 12800, .load_mv = 12650, .bus_fresh = true}; return i; }
int main(void) {
    bu_line_t l; bu_t b; bu_in_t in = sim();
    /* parse */
    T(bu_parse("in", &l) && l.c == BU_C_IN, "in"); T(bu_parse("  bq   id \r\n", &l) && l.c == BU_C_BQ_ID, "spaces");
    T(bu_parse("out gv14", &l) && l.c == BU_C_OUT && l.out == BU_GV14, "out gv14"); T(bu_parse("out rly", &l) && l.out == BU_RLY, "out rly");
    T(!bu_parse("out", &l) && !bu_parse("out q901", &l) && !bu_parse("", &l) && !bu_parse("in in", &l), "bad lines");
    T(bu_parse("pre", &l) && l.out == BU_PRE && l.n == 0, "pre");
    T(bu_parse("pre static", &l) && l.c == BU_C_PRE && l.out == BU_PRE && l.n == 1 && !bu_parse("pre stat", &l), "pre static"); T(!bu_parse("pre 5", &l), "pre takes no argument");
    T(bu_parse("otp write 9236", &l) && l.c == BU_C_OTP_WRITE && l.otp_confirm, "otp confirm");
    T(bu_parse("otp write yes", &l) && !l.otp_confirm, "otp wrong confirm"); T(!bu_parse("otp write", &l), "otp no confirm word");
    T(!bu_parse("otp write 9236 now", &l), "four words"); T(!bu_parse("averyveryverylongwordthatgoesonandonandon", &l), "long word");
    T(bu_parse("cal show", &l) && l.c == BU_C_CAL_SHOW, "cal show");
    T(bu_parse("cal shunt_off=-37", &l) && l.c == BU_C_CAL_SET && l.val == -37 && !strcmp(l.name, "shunt_off"), "cal set");
    T(bu_parse("cal ntc_off=clear", &l) && l.c == BU_C_CAL_CLEAR && !strcmp(l.name, "ntc_off"), "cal clear");
    T(!bu_parse("cal shunt_off=12x", &l) && !bu_parse("cal shunt_off=", &l) && !bu_parse("cal =5", &l) && !bu_parse("cal shunt_off=9999999999", &l), "cal: bad numbers refused");
    T(!bu_parse("cal averyveryverylongname=1", &l), "cal: name too long refused");
    T(bu_parse("inv 20", &l) && l.n == 20 && bu_parse("inv 99999", &l) && l.n == 1000 && bu_parse("inv -5", &l) && l.n == 1 && !bu_parse("inv 2x", &l), "inv n");
    T(bu_parse("led on", &l) && l.out == BU_LED && bu_parse("led off", &l) && l.out == BU_NONE, "led");
    T(bu_parse("rd 9236", &l) && l.c == BU_C_RD && l.n == 0x9236 && bu_parse("rd 0x923C", &l) && l.n == 0x923C && !bu_parse("rd 10000", &l) && !bu_parse("rd zz", &l) && !bu_parse("rd", &l), "rd hex");
    T(bu_parse("bq cfgupdate", &l) && l.c == BU_C_CFGUP, "bq cfgupdate"); T(bu_parse("shut", &l) && l.c == BU_C_SHUT && !bu_parse("shut now", &l), "shut"); T(bu_parse("stop", &l) && l.c == BU_C_STOP && bu_parse("reg2 off", &l) && l.c == BU_C_REG2_OFF, "stop, reg2");
    /* rule 4 */
    T(bu_safe(&in) == BU_OK, "simulator ok");
    { bu_in_t x = in; x.cell_mv[2] = 3701; T(bu_safe(&x) == BU_REF_CELLS, "one cell over 3.7 V"); }
    { bu_in_t x = in; x.cell_mv[2] = 3700; T(bu_safe(&x) == BU_OK, "3.7 V is the edge"); }
    { bu_in_t x = in; x.cell_mv[3] = 3800; T(bu_safe(&x) == BU_REF_CELLS, "cell 4 over 3.7 V (mutant: loop stopped at 3)"); }
    { bu_in_t x = in; x.stack_mv = 14001; T(bu_safe(&x) == BU_REF_CELLS, "stack over 14 V"); }
    { bu_in_t x = in; x.alert = true; T(bu_safe(&x) == BU_REF_ALERT, "ALERT"); }
    { bu_in_t x = in; x.sample_ok = false; T(bu_safe(&x) == BU_REF_NOSAMPLE, "no sample"); }
    { const int up[2] = {980, 980}, real[2] = {8, 9}, c3[2] = {499, 980}, c4[2] = {980, 499}, unk[2] = {-1, 980}, edge[2] = {500, 500}; bu_t g; bu_init(&g);
      T(bu_gate(&g, &in) == BU_REF_STIFF, "no rise check yet: refused");
      bu_sim_mark(&g, real); T(bu_gate(&g, &in) == BU_REF_STIFF, "real cells: refused (pcb)");
      bu_sim_mark(&g, c3); T(bu_gate(&g, &in) == BU_REF_STIFF, "cell 3 short of 0.5 V: refused"); bu_sim_mark(&g, c4); T(bu_gate(&g, &in) == BU_REF_STIFF, "cell 4 short of 0.5 V: refused");
      bu_sim_mark(&g, unk); T(bu_gate(&g, &in) == BU_REF_STIFF, "a cell not read: refused");
      g.chk_bad = true; bu_sim_mark(&g, up); T(bu_gate(&g, &in) == BU_REF_CUT && !g.sim_ok, "check cut short: no proof"); g.reg2 = BU_REG2_OFF;
      bu_sim_clear(&g); bu_link(&g, false, false, 0); bu_link(&g, true, true, 9); T(g.chk_bad && g.reg2 == BU_REG2_OFF, "only a POR seen outside CONFIG_UPDATE ends it"); bu_link(&g, true, true, 8); T(!g.chk_bad && g.reg2 == BU_REG2_NONE, "POR");
      T(bu_cov_known(72) && bu_cov_known(86) && !bu_cov_known(90) && !bu_cov_known(0), "COV thresholds");
      bu_sim_mark(&g, edge); T(bu_gate(&g, &in) == BU_OK, "0.5 V edge"); bu_sim_mark(&g, up); T(bu_gate(&g, &in) == BU_OK, "both rose: simulator");
      { bu_in_t x = in; x.alert = true; T(bu_gate(&g, &x) == BU_REF_ALERT, "gate still checks ALERT"); }
      g.id_ok = g.ram_ok = g.full_ok = true; bu_sim_clear(&g); T(bu_gate(&g, &in) == BU_REF_STIFF && !g.id_ok && !g.ram_ok && !g.full_ok, "BQ reset clears the latch, id and RAM trial");
      T(bu_out_req(&g, BU_GV14, &in, 5) == BU_REF_STIFF, "output refused until the check passes"); }
    /* rules 2 and 3 */
    const int RISE[2] = {980, 980};
    bu_init(&b); T(bu_tick(&b, &in, 0) == BU_NONE, "starts low"); bu_sim_mark(&b, RISE);
    T(bu_out_req(&b, BU_GV14, &in, 1000) == BU_OK && bu_tick(&b, &in, 1010) == BU_GV14, "gv14 on");
    T(bu_out_req(&b, BU_RLY, &in, 1020) == BU_REF_BUSY && bu_tick(&b, &in, 1030) == BU_GV14, "one at a time");
    T(bu_tick(&b, &in, 1000 + BU_CAP_GV14_MS - 10) == BU_GV14 && bu_tick(&b, &in, 1000 + BU_CAP_GV14_MS) == BU_NONE, "gv14 cap 5 s");
    T(bu_out_req(&b, BU_RLY, &in, 9000) == BU_OK, "free after the cap");
    { bu_in_t x = in; x.alert = true; T(bu_tick(&b, &x, 9010) == BU_NONE && b.on == BU_NONE, "ALERT drops it at once"); }
    { bu_in_t x = in; x.cell_mv[0] = 3900; T(bu_out_req(&b, BU_LED, &in, 9100) == BU_OK && bu_tick(&b, &x, 9110) == BU_NONE, "cells appear: dropped"); }
    T(bu_out_req(&b, BU_PRE, &in, 20000) == BU_OK && bu_tick(&b, &in, 20000 + BU_CAP_PRE_MS - 10) == BU_PRE && bu_tick(&b, &in, 20000 + BU_CAP_PRE_MS) == BU_NONE, "pre cap 500 ms");
    T(bu_out_req(&b, BU_PRE, &in, 20000 + BU_CAP_PRE_MS + BU_COOL_PRE_MS - 10) == BU_REF_COOL, "pre cooling");
    T(bu_out_req(&b, BU_PRE, &in, 20000 + BU_CAP_PRE_MS + BU_COOL_PRE_MS) == BU_OK, "pre after 10 s");
    bu_off(&b, 31000); T(bu_out_req(&b, BU_PRE, &in, 31010) == BU_REF_COOL, "stop also starts the cooling");
    T(bu_out_req(&b, BU_NONE, &in, 50000) == BU_REF_BAD && bu_out_req(&b, BU_OUT_N, &in, 50000) == BU_REF_BAD, "bad output");
    { bu_in_t x = in; x.stack_mv = 15000; T(bu_out_req(&b, BU_LED, &x, 60000) == BU_REF_CELLS && b.on == BU_NONE, "refused with cells"); }
    T(bu_cap_ms(BU_LED) == BU_CAP_LED_MS && bu_cap_ms(BU_RLY) == BU_CAP_RLY_MS && bu_cap_ms(BU_NONE) == 0, "caps");
    { bu_t w; bu_init(&w); bu_sim_mark(&w, RISE); T(bu_out_req(&w, BU_RLY, &in, 0xFFFFF000u) == BU_OK && bu_tick(&w, &in, 0x00000300u) == BU_RLY && bu_tick(&w, &in, 0xFFFFF000u + BU_CAP_RLY_MS) == BU_NONE, "ms wrap"); }
    /* LOAD+ interlock for GV14, only there */
    { bu_t g; bu_init(&g); bu_sim_mark(&g, RISE); bu_in_t x = in; const int e[][3] = {{12800, 11800, 1}, {12800, 11799, 0}, {12800, 13800, 1}, {12800, 13801, 0}, {10500, 10500, 1}, {10499, 10499, 0}, {0, 0, 0}};
      for (int i = 0; i < 7; i++) for (int d = -500; d <= 500; d += 500) { for (int c = 0; c < 4; c++) x.cell_mv[c] = e[i][0] / 4 + (c < e[i][0] % 4); x.stack_mv = e[i][0] + d; x.load_mv = e[i][1]; T((bu_out_req(&g, BU_GV14, &x, 100) == BU_OK) == e[i][2], "LOAD+ limits"); bu_off(&g, 100); }
      for (int c = 0; c < 4; c++) { x = in; for (int k = 0; k < 4; k++) x.cell_mv[k] = 3600; x.load_mv = x.stack_mv = 10800; x.cell_mv[c] = 0; T(!bu_bus_ok(&x), "a cell without a reading: no OK"); }
      for (int d = -610; d <= 610; d += d == -600 ? 1200 : 10) { x = in; x.stack_mv = 12800 + d; x.load_mv = 12800; T(bu_bus_ok(&x) == (d == -600 || d == 600), "cells and stack more than 0.6 V apart: no OK"); }
      x = in; x.cell_mv[2] = 1000; x.load_mv = 10600; T(!bu_bus_ok(&x), "a cell that reads 2.2 V too low, LOAD+ 2.2 V down: no OK");
      x = in; x.bus_fresh = false; T(bu_out_req(&g, BU_GV14, &x, 100) == BU_REF_BUS && g.on == BU_NONE, "old readings"); x.load_mv = 0; T(bu_out_req(&g, BU_RLY, &x, 100) == BU_OK, "the relay does not need LOAD+"); bu_off(&g, 100);
      T(bu_awake(true, 0x0100) && !bu_awake(false, 0x0100) && !bu_awake(true, 0x0104) && !bu_awake(true, 0x8100) && !bu_awake(true, -32512) && !bu_awake(true, 0x0108) && !bu_awake(true, 0x0101), "bu_awake: SLEEP_EN, SLEEP, POR, CONFIG_UPDATE");
      bu_bus_read(&x, true, 0x0100); T(x.bus_fresh, "awake"); bu_bus_read(&x, true, 0x8100); T(!x.bus_fresh, "SLEEP"); bu_bus_read(&x, true, 1); T(!x.bus_fresh, "CONFIG_UPDATE"); bu_bus_read(&x, true, 8); T(!x.bus_fresh, "POR"); bu_bus_read(&x, false, 0); T(!x.bus_fresh, "0x12 not read");
      g.no_wd = true; for (int o = BU_NONE + 1; o < BU_OUT_N; o++) T(bu_out_req(&g, (bu_out_t)o, &in, 50000) == BU_REF_WD, "no backstop: every output refused"); }
    /* the proof ends with a lost sample, an unreadable 0x12 or POR, and takes a running output with it */
    for (int i = 0; i < 4; i++) { bu_t g; bu_init(&g); bu_sim_mark(&g, RISE); g.id_ok = g.ram_ok = g.full_ok = true; T(bu_out_req(&g, BU_RLY, &in, 100) == BU_OK, "on");
      const bool c = bu_link(&g, i != 1, i != 2, i == 3 ? 8 : 0x0100); T(c == (i > 0) && g.sim_ok == !i && g.ram_ok == !i && bu_tick(&g, &in, 110) == (i ? BU_NONE : BU_RLY), "bu_link"); T(!bu_link(&g, false, false, 0) == (i > 0), "reported once"); }
    { bu_t g; bu_init(&g); bu_sim_mark(&g, RISE); T(bu_cfg_held(&g, true, 1) && g.sim_ok, "CONFIG_UPDATE held"); T(!bu_cfg_held(&g, true, 9) && !g.sim_ok, "reset inside"); bu_sim_mark(&g, RISE); T(!bu_cfg_held(&g, true, 0) && !g.sim_ok, "dropped out"); bu_sim_mark(&g, RISE); T(!bu_cfg_held(&g, false, 1) && !g.sim_ok, "not read"); }
    { bu_in_t x = in; x.load_mv = 999; T(bu_pre_empty(&x), "pre: bus empty"); x.load_mv = 1000; T(!bu_pre_empty(&x), "pre: 1 V"); x.load_mv = 0; x.bus_fresh = false; T(!bu_pre_empty(&x), "pre: old reading"); x.bus_fresh = true; x.sample_ok = false; T(!bu_pre_empty(&x), "pre: no sample"); }
    /* rule 5: in order */
    bu_in_t off = {.sample_ok = true, .alert = true, .cell_mv = {2825, 2825, 2825, 2825}, .stack_mv = 11300};   /* step 9 on the simulator at 11.3 V (pcb); ALERT not checked here */
    bu_init(&b); bu_sim_mark(&b, RISE);
    T(bu_otp_req(&b, &off, false, true, 11300, 0x80) == BU_REF_BUILD, "not the OTP build");
    T(bu_otp_req(&b, &off, true, true, 11300, 0x80) == BU_REF_NO_ID, "no id");
    bu_mark_id(&b, 0x7694); T(bu_otp_req(&b, &off, true, true, 11300, 0x80) == BU_REF_NO_ID, "wrong id");
    bu_mark_id(&b, 0x7695); T(bu_otp_req(&b, &off, true, true, 11300, 0x80) == BU_REF_SEC, "not FULLACCESS");
    bu_mark_sec(&b, 2); T(bu_otp_req(&b, &off, true, true, 11300, 0x80) == BU_REF_SEC, "UNSEALED is not enough");
    bu_mark_sec(&b, 0); T(bu_otp_req(&b, &off, true, true, 11300, 0x80) == BU_REF_SEC, "not initialised");
    bu_mark_sec(&b, 1); T(bu_otp_req(&b, &off, true, true, 11300, 0x80) == BU_REF_NO_RAM, "no RAM trial");
    bu_mark_ram(&b, false); T(bu_otp_req(&b, &off, true, true, 11300, 0x80) == BU_REF_NO_RAM, "RAM trial failed");
    bu_mark_ram(&b, true); T(bu_otp_req(&b, &off, true, false, 11300, 0x80) == BU_REF_CONFIRM, "not confirmed");
    T(bu_otp_req(&b, &off, true, true, 9999, 0x80) == BU_REF_BPLUS && bu_otp_req(&b, &off, true, true, 12001, 0x80) == BU_REF_BPLUS, "B+ range");
    T(bu_otp_req(&b, &off, true, true, 10000, 0x80) == BU_OK && bu_otp_req(&b, &off, true, true, 12000, 0x80) == BU_OK, "B+ edges");
    { bu_in_t x = off; x.sample_ok = false; T(bu_otp_req(&b, &x, true, true, 11300, 0x80) == BU_REF_NOSAMPLE, "no sample"); }
    T(bu_otp_req(&b, &off, true, true, 11300, 0x81) == BU_REF_CHECK && bu_otp_req(&b, &off, true, true, 11300, 0x00) == BU_REF_CHECK, "check byte");
    T(bu_otp_req(&b, &off, true, true, 11300, 0x80) == BU_OK, "all gates pass");
    { bu_t g = b; g.chk_bad = true; T(bu_otp_req(&g, &off, true, true, 11300, 0x80) == BU_REF_CUT, "OTP never after a cut-short check"); }
    { bu_t g = b; g.sim_ok = false; T(bu_otp_req(&g, &off, true, true, 11300, 0x80) == BU_REF_STIFF, "OTP needs the rise check (pcb)"); }
    b.on = BU_LED; T(bu_otp_req(&b, &off, true, true, 11300, 0x80) == BU_REF_BUSY, "not with an output on"); b.on = BU_NONE;
    bu_mark_id(&b, 0); T(bu_otp_req(&b, &off, true, true, 11300, 0x80) == BU_REF_NO_ID, "a later bad id read clears it");
    for (int r = 0; r < BU_RES_N; r++) T(bu_res_name((bu_res_t)r) && strlen(bu_res_name((bu_res_t)r)) > 1, "names");
    T(!strcmp(bu_res_name(BU_RES_N), "?"), "name out of range");
    /* scripted-step windows */
    T(bu_win(12, "TH1301 mV") && bu_pass(bu_win(12, "TH1301 mV"), 770) && !bu_pass(bu_win(12, "TH1301 mV"), 801) && bu_pass(bu_win(12, "TH1301 mV"), 740), "TH1301 0.77 +- 0.03");
    T(bu_pass(bu_win(12, "NTC4 mV"), 790) && !bu_pass(bu_win(12, "NTC5 mV"), 749), "NTC4/5 0.77 +- 0.02");
    T(bu_pass(bu_win(12, "BQ TS1 0.1C"), 226) && !bu_pass(bu_win(12, "BQ TS3 0.1C"), 247) && !bu_pass(bu_win(12, "BQ DFETOFF 0.1C"), 205), "BQ 22.6 +- 2 C");
    { bu_line_t l; T(bu_parse("ntc 215", &l) && l.c == BU_C_NTC && l.val == 215 && bu_parse("ntc", &l) && l.c == BU_C_NTC && !l.val && bu_parse("ntc 50", &l) && bu_parse("ntc 400", &l), "ntc with a room temperature"); T(!bu_parse("ntc 49", &l) && !bu_parse("ntc 401", &l) && !bu_parse("ntc 21.5", &l) && !bu_parse("ntc x", &l), "ntc: no room temperature"); }
    T(bu_win(14, "LOAD+ below B+ at 500 ms mV")->stop && !bu_pass(bu_win(14, "LOAD+ below B+ at 500 ms mV"), 1001), "step 14 stops");
    T(bu_pass(bu_win(7, "device number"), 0x7695) && !bu_pass(bu_win(7, "device number"), 0x7694) && bu_win(7, "device number")->stop, "step 7");
    T(bu_pass(bu_win(16, "AC_SENSE ADC mV at 14.6 V"), 1020) && !bu_pass(bu_win(16, "AC_SENSE ADC mV at 14.6 V"), 1072) && bu_pass(bu_win(16, "AC_SENSE ADC mV at 7.3 V"), 510) && !bu_pass(bu_win(16, "AC_SENSE ADC mV at 7.3 V"), 1020) && !bu_pass(bu_win(16, "AC_SENSE ADC mV at 0 V"), 51), "step 16 three points (pcb)");
    T(!bu_win(12, "nothing") && !bu_pass(NULL, 0) && BU_WIN_N == 12, "unknown window");
    { static const char *const H[CR_N] = {"abort", "loop", "cs0", "cs1", "core", "restart", "ota"}; char s[40]; bu_line_t l;   /* reset test (runtime-safety.md 11) */
      for (int i = 0; i < CR_N; i++) { snprintf(s, sizeof s, "crash %s gv14", H[i]); T(bu_parse(s, &l) && l.c == BU_C_CRASH && l.n == i && l.out == BU_GV14, s); }
      T(bu_parse("crash cs1 rly", &l) && l.out == BU_RLY && bu_parse("crash core pre", &l) && l.out == BU_PRE, "crash outputs");
      T(!bu_parse("crash", &l) && !bu_parse("crash abort", &l) && !bu_parse("crash boom gv14", &l) && !bu_parse("crash abort led", &l) && !bu_parse("crash abort gv14 x", &l), "crash needs a known way and an output"); }
    { bu_line_t l; T(bu_parse("shunt rate", &l) && l.c == BU_C_SHUNT_RATE && l.n == 10, "shunt rate: 10 min"); T(bu_parse("shunt rate 1", &l) && l.n == 1 && bu_parse("shunt rate 60", &l) && l.n == 60, "1 to 60");
      static const char *const B[] = {"shunt rate 0", "shunt rate 61", "shunt rate x", "shunt rate 5x", "shunt rate -3"}; for (int i = 0; i < 5; i++) T(bu_parse(B[i], &l) && l.c == BU_C_SHUNT_RATE && !l.n, B[i]);
      T(!bu_parse("shunt rat", &l) && bu_parse("shunt", &l) && l.c == BU_C_SHUNT, "shunt alone stays"); }
    T(bu_hwd_ok(false, 0, 60, 0) && bu_hwd_ok(true, 2, 2, 0), "HWD: the values of each build");
    T(!bu_hwd_ok(false, 2, 60, 0) && !bu_hwd_ok(false, 0, 2, 0) && !bu_hwd_ok(false, 0, 60, 1) && !bu_hwd_ok(true, 0, 2, 0) && !bu_hwd_ok(true, 2, 60, 0) && !bu_hwd_ok(true, 2, 2, 1) && !bu_hwd_ok(true, 6, 2, 0), "HWD: one of them wrong");
    T(!bu_hwd_ok(false, -1, 60, 0) && !bu_hwd_ok(false, 0, -1, 0) && !bu_hwd_ok(false, 0, 60, -1), "HWD: one not read"); { bu_line_t l; T(bu_parse("bq hwd", &l) && l.c == BU_C_HWD && !bu_parse("bq hwd x", &l), "bq hwd"); }
    { bu_line_t l; T(bu_parse("shut time", &l) && l.c == BU_C_SHUT_TIME && !l.n && bu_parse("shut reg2off", &l) && l.c == BU_C_SHUT_TIME && l.n == 1 && bu_parse("shut", &l) && l.c == BU_C_SHUT && !bu_parse("shut time 5", &l), "shut time, shut reg2off"); }
    printf("bringup: %d checks, %d failures\n", n, fails); return fails != 0;
}
