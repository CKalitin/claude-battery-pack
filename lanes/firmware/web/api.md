# Telemetry API (draft 0, 2026-12-03)

Served by the ESP32 soft-AP at `http://192.168.4.1`. Read-only, apart from `POST /selftest`, `POST /api/ota` and `POST /api/control/*`. All need header `X-BMS-Token` (the build's service token, CONFIG_BMS_OTA_TOKEN; the placeholder disables them all) and share a lockout: 5 wrong tokens in a row lock them all for 60 s, right token or not (401); a request with no header is refused without counting. Security assumption: that allows about 7,200 guesses a day, so the token must be random and at least 16 characters (shorter disables them all); anyone already on the pack's Wi-Fi can still hold the lockout with wrong tokens, which blocks updates, self-test reruns and website control (open included), never the lid button or protection. `/selftest` is also refused unless everything is commanded off (409). Over HTTP the contactor closes only through the two-step control request below, with every check the lid button gets (plan principle 5).

## `GET /api/live` (polled once a second)
```json
{
  "t": 1733212800,             // s since boot
  "state": "CLOSED",           // BOOT_TEST | READY | PRECHARGE | CLOSING | CLOSED | CHARGING | OPENING | FAULT | SLEEP
  "fault": null,               // or {"code":"E_BQ","id":"U2","since":123,"latched":true,"text":"cell 2 under 2.80 V"}: since = t when it latched; text = the core's reason, shown in full as text (never HTML); for E_RLY and E_X2 it ends with what to do now ("Pull the mains plug. …")
  "soc": 0.62, "soc_known": true,
  "v": 13.21, "i": 12.4,      // pack V, A. + = discharge (out of the pack), − = charge. The page shows the size with "out"/"in"
  "cells": [3.301, 3.299, 3.304, 3.300],
  "balancing": [false, false, true, false],
  "temps": {"cell": [24.1, 24.6, 23.9, 24.3, 24.0], "board": 31.2, "box_air": 22.7},   // box_air = board sensor + bench offset (cal ntc_off), null until measured; display only
  "contactor": true,           // what the pack commands
  "output_live": true,         // commanded closed, or evidence that the output is live although commanded open: E_WELD, E_X2 (either latch) or the weld warning. false isn't proof of a dead output: the bus stays charged for minutes after an open
  "load_v": 13.18,             // LOAD+, V: the output side of the contactor. null = no reading. The page calls the output "off" only under 1 V
  "charger_relay": false, "ac": false, "inverter": true,
  "cell_low_mv": 2950,         // the page marks a cell group red below this (firmware value, not hard-coded in the page)
  "limit_a": 40, "limit_why": "step",   // present discharge limit, A, and what sets it: "step", "cold", "hot", "charge" (EVE table 12) or "pack" (157 A, charge level unknown). The page warns from 90 % of it
  "step_a": 40, "step_next_a": 80,      // first-use current step (40, 80, 120, 150, 175; 40 after every start) and the next one, null at the top
  "sum_gap": {"mv": -310, "ago_s": 420, "limit_mv": 600},   // largest (sum of the cells − stack reading) since the contactor closed, with sign; null before the first close
  "charge_time": {"s": 11520, "max_s": 28800, "wait": null},   // relay-on time since the last full charge or "Charge again"; wait = text while charging waits for that press
  "lock": null,                // or {"on","saved","text","check","healthy","measure","count","max_ma","last":{"ma","age_ms","load_mv","relay_before","relay_after","by"},"measured_uohm"}: the contactor opened while the pack was charging, or may have (runtime-safety.md §5a). on = nothing closes; check = the charger relay must be shown open before the next close (the pack does it by itself; true for a short time after every switch-off while charging and after a power loss); healthy = openings by a fault or restart with the relay shown open afterwards, since the last measurement (ordinary switching off isn't counted or logged); measure = a measurement is taken now (locked, or healthy ≥ 5); count = locks; unknown numbers are null; last = null after an unlock, then measured_uohm holds the value
  "rly_off": null,             // or {"ma": 41200, "node_ms": 10, "amps_ms": 20, "ago_s": 720}: the last time the charger relay was switched off above 2 A with the contactor closed (bench check 35 c). ms until its node read released and until 2 A or less, in 10 ms passes, null = not within 1 s; ago_s null = before this start. Display only
  "group_res_uohm": [400, 420, 390, 410], "group_odd": null,   // per-group resistance from load steps ≥ 30 A (µΩ), null until 8 steps; group_odd = 1-based group that stands out (open cell in a pair?), warning only
  "energy": {"in_wh": 136, "out_wh": 1300, "in_ah": 10, "out_ah": 100, "cycles": 0.47},   // lifetime record in NVS (core/pc_ledger), saved every 10 min while the outputs are off and before SHUTDOWN; cycles = Ah out / 210 Ah; null in the core-off build
  "cal": {"mask": 0, "rejected": false, "load_cal": false},   // calibration store: bit per measured field (st_cal.h order), rejected = stored values failed their check at boot (the page warns), load_cal = the LOAD+ offset is measured (else "Output voltage reading (LOAD+) not calibrated." at the foot of the page)
  "faults": {"core": null, "selftest": null},   // both latches, code or null; "fault" shows only the first. A clear clears both
  "no_close": null,            // why the last close (button or website) was refused or gave up without a latched fault, as text, e.g. "Not closed: LOAD+ was already at 9.8 V, …". Only in READY; null again with the next close that gets through
  "last_fault": null,          // or {"code":"E_DROP","text":"Before switching on, …"}: a logged fault that nobody has dealt with (runtime-safety.md §5), e.g. after a power cycle: the newest E_DROP or E_CLOSE, else the newest. text = what to do first, or null. Always null while a fault is latched. Display only
  "control": {"close": false, "open": true, "clear": false, "unlock": false, "step": false, "again": false, "why": null},   // what may be asked for now; why = the reason when nothing can. null = website control off (no password in this build)
  "imd": {"calibrated": false, "dev_ppm": null},
  "runtime_s": 41200,          // at present load, null when idle or SOC unknown
  "full_s": null,              // time to full at the measured charge current, null unless charging with SOC known
  "selftest": {"state":"pass","first":null}   // first: the first failing check, shown on the page
}
```

## `GET /api/history` (fw/spec/history.md), 2026-12-24
Display only. Add `&now=<unix seconds>` to every request: the pack has no clock and takes the browser's. All numbers little endian, streamed in chunks; a broken answer fails the fetch.

| Request | Answer | Size |
|---|---|---|
| `?s=600&f=b` | binary, 1 s rows of 14 int16, the last 10 min | 17 kB |
| `?s=86400&f=b` | binary, 1 min rows of 20 int16, up to 24 h (any `s` over 600) | 58 kB |
| `?days=14` | binary, 48 B records of 10 min, 1 to 14 days, kept through a reboot | 97 kB |
| `?s=600` | the old JSON, until the new page replaces the old one | 2 to 46 kB |

**Header, 24 B:** magic `PCH1` (rows) or `PCD1` (records), period s u32, for rows the time of the first one u32 (s since boot), for records a flag u32 (below), time now u32 (s since boot), now as unix time u32 (0 = unknown), row bytes u16, boot number u16.

**Flag in the `PCD1` header:** 0 = normal. 1 = recording has stopped: the flash failed (or the partition is missing), so new records are only in RAM, 2 days at most, and are gone when the power goes. Records already stored are still sent. The page says it on Analysis.

**Restart:** another boot number, or a smaller time since boot (the number can repeat, fw/spec/history.md).

**A failed fetch** can also mean that the answer took over 15 s and was cut off.

**Rows**, oldest first, one per period, no time in them; −32768 = no reading, and a period without data is a row of those (draw a gap):
| Column | Meaning |
|---|---|
| 0, 1 | lowest and highest current, 0.1 A, + = discharge |
| 2, 3 | current at the low and at the high level, 0.1 A (equal: one level) |
| 4 | time at the high level, 0.01 % |
| 5 | switches seen |
| 6-9, 10-13 | the four pairs, mV, at the low and at the high level |
| 14 | charge, 0.1 % (1 min rows only) |
| 15-19 | cell temperatures, 0.1 °C (1 min rows only) |

Mean current = `lo + (hi - lo) * share / 10000`. **Column 5 over 0: draw the two levels, never the mean.** 0: steady or a slow ramp, draw the mean, with columns 0 and 1 as its range. Pack voltage = sum of the pairs.
```js
const b = await (await fetch(`/api/history?s=86400&f=b&now=${Math.floor(Date.now() / 1000)}`)).arrayBuffer(), h = new DataView(b);
const n = h.getUint16(20, true) / 2, a = new Int16Array(b, 24), period = h.getUint32(4, true);
const t0 = h.getUint32(16, true) - h.getUint32(12, true) + h.getUint32(8, true);   // unix time of row 0; row k: t0 + k * period, a.subarray(k * n, k * n + n)
```

**Records**, oldest first, the unfinished one last (offset, type): 0 u32 first second, since boot; 4 u32 the same as unix time, 0 = not known; 8 u16 boot number; 10 u16 seconds measured (`cov`, below); 12, 14 u16 energy out, in, 20 mWh; 16 u16 peak power out over 0.5 s, W; 18 u16 when, s after the first second; 20 u16 mean charge, 0.1 %; 22 i16 hottest cell, 0.1 °C; 24, 26 i16 current at the low and high level, 0.1 A; 28, 30 u16 pack voltage there, mV; 32 u16 time at the high level, 0.01 %; 34 u16 switches; 36-45 u8 share of the energy out at 50-100, 100-150 … 450-500 and over 500 W, 1/255 (the rest to 255 is 0-50 W); 46 u16 checksum. No reading: 65535 for u16, −32768 for i16. Time between records is time without data.

**Energy not measured.** `cov` = seconds in which current and voltage were both good; the energy, its power levels and the peak cover only those. The page must:
- Work out the missing time: `600 - cov`; for the unfinished record (the last, same boot number as the header) `now - first second - cov`, both since boot. Up to 2 s is normal: complete.
- Show the energy as sent and mark it as incomplete: "at least 12 Wh, measured for 5 of 10 min". Sums (day, two weeks) add energy and measured time separately and say both. Never scale up, interpolate or count the missing time as 0 W.
- Mean power = `energy * 72 / cov` W, for the measured part only. `cov` = 0: no power and no energy, draw a gap, not 0.
- Peak: "at least" when time is missing. Hours per charge level and temperature: add up `cov`; the rest is "not known", as is all of a record whose charge or temperature has no reading (the charge can stay unknown long after the shunt is back).
- Not claim where in the 10 min the gap was: the record doesn't say. For the last 24 h the 1 min rows do.

**Old JSON**, unchanged fields: means over 10 s (`s` ≤ 600) or 1 min, `s` clamped to 10 … 86400.
```json
{"period_s": 10, "t": [107280, 107290], "v": [13.70, 13.71], "i": [18.0, 17.9],
 "cell_min_mv": [3290, 3290], "cell_max_mv": [3310, 3310], "temp_max": [24.1, null]}
```
What changed in it: `v` is the sum of the pairs, no longer the separate pack reading; in the 10 s form `temp_max` is the minute's value and null in the unfinished minute; a build without the core answers 503 instead of empty columns.

## `POST /api/ota` (fw/spec/ota.md), 2026-12-16
- Body: a signed app image (`fw/esp/sign_fw.sh`), `Content-Length` 1 B to 3 MB. Header `X-BMS-Token`: the build's token (16-64 characters; the placeholder turns updates off).
- Refused unless the contactor is open, every output is off and sensed off, the charger relay is off, no self-test or retry is running, no E_X2 or BQ discharge fault, lowest cell ≥ 3.20 V ⚠️. Checked at the start, after the image is written and verified, and before the restart.
- Answers: `200 {"ok":true,...}` then a restart; `401` bad token; `409` pack not idle (`refused` says why); `400` broken upload or image not signed with our key; `408` upload over 120 s.
- After the restart the new image must serve `/status` or `/api/live` within 5 min, or it rolls back to the old one. The dashboard's panel ("Firmware update", collapsed) posts here.

## `POST /api/control/arm`, `POST /api/control/confirm` (fw/spec/web-control.md), 2026-12-24
Header `X-BMS-Token`, form-encoded body under 97 bytes.
1. arm: `cmd=close|open|clear&seen=<what the page showed>` (`READY` for a close; for a clear both latches as `core-selftest`, e.g. `E_OC-E_BOOT` or `E_PRE-none`) → `200 {"ok":true,"code":"<16 hex>","valid_s":12}`. For an open, `seen` must be there but isn't compared. Also `cmd=step&seen=<present step>&a=<A>`, `cmd=again&seen=WAIT`, `cmd=unlock&seen=LOCKED&mv=<mV>&a=<A>` (fw/spec/web-control.md, rule 4a).
2. confirm: `cmd=<same>&code=<code>` → `200 {"ok":true,"note":"closing: precharge started"}`. The code works once, for 12 s. For every command but an open it also dies on any state change.
- Refusals: `{"ok":false,"refused":"<reason>"}` with `401` (password missing, wrong or locked out), `403` (website control off), `400` (request not understood), `409` (the pack refuses). `202` = taken, but the result isn't known.
- After 400, 401 and 403 the pack closes the connection.
- A 200 means the pack acted on it, not that the contactor has closed. Read the state from `/api/live`.

## Existing (fw/selftest/st_web.c)
`/status` (self-test report; since 2026-12-17 also `"cal":{"mask":<measured fields bitmask>,"rejected":<stored calibration failed its check>,"load_cal":<LOAD+ offset measured>}`), `/log` (NVS fault log; code `E_NONE` = "dealt with", v[0] = one bit per fault code it covers, −1 = all; `E_STEP` = current step, v = new, old, 1 if by a restart; `E_GV_CHG` = contactor opened against charge current, or measured), `POST /selftest`. `/api/live` will take the place of `/status` for the dashboard. `/status` stays for bring-up.

## Freshness
`t` must change every frame. The page treats the data as stale (grey values, a full-width "No data since hh:mm:ss" banner, power path cleared) when no frame with a new `t` arrived for 3 s, and each request times out after 2 s.

## Charge estimate (`soc`, `soc_known`, `runtime_s`, `full_s`), 2026-12-03
- `fw/core/pc_soc.c`, host test `sim/test_soc`. The core uses it only to lower the current by table 12, and for the 175 A step (runtime-safety.md §8). Every other step keeps the limit for an unknown charge level.
- Coulomb count from the shunt on 210 Ah ⚠️ (2 × 105 Ah nominal, not measured).
- Anchors: 100 % only on the core's real full stop (stack ≥ 14.1 V, taper < 5 A for 60 s; not the O1 cell-over-3.60 V stop, not the dead-charger float), counted in `pc_t.full_stops`; a low anchor after 30 min at rest under 3.22 V on the lowest group (generic LFP knee ⚠️, not EVE data), moving a running count by at most 5 %.
- `soc_known` is false until the first anchor, and again after more than 10 s without shunt data.
- `runtime_s` while discharging (> 0.5 A), `full_s` while charging (constant current ⚠️, the CV tail adds time); null otherwise.
- The count keeps its sub-µAh remainder, so a 0.3 A standby draw is counted (it was lost at 10 ms steps before review). The page marks every value as an estimate (≈).

## `warnings` (array of strings), 2026-12-03
Display-only warnings from the pack, shown in the page's amber banner. Today one: LOAD+ still ≥ B+ − 1 V 15 min ⚠️ after the contactor opened (welded contactor or another source on the output; `pc_weld_suspect`). Empty array when none.
