# Telemetry API (draft 0, 2026-12-03)

Served by the ESP32 soft-AP at `http://192.168.4.1`. Read-only, apart from `POST /selftest`, which is guarded: it is refused unless everything is commanded off. Nothing over HTTP can close the contactor (plan principle 5).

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
  "temps": {"cell": [24.1, 24.6, 23.9, 24.3, 24.0], "board": 31.2},
  "contactor": true, "charger_relay": false, "ac": false, "inverter": true,
  "cell_low_mv": 2950,         // the page marks a cell group red below this (firmware value, not hard-coded in the page)
  "limit_a": 300,              // present discharge cap, A: min(EVE Table 13, MRBF 300 A interim)
  "imd": {"calibrated": false, "dev_ppm": null},
  "runtime_s": 41200,          // at present load, null when idle or SOC unknown
  "full_s": null,              // time to full at the measured charge current, null unless charging with SOC known
  "selftest": {"state":"pass","first":null}   // first: the first failing check, shown on the page
}
```

## `GET /api/history?s=3600`
Ring buffer of 1-minute means (V, I, min/max cell, max temp, SOC) for the last 24 h. Columnar arrays, to keep it small.

## Existing (fw/selftest/st_web.c)
`/status` (self-test report), `/log` (NVS fault log), `POST /selftest`. `/api/live` will take the place of `/status` for the dashboard. `/status` stays for bring-up.

## Freshness
`t` must change every frame. The page treats the data as stale (grey values, a full-width "No data since hh:mm:ss" banner, power path cleared) when no frame with a new `t` arrived for 3 s, and each request times out after 2 s.
