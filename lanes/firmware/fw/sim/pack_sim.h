/* Whole-pack simulator for host tests (plan phase 2). Time-stepped at 1 ms.
 * Implements the self-test HAL (st_hal_t) so selftest.c runs unchanged, and exposes the physics for the runtime safety core (phase 3).
 * It models the spec and pcb's design docs, not a measured board: every constant marked SIM-TBD is a guess to replace with bench data.
 * Not safety evidence on its own (same author as the code under test). */
#ifndef PACK_SIM_H
#define PACK_SIM_H
#include "../selftest/selftest.h"

/* fault injection: 0 = healthy, FET_OPEN = never conducts, FET_SHORT = always conducts */
enum { FET_OK = 0, FET_OPEN = 1, FET_SHORT = 2 };

typedef struct {
    /* ---- injected faults ---- */
    int q801, q802;                 /* GV14 upper (ESP32) / lower (BQ DDSG) FET */
    int qr1, qr2;                   /* charger relay upper / lower FET */
    int q901, q902;                 /* precharge P-FETs; q902 is the AC-coupled pump channel */
    int pump_delay_ms;              /* charge-pump turn-on delay: Q902 conducts only this long after a burst starts (gate-button review MAJOR 2; bench 16a) */
    int pump_dc_coupled;            /* AC coupling capacitor shorted: a static pump level conducts */
    int gv14_coil_open, gv14_welded, rly_coil_open;
    int loadp_bleed;                /* D2: 100 k from the PACK node (board side of F202) to GND, rev C hand-fit (pcb 2026-12-03) */
    int load_fuse_open;             /* F202 open: LOAD+ capacitance disconnected from the precharge node */
    int inv_fuse_open;              /* 50 A inverter fuse blown: LOAD+ is tapped after it, so it sees only the inverter side (load_cap_f, load_bleed_ohm, bus_idle_a), never the contactor */
    int bq_silent;                  /* SPI reads fail */
    int otp_reg12;                  /* 0xFD healthy; 0x0D = programmed before 2026-11-30 */
    int shunt_silent;
    int k1101_fitted;               /* rev C ships without it (PCB-19) */
    int ntc_open[6];

    /* ---- environment ---- */
    double cell_soc[4];             /* 0..1 per series group (2P) */
    double cell_temp_c[4];
    double board_temp_c;
    double load_a;                  /* demanded discharge current when the bus is up, A (+ = discharge) */
    double load_cap_f;              /* bus capacitance on LOAD+, F (SIM-TBD, pcb: <= 4.7 mF) */
    double load_bleed_ohm;          /* LOAD+ bleed with the contactor open, ohm (SIM-TBD) */
    double bus_idle_a;              /* current the load (inverter idle) draws from LOAD+ while the contactor is open, A (SIM-TBD, default 0) */
    int ac_present;
    int button;

    /* ---- state (read-only for tests) ---- */
    uint32_t now_ms;
    uint8_t out;                    /* st_out_t bits currently driven */
    int inv_on;                     /* latching relay state: 1 = inverter remote "on" (contact open) */
    int reg2_on;
    double load_v;                  /* true LOAD+ */
    double pack_v;
    double current_a;               /* true pack current, + = discharge */
    int gv14_closed, rly_closed, gv14_closes;
    int gv14_coil_ms, gv14_release_ms;
    int ddsg_high, dchg_high, alert_low;
    int gpo_mode;                   /* DDSG/DCHG configured as GPO (low unless commanded) after a pulse, until gpo_restore: as hal_esp does */
    double bq_pack_scan_v;          /* PACK as last scanned by the BQ (every 189 ms) */
    uint32_t bq_fault_bits;         /* simulated Safety Status: bit0 CUV, bit1 COV, bit2 OTC, bit3 OTD, bit4 UTC, bit5 UTD */
    int cuv_ms, cov_ms, shutdown_ms;
    uint32_t pump_until_ms, pump_start_ms;
    int shutdown;                   /* BQ in SHUTDOWN: board unpowered */
    int r911_mj;                    /* precharge resistor energy, mJ */
    int pulses, max_pulse_us;       /* evidence: every RMT pulse the code asked for */
} pack_sim_t;

void sim_init(pack_sim_t *s);                    /* healthy pack, 50 % SOC, 25 C, nothing driven */
void sim_step(pack_sim_t *s, int ms);            /* advance physics */
double sim_cell_v(const pack_sim_t *s, int i);   /* terminal voltage of group i under the present current */
st_hal_t sim_hal(pack_sim_t *s);                 /* HAL for selftest.c and the runtime core */
#endif
