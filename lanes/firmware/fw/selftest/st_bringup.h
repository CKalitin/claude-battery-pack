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
#define BU_SIM_RISE_MV  500      /* balance cell 1; behind the 4 × 1 kΩ simulator (20 Ω in each sense lead, 28 Ω switch) cells 3 and 4 each go from B+/4 to 0.326 B+ (12.8 V: 3.20 -> 4.18 V; 11.3 V: 2.83 -> 3.69 V);
                                    real cells move < 10 mV. Both must rise this much within 2 s. Not cells 1 and 2: the BQ pauses balancing cell 1 while it measures cell 1 or its neighbour (TRM 10.2, p. 87).
                                    A COV trip proves nothing: a broken sense wire on real cells trips it too. One broken wire can't lift cells 3 and 4 both */
/* Any enabled protection alert stops balancing at once (TRM 10.1, p. 87; 10.2 reads otherwise ⚠️), and COV is 72 (3.64 V) after OTP or `bq ram`: the check raises it in RAM and puts it back */
#define BU_COV_ADDR  0x9278      /* COV Threshold, 1 byte, 50.6 mV steps */
#define BU_COV_OTP   72
#define BU_COV_BLANK 86          /* TRM default, 4.35 V */
#define BU_COV_CHECK 90          /* 4.55 V: over 0.326 B+ up to 13.9 V */
#define BU_OTP_BP_LO_MV 10000    /* §7.1: 10-12 V on BAT and VC16 */
#define BU_OTP_BP_HI_MV 12000
#define BU_DEVICE_NO    0x7695   /* ⚠️ bringup 7 */
/* `out gv14` (and `crash ... gv14`): LOAD+ must be up, or the contactor closes onto an empty bus. Lower limit and lowest stack as the core (PC_PRE_DONE_GAP_MV, PC_MIN_STACK_MV).
   Upper limit: the PACK pin and the stack reading are each ± 0.5 V (SLUSE13B 7.3), so an equal LOAD+ can read 1.0 V high. An outside source is caught for certain above B+ + 2 V, with exact readings above B+ + 1 V */
#define BU_BUS_GAP_MV   1000
#define BU_BUS_OVER_MV  1000
#define BU_BUS_MIN_MV   10500    /* also: a BQ that has measured nothing yet reads 0 for both */
#define BU_PRE_MAX_MV   1000     /* `pre` starts only below this: with the 1 kΩ lead in, or a charged bank, step 14 would pass without Q901 */
#define BU_REG2_OFF_MS  30       /* REG2 off to the output: REG2 must have fallen, or the step 11 load switches on */
typedef enum { BU_REG2_NONE = 0, BU_REG2_ON, BU_REG2_OFF } bu_reg2_t;   /* what the user last asked for with `reg2 on/off` */
typedef struct { bool sample_ok, alert; int cell_mv[4], stack_mv, load_mv; bool bus_fresh; } bu_in_t;   /* alert = ALERT pin low. bus_fresh: stack_mv and load_mv were scanned after the command (bu_bus_read); every ordinary sample clears it */
typedef struct { bu_out_t on; uint32_t on_t, pre_off_t; bool pre_used, id_ok, ram_ok, sim_ok, full_ok, no_wd, chk_bad; bu_reg2_t reg2; } bu_t;   /* sim_ok: latched until a BQ reset (bu_sim_clear). no_wd: the time-limit backstop is missing, no output may switch on.
   chk_bad: a simulator check was cut short or the COV threshold is not known to be back: no proof and no output until a BQ reset. chk_bad and reg2 end when a POR is seen */
typedef enum { BU_OK = 0, BU_REF_NOSAMPLE, BU_REF_ALERT, BU_REF_CELLS, BU_REF_BUSY, BU_REF_COOL, BU_REF_BAD,
               BU_REF_BUILD, BU_REF_NO_ID, BU_REF_NO_RAM, BU_REF_CONFIRM, BU_REF_BPLUS, BU_REF_CHECK, BU_REF_STIFF, BU_REF_SEC, BU_REF_BUS, BU_REF_WD, BU_REF_CUT, BU_REF_REG2, BU_REF_LOAD, BU_REF_HWD, BU_RES_N } bu_res_t;
typedef enum { BU_C_BAD = 0, BU_C_IN, BU_C_ADC, BU_C_BQ_ID, BU_C_BQ_RAM, BU_C_BQ_ST, BU_C_OTP_CHECK, BU_C_OTP_WRITE, BU_C_REG2WRONG,
               BU_C_REG2_ON, BU_C_REG2_OFF, BU_C_OUT, BU_C_PRE, BU_C_LED_ON, BU_C_LED_OFF, BU_C_NTC, BU_C_TEST, BU_C_AC, BU_C_INV,
               BU_C_SHUNT, BU_C_IMD, BU_C_OFF, BU_C_STOP, BU_C_RD, BU_C_CAL_SHOW, BU_C_CAL_SET, BU_C_CAL_CLEAR, BU_C_CRASH, BU_C_SHUT, BU_C_CFGUP, BU_C_SHUNT_RATE, BU_C_HWD, BU_C_SHUT_TIME } bu_cmd_t;   /* shut time: n = 0, shut reg2off: n = 1. shunt rate [minutes]: n = 1 to 60, 10 if left out, 0 = not a number in that range. rd <hex>: raw 16-bit BQ data-memory read (debug, pcb) */
/* crash <how> <gv14|rly|pre>: n = how (only in the reset-test build, runtime-safety.md §11) */
typedef enum { CR_ABORT = 0, CR_LOOP, CR_CS0, CR_CS1, CR_CORE, CR_RESTART, CR_OTA, CR_N } bu_crash_t;
typedef struct { bu_cmd_t c; bu_out_t out; int n; bool otp_confirm; char name[16]; long val; } bu_line_t;   /* name, val: cal commands */
void bu_init(bu_t *b);
bool bu_parse(const char *line, bu_line_t *l);                         /* false = unknown command (c = BU_C_BAD) */
bu_res_t bu_safe(const bu_in_t *in);                                   /* rule 4 voltages, ALERT, sample (also every 10 ms while an output runs) */
bu_res_t bu_gate(const bu_t *b, const bu_in_t *in);                    /* rule 4 in full: bu_safe + the latched simulator check; every output, REG2, RAM and test command */
void bu_sim_mark(bu_t *b, const int rise_mv[2]);                      /* the rise check result: cells 3 and 4 (-1 = not read) */
bool bu_cov_known(int v);                                              /* a COV threshold this console may find: OTP table or blank */
void bu_sim_clear(bu_t *b);                                            /* a BQ reset (Battery Status POR) or a lost link: check again */
bool bu_link(bu_t *b, bool sample_ok, bool bs_ok, int bs);             /* after every sample. bs = Battery Status 0x12. Clears the proof on a lost sample, an unreadable 0x12 or POR; true = something was cleared */
bool bu_cfg_held(bu_t *b, bool bs_ok, int bs);                         /* just before CONFIG_UPDATE is left, which clears POR: still inside and no reset since? If not, clears the proof and returns false */
#define BU_WAKE_MS 1500                                                 /* SLEEP_DISABLE to the baseline of the simulator check: new data can take about 1 s (TRM 7.3) */
bool bu_awake(bool bs_ok, int bs);                                     /* Battery Status 0x12 after that wait: measuring at full rate and staying so (SLEEP and SLEEP_EN 0), not in CONFIG_UPDATE, no reset */
void bu_bus_read(bu_in_t *in, bool bs_ok, int bs);                     /* a sample taken a full PACK scan after the command: fresh only if the BQ is measuring (not CONFIG_UPDATE, not SLEEP: 5 s between readings) */
bool bu_bus_ok(const bu_in_t *in);                                     /* B+ - 1 V <= LOAD+ <= B+ + 1 V, both fresh */
bool bu_pre_empty(const bu_in_t *in);                                  /* fresh LOAD+ under 1 V */
bu_res_t bu_out_req(bu_t *b, bu_out_t o, const bu_in_t *in, uint32_t now_ms);   /* BU_OK = o is now on, until its cap */
bu_out_t bu_tick(bu_t *b, const bu_in_t *in, uint32_t now_ms);          /* every 10 ms: the one output allowed on */
void bu_off(bu_t *b, uint32_t now_ms);                                  /* `stop`, or any fault in the glue */
uint32_t bu_cap_ms(bu_out_t o);
int bu_inv_n(int n);                                                    /* step 17 pulse count, clamped to 1..1000 */
bu_res_t bu_otp_req(const bu_t *b, const bu_in_t *in, bool otp_build, bool confirmed, int bplus_mv, int check_byte0);   /* rule 5, in order */
void bu_mark_id(bu_t *b, int device_no);                               /* step 7 result: OTP needs 0x7695 this power-up */
void bu_mark_ram(bu_t *b, bool all_rows_read_back);
void bu_mark_sec(bu_t *b, int sec);                                    /* Battery Status SEC1:0 (TRM 12.2.16): 1 = FULLACCESS; data memory and OTP need it (pcb) */                    /* step 8 result: OTP needs a full RAM trial this power-up */
/* BQ host watchdog (bq76952.md 7.4). The OTP write burns what stands in the BQ's RAM, and `bq ram` of the normal table does not put 0x92B2 back after `bq hwd`:
   so all three must read as this build intends before `otp check` and `otp write`. -1 = not read */
#define BU_HWD_EN  0x9263u                                                  /* Enabled Protections C: 0x02 = HWDF */
#define BU_HWD_S   0x92B2u                                                  /* HWD Delay, 2 bytes, s */
#define BU_HWD_REG 0x9238u                                                  /* HWD Regulator Options: anything but 0 could switch REG1, and so the ESP32, off (TRM 5.2.16) */
bool bu_hwd_ok(bool hwd_build, int en, int s, int reg);
const char *bu_res_name(bu_res_t r);
/* Scripted steps (pcb 2026-12-16): every measured value is judged against bringup.md's window; a FAIL in a "stop" step ends the run */
typedef struct { int step; const char *what; int lo, hi; bool stop; } bu_win_t;
extern const bu_win_t BU_WIN[]; extern const int BU_WIN_N;
const bu_win_t *bu_win(int step, const char *what);                     /* NULL = no window for it */
bool bu_pass(const bu_win_t *w, int v);                                 /* lo <= v <= hi */
#endif
