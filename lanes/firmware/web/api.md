# Telemetry API (draft 0, 2026-12-03)

Served by the ESP32 soft-AP at `http://192.168.4.1`. Read-only, apart from `POST /selftest`, `POST /api/ota` and `POST /api/control/*`. All need header `X-BMS-Token` (the build's service token, CONFIG_BMS_OTA_TOKEN; the placeholder disables them all) and share a lockout: 5 wrong tokens in a row lock them all for 60 s, right token or not (401); a request with no header is refused without counting. Security assumption: that allows about 7,200 guesses a day, so the token must be random and at least 16 characters (shorter disables them all); anyone already on the pack's Wi-Fi can still hold the lockout with wrong tokens, which blocks updates, self-test reruns and website control (open included), never the lid button or protection. `/selftest` is also refused unless everything is commanded off (409). Over HTTP the contactor closes only through the two-step control request below, with every check the lid button gets (plan principle 5).

## `GET /api/live` (polled once a second)
```json
{
  "t": 1733212800,             // s since boot
  "state": "CLOSED",           // BOOT_TEST | READY | PRECHARGE | CLOSING | CLOSED | CHARGING | OPENING | FAULT | SLEEP
  "fault": null,               // or {"code":"E_BQ","id":"U2","since":123,"latched":true,"text":"cell 2 under 2.80 V"}: since = t when it latched; text = the core's reason, shown in full as text (never HTML)
  "soc": 0.62, "soc_known": true,
  "v": 13.21, "i": 12.4,      // pack V, A. + = discharge (out of the pack), − = charge. The page shows the size with "out"/"in"
  "cells": [3.301, 3.299, 3.304, 3.300],
  "balancing": [false, false, true, false],
  "temps": {"cell": [24.1, 24.6, 23.9, 24.3, 24.0], "board": 31.2, "box_air": 22.7},   // box_air = board sensor + bench offset (cal ntc_off), null until measured; display only
  "contactor": true, "charger_relay": false, "ac": false, "inverter": true,
  "cell_low_mv": 2950,         // the page marks a cell group red below this (firmware value, not hard-coded in the page)
  "limit_a": 300,              // present discharge cap, A: min(EVE Table 13, MRBF 300 A interim)
  "group_res_uohm": [400, 420, 390, 410], "group_odd": null,   // per-group resistance from load steps ≥ 30 A (µΩ), null until 8 steps; group_odd = 1-based group that stands out (open cell in a pair?), warning only
  "energy": {"in_wh": 136, "out_wh": 1300, "in_ah": 10, "out_ah": 100, "cycles": 0.47},   // lifetime record in NVS (core/pc_ledger), saved every 10 min while the outputs are off and before SHUTDOWN; cycles = Ah out / 210 Ah; null in the core-off build
  "cal": {"mask": 0, "rejected": false},   // calibration store: bit per measured field (st_cal.h order), rejected = stored values failed their check at boot (the page warns)
  "faults": {"core": null, "selftest": null},   // both latches, code or null; "fault" shows only the first. A clear clears both
  "control": {"close": false, "open": true, "clear": false, "why": null},   // what may be asked for now; why = the reason when nothing can. null = website control off (no password in this build)
  "imd": {"calibrated": false, "dev_ppm": null},
  "runtime_s": 41200,          // at present load, null when idle or SOC unknown
  "full_s": null,              // time to full at the measured charge current, null unless charging with SOC known
  "selftest": {"state":"pass","first":null}   // first: the first failing check, shown on the page
}
```

## `GET /api/history?s=600`
Means over **10 s** for `s` ≤ 600 (the last 10 min, 60 points) or over **1 min** otherwise (up to 24 h, 1440 points); `s` is clamped to 10 … 86400. Columnar, oldest first, streamed in chunks. Display only: no safety decision reads it. RAM 18 kB (`fw/core/pc_hist.c`, host test `sim/test_hist` 6/0).
```json
{"period_s": 10, "t": [107280, 107290], "v": [13.70, 13.71], "i": [18.0, 17.9],
 "cell_min_mv": [3290, 3290], "cell_max_mv": [3310, 3310], "temp_max": [24.1, null]}
```
`t` = start of each period, s since boot; `i` + = discharge; `temp_max` = hottest valid cell NTC, null when none was valid. The newest, unfinished period is not included. No SOC column until there is an estimator. The page backfills its 10-minute power chart from it on load.

## `POST /api/ota` (fw/spec/ota.md), 2026-12-16
- Body: a signed app image (`fw/esp/sign_fw.sh`), `Content-Length` 1 B to 3 MB. Header `X-BMS-Token`: the build's token (16-64 characters; the placeholder turns updates off).
- Refused unless the contactor is open, every output is off and sensed off, the charger relay is off, no self-test or retry is running, no E_X2 or BQ discharge fault, lowest cell ≥ 3.20 V ⚠️. Checked at the start, after the image is written and verified, and before the restart.
- Answers: `200 {"ok":true,...}` then a restart; `401` bad token; `409` pack not idle (`refused` says why); `400` broken upload or image not signed with our key; `408` upload over 120 s.
- After the restart the new image must serve `/status` or `/api/live` within 5 min, or it rolls back to the old one. The dashboard's panel ("Firmware update", collapsed) posts here.

## `POST /api/control/arm`, `POST /api/control/confirm` (fw/spec/web-control.md), 2026-12-24
Header `X-BMS-Token`, form-encoded body under 97 bytes.
1. arm: `cmd=close|open|clear&seen=<what the page showed>` (`READY` for a close; for a clear both latches as `core-selftest`, e.g. `E_OC-E_BOOT` or `E_PRE-none`) → `200 {"ok":true,"code":"<16 hex>","valid_s":12}`. For an open, `seen` must be there but isn't compared.
2. confirm: `cmd=<same>&code=<code>` → `200 {"ok":true,"note":"closing: precharge started"}`. The code works once, for 12 s. For a close or clear it also dies on any state change.
- Refusals: `{"ok":false,"refused":"<reason>"}` with `401` (password missing, wrong or locked out), `403` (website control off), `400` (request not understood), `409` (the pack refuses). `202` = taken, but the result isn't known.
- After 400, 401 and 403 the pack closes the connection.
- A 200 means the pack acted on it, not that the contactor has closed. Read the state from `/api/live`.

## Existing (fw/selftest/st_web.c)
`/status` (self-test report; since 2026-12-17 also `"cal":{"mask":<measured fields bitmask>,"rejected":<stored calibration failed its check>}`), `/log` (NVS fault log), `POST /selftest`. `/api/live` will take the place of `/status` for the dashboard. `/status` stays for bring-up.

## Freshness
`t` must change every frame. The page treats the data as stale (grey values, a full-width "No data since hh:mm:ss" banner, power path cleared) when no frame with a new `t` arrived for 3 s, and each request times out after 2 s.

## Charge estimate (`soc`, `soc_known`, `runtime_s`, `full_s`), 2026-12-03
- Display only (`fw/core/pc_soc.c`, host test `sim/test_soc` 14/0): the safety core never reads it; its burst limit still uses the most conservative row.
- Coulomb count from the shunt on 210 Ah ⚠️ (2 × 105 Ah nominal, not measured).
- Anchors: 100 % only on the core's real full stop (stack ≥ 14.1 V, taper < 5 A for 60 s; not the O1 cell-over-3.60 V stop, not the dead-charger float), counted in `pc_t.full_stops`; a low anchor after 30 min at rest under 3.22 V on the lowest group (generic LFP knee ⚠️, not EVE data), moving a running count by at most 5 %.
- `soc_known` is false until the first anchor, and again after more than 10 s without shunt data.
- `runtime_s` while discharging (> 0.5 A), `full_s` while charging (constant current ⚠️, the CV tail adds time); null otherwise.
- The count keeps its sub-µAh remainder, so a 0.3 A standby draw is counted (it was lost at 10 ms steps before review). The page marks every value as an estimate (≈).

## `warnings` (array of strings), 2026-12-03
Display-only warnings from the pack, shown in the page's amber banner. Today one: LOAD+ still ≥ B+ − 1 V 15 min ⚠️ after the contactor opened (welded contactor or another source on the output; `pc_weld_suspect`). Empty array when none.
