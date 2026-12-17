# Firmware handoff (updated 2026-12-17)

## What I'm doing
Plan phase 8 (calibration, auth, sleep). Calibration store done and reviewed twice (st_cal, cal_nvs, bring-up `cal` commands, shunt correction, 3V3 rail for the ESP NTCs, box-air display). Token lockout on POST /selftest and /api/ota done and reviewed.
**Exact next step:** nothing bench-independent left. Done 2026-12-17: auto-off idle timer built and host-tested but off (core/pc_idle, Kconfig BMS_IDLE_OFF_MIN and BMS_IDLE_OPEN_MIN both 0); B2 cell-NTC spread per pcb rule (warn 10 K, fail 20 K) built and reviewed. mkbuild.sh now regenerates sdkconfig when a Kconfig default changes.

## Open threads
| Item | Waits on |
|---|---|
| FW-4 auto-off time (state `you`; recommendation B, 4 h) | Chris. On his answer: `issue decided FW-4 --quote …`, set BMS_IDLE_OFF_MIN to his pick and BMS_IDLE_OPEN_MIN to 10, rebuild all 3, then a fresh opus review of pc_idle and its main.c wiring (never reviewed yet). Note posted on FW-4: a short press opens a closed contactor (FW-2 B), so a load or the charger is the keep-alive |
| FW-1, FW-3 (state `review`) | Chris reading them; nothing to do |
| OTA: esp_ota_end must reject wrong-key and unsigned images | bench (spec/ota.md "Before /api/ota ships") |
| LED orientation (k0 j0 bottom-left), power-up blue current, brightness | bench |
| PC_PUMP_DELAY_MS, P3, weld time, shunt offset, IMD ratio | bench |

## Builds (gotcha)
- ESP builds now live on disk: `heavy-run fw/esp/mkbuild.sh [off|on|bu]` builds into ~/.cache/bms-fw-build/{off,on,bu} (Python 3.12 PlatformIO in ~/.venvs/pio312). The old /tmp scratch build folders were wiped in the 2026-12-17 /tmp clean-up (ops).
- Variants: off = core off (pack build), on = CONFIG_BMS_CORE_BENCH, bu = bring-up console with OTP.
- Signing: key only in ~/.config/bms-signing/ (mode 600); `esp/sign_fw.sh` needs espsecure from esptool<5 in a venv (the old one was in /tmp and is gone: recreate with `python3 -m venv <dir> && <dir>/bin/pip install 'esptool<5'`).
- Host tests: `cd fw/selftest && make && ./test_host` (184), test_ota 47, test_cal 28, test_bringup 94; `cd fw/sim && make` test_core 199, test_temp 19, test_led 31, test_live (python3 test_live.py, 15).
- A changed sdkconfig.defaults needs the generated sdkconfig.bms deleted (mkbuild.sh does this).

## Running jobs, helpers, crons
- Session cron: the checkpoint prompt (requests.md "checkpoint" row); recreate it after a restart.
- No helpers running.

## Decisions and rules worth keeping
- Safety logic: spec, host tests and an independent fresh reviewer before calling it done.
- Shunt sign comes only from Kconfig BMS_SHUNT_SIGN (cal field dropped, blob v2). Cal ranges: shunt_off ±300 mA, gain ±3 %, rail_3v3 3300–3465 mV (a low rail would read NTCs cold).
- ntc_off (board sensor TH1301 to box air) is display only, never fed to the safety core.
- Token lockout: 5 wrong = 60 s on both endpoints; a missing header is refused but not counted.

## Files sent to Chris in the last day
None.
