import json, subprocess, sys
out = subprocess.run(["./test_live"], capture_output=True, text=True, check=True).stdout.splitlines()
F = ["faults", "last_fault", "control", "auto_off_s", "auto_off_warn", "energy", "cal", "group_res_uohm", "group_odd", "warnings","output_live","load_v","t","state","fault","soc","soc_known","v","i","cells","balancing","temps","contactor","charger_relay","ac","inverter","cell_low_mv","limit_a","imd","runtime_s","full_s","selftest"]
n = fails = 0
def check(what, ok):
    global n, fails; n += 1
    if not ok: fails += 1; print("FAIL", what)
d = [json.loads(l) for l in out[:7]] + [json.loads(out[8])]
for k, x in enumerate(d): check(f"case {k}: every api.md field", all(f in x for f in F))
check("charging, current sign kept (- = charge)", d[0]["state"] == "CHARGING" and d[0]["i"] == -12.4 and d[0]["v"] == 13.205)
check("NTC: -1.5 C and a bad NTC as null", d[0]["temps"]["cell"][1] == -1.5 and d[0]["temps"]["cell"][2] is None and d[0]["temps"]["cell"][3] == -0.5)
check("box air: null until ntc_off is measured, then board + offset", d[0]["temps"]["box_air"] is None and d[1]["temps"]["box_air"] == 22.7 and d[0]["temps"]["board"] == 31.2)
check("balancing mask: none, then cells 1 and 4", d[0]["balancing"] == [False] * 4 and d[1]["balancing"] == [True, False, False, True])
check("group resistance: null before 8 steps, then values and the odd group (1-based)", d[0]["group_res_uohm"] is None and d[0]["group_odd"] is None and d[1]["group_res_uohm"] == [400, 820, 390, 410] and d[1]["group_odd"] == 2)
check("energy: null without a record, then Wh, Ah and cycles", d[0]["energy"] is None and d[1]["energy"] == {"in_wh": 136, "out_wh": 1300, "in_ah": 10, "out_ah": 100, "cycles": 0.47})
check("auto-off: null without a countdown, then seconds and the warning", d[0]["auto_off_s"] is None and d[0]["auto_off_warn"] is False and d[1]["auto_off_s"] == 240 and d[1]["auto_off_warn"] is True)
check("B2 spread over 10 K: a warning", any("13.4 K apart" in w for w in d[1]["warnings"]) and not any("apart" in w for w in d[0]["warnings"]))
check("cal state: default and set", d[0]["cal"] == {"mask": 0, "rejected": False, "load_cal": False} and d[1]["cal"] == {"mask": 5, "rejected": True, "load_cal": False})
check("website control: null when off, else what may be asked now, and why not", d[0]["control"] is None and d[1]["control"] == {"close": False, "open": False, "clear": True, "unlock": False, "step": False, "again": False, "why": None} and d[2]["control"] == {"close": False, "open": False, "clear": False, "unlock": False, "step": False, "again": False, "why": "a self-test is running"})
check("both latches shown, null when empty", d[0]["faults"] == {"core": None, "selftest": None} and d[1]["faults"] == {"core": "E_TEMP", "selftest": None} and d[2]["faults"] == {"core": None, "selftest": "E_SPI"} and d[7]["faults"] == {"core": "E_OC", "selftest": "E_BOOT"} and d[7]["fault"]["code"] == "E_OC")
check("fault text survives quotes, backslash, newline", d[1]["fault"]["text"].startswith('quote " backslash \\ newline \n') and d[1]["fault"]["code"] == "E_TEMP" and d[1]["fault"]["since"] == 9)
check("no data: v, i, cells null; self-test latch shown", d[2]["v"] is None and d[2]["i"] is None and d[2]["cells"] is None and d[2]["state"] == "FAULT" and d[2]["selftest"] == {"state": "fail", "first": "B1a"})
t = out[7].split(); check("truncation reports the needed size and terminates", int(t[1]) > 39 and int(t[2]) == 39)
check("charge estimate anchored at full: soc 0.99-1.0, known, full_s a number while charging, runtime_s null", d[0]["soc_known"] is True and 0.99 <= d[0]["soc"] <= 1.0 and isinstance(d[0]["full_s"], int) and d[0]["runtime_s"] is None)
check("weld suspect: LOAD+ >= B+ - 1 V 16 min after an open warns; at 14 min or after decay it does not", len(d[3]["warnings"]) == 1 and "welded" in d[3]["warnings"][0] and d[4]["warnings"] == [] and d[5]["warnings"] == [] and d[0]["warnings"] == [] and len(d[6]["warnings"]) == 1)
e = [json.loads(l) for l in out[9:14]]
check("stuck relay or coil: what to do now", next(l for l in out if l.startswith("PLUG")).split()[1:] == ["100", "110", "000", "110", "100", "100", "110", "000"])
check("no_close: the reason, only while READY", next(l for l in out if l.startswith("NOCLOSE")).split()[1:] == ["1", "1", "1"])
check("output_live next to the commanded contactor: closed; open; E_WELD; E_X2; E_OC; self-test E_X2; self-test E_SPI; weld warning; before it", next(l for l in out if l.startswith("LIVE")).split()[1:] == ["11", "00", "10", "10", "00", "10", "00", "10", "00"])
check("reading lost after LOAD+ was seen up: the weld warning stays until a reading or a close says otherwise; auto-off still waits only on a reading; without one the text says 'at the last reading'", next(l for l in out if l.startswith("LOST")).split()[1:] == ["0010", "1101", "1100", "1101", "0000", "0000", "1100", "0000", "0000", "1100", "1101", "0000"])
check("load_v: LOAD+ in V, null without a reading", d[0]["load_v"] == 13.205 and d[2]["load_v"] is None and d[5]["load_v"] == 9.0)
A = "Before switching on, unplug the DC load and check the 50 A inverter fuse"
check("last fault: advice only where it is known, null without one", [x["last_fault"] for x in e[:3]] == [{"code": "E_DROP", "text": A}, {"code": "E_CLOSE", "text": A}, {"code": "E_SPI", "text": None}] and all(x["last_fault"] is None for x in d))
check("last fault: never next to a latched one, either latch", [(x["fault"]["code"], x["last_fault"]) for x in e[3:]] == [("E_BQ", None), ("E_OC", None)])
U = [json.loads(l[5:]) for l in out if l.startswith("FIRST")]
check("step, limit, next step", [(u["step_a"], u["step_next_a"], u["limit_a"], u["limit_why"]) for u in U] == [(80, 120, 80, "step"), (175, None, 157, "pack")] and d[0]["step_a"] == 40 and d[0]["limit_a"] == 40)
check("largest gap: sign, age, limit; null before a close", U[0]["sum_gap"] == {"mv": -310, "ago_s": 7, "limit_mv": 600} and d[0]["sum_gap"] is None)
check("charge time: count, limit, and what to do when it waits", U[0]["charge_time"]["s"] == 28800 and U[0]["charge_time"]["max_s"] == 28800 and "Charge again" in U[0]["charge_time"]["wait"] and d[0]["charge_time"] == {"s": 0, "max_s": 28800, "wait": None})
check("what may be asked for", [(u["control"]["unlock"], u["control"]["step"], u["control"]["again"]) for u in U] == [(False, True, True), (True, True, True)])
check("charger relay result: null without one; numbers; not seen and before this start as null", d[0]["rly_off"] is None and [json.loads(l[4:])["rly_off"] for l in out if l.startswith("ROFF")] == [{"ma": 41200, "node_ms": 10, "amps_ms": 20, "ago_s": 720}, {"ma": 20000, "node_ms": None, "amps_ms": None, "ago_s": None}])
L = [json.loads(l[4:])["lock"] for l in out if l.startswith("LOCK")]
check("lock: null without a record", L[0] is None and d[0]["lock"] is None)
check("lock: the reading, its age, LOAD+, the relay node, the reason", L[1]["on"] is True and L[1]["saved"] is False and L[1]["text"].startswith("Don't use the pack.") and L[1]["count"] == 2 and L[1]["max_ma"] == 21000 and {k: L[1]["last"][k] for k in ("ma", "age_ms", "load_mv", "relay_before", "relay_after")} == {"ma": 19900, "age_ms": 20, "load_mv": 13240, "relay_before": True, "relay_after": False} and L[1]["last"]["by"].startswith("E_") and L[1]["measured_uohm"] is None)
check("lock: unknown is null, never 0", L[2]["max_ma"] is None and L[2]["last"]["ma"] is None and L[2]["last"]["age_ms"] is None and L[2]["last"]["load_mv"] is None and "may have happened" in L[2]["last"]["by"])
check("lock: an unreadable record says so", L[3]["on"] is True and L[3]["last"] is None and "can't read its record" in L[3]["text"] and "Don't use the pack" in L[3]["text"])
check("lock: measured and cleared", L[4] == {"on": False, "saved": True, "text": None, "check": False, "healthy": 0, "measure": False, "count": 1, "max_ma": 20000, "last": None, "measured_uohm": 300})
check("lock: the relay still to be checked, no lock", [L[5][k] for k in ("on", "text", "check", "healthy", "measure", "max_ma")] == [False, None, True, 0, False, 18000])
check("lock: five healthy openings, a measurement is due", [L[6][k] for k in ("on", "text", "check", "healthy", "measure", "count")] == [False, None, False, 5, True, 0] and L[1]["measure"] is True and L[1]["check"] is False)
print(f"{n} checks, {fails} failures"); sys.exit(fails != 0)
