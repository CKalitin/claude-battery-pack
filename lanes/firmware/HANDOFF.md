# Firmware handoff (2026-12-19)

**Goal:** all firmware (safety-critical included) and the web dashboard for the battery pack.
**Now:** building website control: close, open, clear a fault (decisions.md D7, D8). Everything else that can be done without the bench is built and reviewed.
**Exact next step:** spec, code, host tests and a fresh review for website control (fw/spec/web-control.md). After that, the bench list in README §0, once there is hardware on the bench.

## Open threads
- FW-3 (dashboard): new version with the control buttons goes there when reviewed. FW-1 is closed.
- Auto-off (FW-4, closed, "1 hour"): the bench needs a 1 h no-load shunt log (may narrow the 500 mA band to 100-200 mA), the inverter burst period, and LED wake in the learning minute. See fw/spec/ask-autooff.md.
- OTA: the bench must show that esp_ota_end rejects wrong-key and unsigned images (fw/spec/ota.md).
- Also bench: LED orientation, power-up blue current and brightness; PC_PUMP_DELAY_MS, P3, weld time, shunt offset, IMD ratio.

## Running
No jobs or helpers.

## Where things are
- Decisions: decisions.md. Plan: plan.md. What exists: README.md. Code: fw/. Dashboard: web/.
- This repo is public: no vendor quotes, invoices, emails, drafts, makers' files, contact details or secrets.

## Builds and tests
- `heavy-run fw/esp/mkbuild.sh [off|on|bu]` builds into ~/.cache/bms-fw-build/ (PlatformIO in ~/.venvs/pio312). off = pack build with the core off, on = CONFIG_BMS_CORE_BENCH, bu = bring-up console with OTP.
- Signing key: only in ~/.config/bms-signing/. fw/esp/sign_fw.sh needs a venv with 'esptool<5' (the old one is gone; recreate it).
- Host tests: `make` in fw/selftest and in fw/sim, then run the test programs.

## Gotchas
- Shunt sign comes only from Kconfig BMS_SHUNT_SIGN. Calibration limits: shunt_off ±300 mA, gain ±3 %, rail_3v3 3300-3465 mV (a low rail would read the NTCs cold).
- ntc_off (board sensor TH1301 to box air) is display only, never fed to the safety core.
- Token lockout: 5 wrong = 60 s on both endpoints; a missing header is refused but not counted.
