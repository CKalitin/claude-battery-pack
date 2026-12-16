/* Bring-up console: the portable gating core (spec: fw/spec/bringup-fw.md, rules 1-5). The ESP glue parses a typed line with
   bu_parse, asks bu_out_req / bu_otp_req before touching any output or the OTP, and calls bu_tick every 10 ms: whatever
   bu_tick returns is the only output allowed on, and BU_NONE means everything low. Nothing here touches hardware. */
#ifndef ST_BRINGUP_H
#define ST_BRINGUP_H
#include <stdbool.h>
#include <stdint.h>
typedef enum { BU_NONE = 0, BU_PRE, BU_GV14, BU_RLY, BU_LED, BU_OUT_N } bu_out_t;
#define BU_CAP_PRE_MS   500      /* R911 21 W if steady (bringup 14) */
#define BU_COOL_PRE_MS  10000    /* off this long before the next precharge burst */
#define BU_CAP_GV14_MS  5000     /* 12 Ω test load (bringup 15) */
#define BU_CAP_RLY_MS   5000     /* 91 Ω load (bringup 16) */
#define BU_CAP_LED_MS   10000    /* 1 A test resistor (bringup 18) */
#define BU_CELL_FIT_MV  3700     /* ⚠️ pcb to confirm: any "cell" above this = real cells, not the 1 kΩ simulator (3.2 V) */
#define BU_STACK_FIT_MV 14000    /* ⚠️ pcb to confirm */
#define BU_BAL_DROP_MV  100      /* ⚠️ pcb 2026-12-16: cell 1 balanced ~1 s drops a lot behind the 1 kΩ simulator, < ~10 mV on a real cell.
                                    Below this drop (or not measured, -1) = real cells or unknown: refused. Re-measured before every gated command */
#define BU_OTP_BP_LO_MV 10000    /* §7.1: 10-12 V on BAT and VC16 */
#define BU_OTP_BP_HI_MV 12000
#define BU_DEVICE_NO    0x7695   /* ⚠️ bringup 7 */
typedef struct { bool sample_ok, alert; int cell_mv[4], stack_mv, bal_drop_mv; } bu_in_t;   /* alert = ALERT pin low; bal_drop_mv: cell 1 drop with balancing on ~1 s, -1 = not measured */
typedef struct { bu_out_t on; uint32_t on_t, pre_off_t; bool pre_used, id_ok, ram_ok; } bu_t;
typedef enum { BU_OK = 0, BU_REF_NOSAMPLE, BU_REF_ALERT, BU_REF_CELLS, BU_REF_BUSY, BU_REF_COOL, BU_REF_BAD,
               BU_REF_BUILD, BU_REF_NO_ID, BU_REF_NO_RAM, BU_REF_CONFIRM, BU_REF_BPLUS, BU_REF_CHECK, BU_REF_STIFF, BU_RES_N } bu_res_t;
typedef enum { BU_C_BAD = 0, BU_C_IN, BU_C_ADC, BU_C_BQ_ID, BU_C_BQ_RAM, BU_C_BQ_ST, BU_C_OTP_CHECK, BU_C_OTP_WRITE, BU_C_REG2WRONG,
               BU_C_REG2_ON, BU_C_REG2_OFF, BU_C_OUT, BU_C_PRE, BU_C_LED_ON, BU_C_LED_OFF, BU_C_NTC, BU_C_TEST, BU_C_AC, BU_C_INV,
               BU_C_SHUNT, BU_C_IMD, BU_C_OFF, BU_C_STOP, BU_C_RD } bu_cmd_t;   /* rd <hex>: raw 16-bit BQ data-memory read (debug, pcb) */
typedef struct { bu_cmd_t c; bu_out_t out; int n; bool otp_confirm; } bu_line_t;
void bu_init(bu_t *b);
bool bu_parse(const char *line, bu_line_t *l);                         /* false = unknown command (c = BU_C_BAD) */
bu_res_t bu_safe(const bu_in_t *in);                                   /* rule 4: needed for every output and REG2 command (fresh balancing drop) */
bu_res_t bu_out_req(bu_t *b, bu_out_t o, const bu_in_t *in, uint32_t now_ms);   /* BU_OK = o is now on, until its cap */
bu_out_t bu_tick(bu_t *b, const bu_in_t *in, uint32_t now_ms);          /* every 10 ms: the one output allowed on */
void bu_off(bu_t *b, uint32_t now_ms);                                  /* `stop`, or any fault in the glue */
uint32_t bu_cap_ms(bu_out_t o);
int bu_inv_n(int n);                                                    /* step 17 pulse count, clamped to 1..1000 */
bu_res_t bu_otp_req(const bu_t *b, const bu_in_t *in, bool otp_build, bool confirmed, int bplus_mv, int check_byte0);   /* rule 5, in order */
void bu_mark_id(bu_t *b, int device_no);                               /* step 7 result: OTP needs 0x7695 this power-up */
void bu_mark_ram(bu_t *b, bool all_rows_read_back);                    /* step 8 result: OTP needs a full RAM trial this power-up */
const char *bu_res_name(bu_res_t r);
/* Scripted steps (pcb 2026-12-16): every measured value is judged against bringup.md's window; a FAIL in a "stop" step ends the run */
typedef struct { int step; const char *what; int lo, hi; bool stop; } bu_win_t;
extern const bu_win_t BU_WIN[]; extern const int BU_WIN_N;
const bu_win_t *bu_win(int step, const char *what);                     /* NULL = no window for it */
bool bu_pass(const bu_win_t *w, int v);                                 /* lo <= v <= hi */
#endif
