/* Host-test model of the board: simulated time, the ESP-IDF calls (stub/ht_idf.h), the BQ76952, the shunt and the pack.
   The firmware is a shared object built from the real sources; tests see only pins, buses, contacts, the console and the website. See README.md. */
#ifndef HT_MODEL_H
#define HT_MODEL_H
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
/* compiled into every firmware object by build.py: what the build files say, so that a change there reaches the model */
typedef struct { bool wdt_en, wdt_panic, rollback, wdt_idle; int wdt_ms; const char *wraps; char *noinit0, *noinit1; const char *variant; } ht_cfg_t;
extern int64_t T;                                          /* simulated time, us, since the scenario began */
#define MS 1000LL
#define SEC 1000000LL

/* Things that switch: watched all the time, with exact times */
typedef enum { S_GV14_EN, S_CHG_RLY, S_PRE_EN1, S_RST_SHUT, S_INV_SET, S_INV_RESET, S_LED_EN,      /* pins */
               S_COIL, S_CONTACT, S_RLY_COIL, S_RELAY, S_PRE_CUR, S_DDSG, S_DCHG, S_ALERT, S_PUMP, S_BALANCE, S_N } sig_id;   /* S_COIL: both FETs of the GV14 coil conduct; S_CONTACT: contacts made; S_PRE_CUR: precharge pair conducts; S_ALERT: line low */
typedef struct { bool on; int64_t t_on, t_off; int n_on; int64_t max_on; } line_t;     /* max_on: longest finished on-time, us */
extern line_t sig[S_N];
extern const char *const SIG_NAME[S_N];
bool pullups(bool take);                                    /* the four inputs without an external pull-up have the chip's own (rs R2); take: switch them off */
void sig_reset(void);                                      /* counts and longest times start again; states and times stay */

typedef struct {
    /* pack: set by the test */
    double ocv[4], r_cell, cell_c[5], board_c;             /* mV, mohm per group, deg C (BQ TS1, TS3, DFETOFF, ESP NTC4, NTC5), TH1301 */
    bool ntc_open[6], ntc_short[6];
    double cap_f, bleed_ohm, load_a, ext_a, charger_mv; bool cc_always; /* bus capacitance; load current with the bus over 9 V; ext_a: another source charging through LOAD+ */
    bool ac, usb, button, f202_open, simulator;            /* simulator: four 1 k resistors instead of cells (bring-up) */
    double charger_a, ac_fixed_mv; bool sh_oc;             /* ac_fixed_mv > 0: AC_SENSE at J6-3 stuck at this voltage */
    /* parts that fail: 0 good, 1 shorted, -1 open */
    int q801, q802, qr1, qr2, q901, q902; bool gv14_weld, rly_weld, coil_open, rly_coil_open, pump_dc, led_short, k1101_absent, gv14_stuck_open, reg2_to_5v, reg12_reload, reg2_ignored, rmt_no_static, gpo_fail;     /* rmt_no_static: the driver refuses the pump's static level; gpo_fail: with REG2 off the BQ doesn't take the commands for its two FET pins */
    /* BQ */
    bool bq_silent; int bq_crc_every, bq_crc_burst; bool bq_echo; bool adc_fail[10]; uint8_t force_ss[3]; bool dm_stale, spi_hang, task_block;         /* task_block: app_main's task waits for ever (a deadlock); the idle task still runs */
    double stack_err, pack_err; int cell_blank; double cell_lie;   /* cell_lie: what cell 1 falsely reads, mV (0 = right). mV added to the BQ's stack and PACK readings (TI: up to +-500 each); cell_blank n > 0: cell n's register reads 0 */
    int bq_sub_us; bool bq_tries;     /* bq_sub_us > 0: time a subcommand takes to answer; bq_tries: every transaction works only at the fifth and last try */
    int bq_fail_reg, bq_drop_every;     /* bq_drop_every: the BQ misses every nth frame, so the next answer is the one before, with a good CRC; every nth frame has a bad CRC; the next bq_crc_burst frames all do; bq_fail_reg: this address never answers right */
    /* shunt */
    bool sh_dead, sh_echo, sh_crc; double sh_gain, sh_off_ma; int sh_sign;
    /* flash and web */
    int64_t nvs_erase_us; bool nvs_fail, nvs_open_fail, nvs_fail_lock, alert_stuck; int http_rate; bool wifi_fails, http_send_fails; bool img_bad; bool ota_pending_boot;
    /* state */
    double bus, i_pack, v[4], stack; bool relay, contact, esp_on; int boots; int reset_reason; double dv_close_max, r911_j, i_close; bool inv_on;   /* reset_reason: of the last start */
    struct { bool on, cfg, por, programmed, reg2, shut; int sec; uint8_t dm[0x400], otp[0x400], ss[3]; uint16_t alarm, enable; bool gpo_d, gpo_c; uint16_t bal; int64_t bal_until, bal_from; int otp_writes, resets, shutdowns, cfg_n; bool no_otp; int64_t heard, gap_max; int hwd_trips; } bq;   /* heard: the last good frame; gap_max: longest time without one while the ESP32 runs; hwd_trips: host watchdog */
    struct { int begins, writes, ends, aborts, set_boot, valid, rollback; uint32_t bytes; } ota;
    int restarts, panics, wdt_resets; int tick_phase_us;         /* app_main starts this long after a 10 ms tick: arbitrary on a real chip */
    int64_t t_trig;       /* t_trig: SH_NSS fell just before a crash test (rt build) */
} hw_t;
extern hw_t hw;
extern bool ht_verbose;

bool model_load(const char *so);                           /* the firmware object */
const char *model_variant(void);
void model_reset(void);                                    /* defaults: 3.30 V cells, 25 C, 4.7 mF and 2 kohm on the bus, BQ programmed, no AC */
void esp_power_on(void);                                   /* the start of everything: app_main in 0.3 s */
void run_us(int64_t us); void run_ms(int64_t ms); void run_s(double s);
int pin(int p);                                            /* the level at a pin now */
void pulse_button(int ms);
void bq_power_cycle(void); void bq_table(bool hwd);          /* what the OTP carries: bq76952.md 7.3, or 7.3 with 7.4. Before the start; model_reset gives each image its own */
void esp_reset_now(int reason, bool lose_pins);            /* a reset the firmware didn't ask for */
/* console */
bool said(const char *s); bool said_since(const char *s); void log_mark(void); const char *log_text(void);
void type(const char *line);                               /* bring-up console: one line and Enter */
/* website */
typedef struct { int status; char body[262144]; size_t n; bool done, ended_ok; } http_t;
extern http_t web;
void http_start(const char *method, const char *uri, const char *token, const char *body, size_t len);     /* body NULL: len bytes of 0xE9 */
int http(const char *method, const char *uri, const char *token, const char *body);     /* runs time until answered; the status code, 0 = no answer within 15 s */
bool json_get(const char *key, char *o, size_t n);         /* from web.body */
/* breaches of rules that hold in every scenario; allow() takes one out by its first words */
void allow(const char *what); const char *breach(void);
/* NVS */
bool nvs_put(const char *ns, const char *key, const void *v, size_t n); void nvs_del(const char *ns, const char *key);     /* hw.nvs_fail: writes are refused */ void *model_sym(const char *name);
extern int nvs_commits, flash_ops;
extern int64_t loop_gap_max;                               /* longest time between two watchdog feeds */
#endif
