/* pc_live_json: prints one body per case, one per line; test_live.py checks each parses and has the fields web/api.md promises. */
#include "../core/pc_soc.h"
#include <stdio.h>
#include <string.h>
#include "../core/pc_live.h"
#include "../core/pc_res.h"
#include "../core/pc_ledger.h"
int main(void) {
    static char b[2048]; pc_t p; pc_init(&p);
    pc_in_t in = {.now_ms = 12345, .sample_ok = true, .stack_mv = 13205, .load_mv = 13205, .shunt_ok = true, .current_ma = -12400, .cell_mv = {3301, 3299, 3304, 3301},
                  .cell_dc = {241, -15, PC_T_BAD, -5, 240}, .board_dc = 312, .soc_pct = -1, .ac_sense = true};
    static pc_soc_t soc; pc_soc_init(&soc); pc_soc_step(&soc, 100, true, -12400, true, true, 3600); pc_soc_step(&soc, 200, true, -12400, false, true, 3300);   /* anchored at full */
    pc_live_extra_t x = {.outs = OUT_GV14_EN | OUT_CHG_RLY_EN, .st_pass = true, .soc = &soc};
    p.state = PC_CLOSED; p.chg_on = true; pc_live_json(&p, &in, &x, b, sizeof b); puts(b);
    p.state = PC_FAULT; p.fault = E_TEMP; p.why = "quote \" backslash \\ newline \n <img src=x onerror=alert(1)>"; p.t_state = 9000; x.outs = 0;
    x.air_cal = true; x.air_off_dc = -85; x.cal_mask = 5; x.cal_rejected = true; x.bal_mask = 0x9; static pc_res_t rs; pc_res_init(&rs); rs.events = 9; rs.r_uohm[0] = 400; rs.r_uohm[1] = 820; rs.r_uohm[2] = 390; rs.r_uohm[3] = 410; x.res = &rs; static pc_ledger_blob_t lb = {.version = 1, .in_mwh = 136000, .out_mwh = 1300000, .in_mas = 36000000, .out_mas = 360000000}; x.ledger = &lb; x.idle_left_s = 240; x.idle_warn = true; x.ntc_spread_dc = 134; x.ctl = true; x.can_clear = true; pc_live_json(&p, &in, &x, b, sizeof b); puts(b);
    pc_init(&p); in.sample_ok = false; in.shunt_ok = false; x.st_latched = true; x.st_fault = E_SPI; x.st_pass = false; x.st_first = "B1a"; x.can_clear = false; x.ctl_why = "a self-test is running";
    pc_live_json(&p, &in, &x, b, sizeof b); puts(b);
    { pc_t q; pc_init(&q); q.ever_opened = true; q.t_last_open = 0; pc_in_t w = in; w.sample_ok = true; w.stack_mv = 13200; w.load_mv = 13100; pc_live_extra_t y = {0};
      w.now_ms = 16u * 60000u; pc_live_json(&q, &w, &y, b, sizeof b); puts(b);      /* weld suspect: held 16 min after the open */
      w.now_ms = 14u * 60000u; pc_live_json(&q, &w, &y, b, sizeof b); puts(b);      /* 14 min: not yet */
      w.now_ms = 16u * 60000u; w.load_mv = 9000; pc_live_json(&q, &w, &y, b, sizeof b); puts(b);      /* decayed: none */
      w.load_mv = 14400; pc_live_json(&q, &w, &y, b, sizeof b); puts(b); }   /* a source above B+: warns */
    char small[40]; size_t need = pc_live_json(&p, &in, &x, small, sizeof small); printf("TRUNC %zu %zu\n", need, strlen(small));
    { pc_t q; pc_init(&q); q.state = PC_FAULT; q.fault = E_OC; q.why = "over current"; pc_live_extra_t y = {.st_latched = true, .st_fault = E_BOOT}; pc_live_json(&q, &in, &y, b, sizeof b); puts(b); }   /* both latches */
    { pc_t q; pc_init(&q); pc_live_extra_t y = {.last_fault = E_DROP}; const st_code_t c[] = {E_DROP, E_CLOSE, E_SPI}; for (int i = 0; i < 3; i++) { y.last_fault = c[i]; pc_live_json(&q, &in, &y, b, sizeof b); puts(b); }
      y.st_latched = true; y.st_fault = E_BQ; pc_live_json(&q, &in, &y, b, sizeof b); puts(b); y.st_latched = false; q.state = PC_FAULT; q.fault = E_OC; pc_live_json(&q, &in, &y, b, sizeof b); puts(b); }   /* last fault: named, never next to a latched one */
    { pc_in_t w = in; w.sample_ok = true; w.stack_mv = 13200; w.load_mv = 13100; w.now_ms = 16u * 60000u; pc_live_extra_t y = {0}; pc_t q; printf("LIVE");   /* output_live, contactor: closed, open, E_WELD, E_X2, E_OC, self-test E_X2, self-test E_SPI, weld warning, 14 min */
#define L1 do { pc_live_json(&q, &w, &y, b, sizeof b); printf(" %d%d", strstr(b, "\"output_live\":true") != NULL, strstr(b, "\"contactor\":true") != NULL); } while (0)
      pc_init(&q); q.state = PC_CLOSED; y.outs = OUT_GV14_EN; L1; pc_init(&q); y.outs = 0; L1;
      q.state = PC_FAULT; q.why = "x"; const st_code_t c[] = {E_WELD, E_X2, E_OC}; for (int i = 0; i < 3; i++) { q.fault = c[i]; L1; }
      pc_init(&q); y.st_latched = true; y.st_fault = E_X2; L1; y.st_fault = E_SPI; L1; y.st_latched = false; q.ever_opened = true; L1; w.now_ms = 14u * 60000u; L1; puts(""); }
    /* the reading is lost after LOAD+ was seen up: the warning stays. Each step: core state, minutes since the open, reading there, LOAD+; the control loop calls pc_weld_wait every pass */
    { pc_in_t w = in; w.stack_mv = 13200; pc_live_extra_t y = {0}; pc_t q; pc_init(&q); q.ever_opened = true; printf("LOST");
      static const struct { pc_state_t st; int min; bool ok; int load; } V[] = {{PC_READY, 5, true, 13100}, {PC_READY, 16, false, 0}, {PC_READY, 17, true, 13100}, {PC_FAULT, 18, false, 0}, {PC_READY, 19, true, 9000}, {PC_READY, 20, false, 0},
          {PC_READY, 21, true, 13100}, {PC_CLOSED, 22, true, 13100}, {PC_READY, 23, false, 0}, {PC_READY, 24, true, 13100}, {PC_READY, 25, false, 0}, {PC_READY, 14, false, 0}};
      for (size_t i = 0; i < sizeof V / sizeof *V; i++) { q.state = V[i].st; q.fault = E_OC; q.why = "x"; w.now_ms = (uint32_t)V[i].min * 60000u; w.sample_ok = V[i].ok; w.load_mv = V[i].load; const bool wait = pc_weld_wait(&q, &w); pc_live_json(&q, &w, &y, b, sizeof b);
          printf(" %d%d%d%d", strstr(b, "welded") != NULL, strstr(b, "\"output_live\":true") != NULL, wait, strstr(b, "at the last reading") != NULL); } puts(""); }
    return 0;
}
