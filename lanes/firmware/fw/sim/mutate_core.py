#!/usr/bin/env python3
"""Mutation check for core/pack_core.c: each change must make sim/test_core fail. python3 mutate_core.py"""
import os, subprocess, tempfile, shutil
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(H, "..", "core", "pack_core.c"); S = open(C).read()
M = [("in->load_mv > PC_GATE_LO_MV && in->load_mv < in->stack_mv - PC_GATE_HI_GAP_MV", "1"),
     ("if (p->ever_opened && in->now_ms - p->t_last_open < PC_REOPEN_MS) *skip_gate = true;", "*skip_gate = true;"),
     ("if (in->load_mv >= in->stack_mv - PC_PRE_DONE_GAP_MV) { go(p, PC_CLOSING", "if (1) { go(p, PC_CLOSING"),
     ("if (!in->x2_low) { fault(p, E_CLOSE", "if (0) { fault(p, E_CLOSE"),
     ("if (in->load_mv < in->stack_mv - PC_PRE_DONE_GAP_MV) { fault(p, E_CLOSE", "if (0) { fault(p, E_CLOSE"),
     ("if (!in->shunt_ok) { fault(p, E_SHUNT", "if (0) { fault(p, E_SHUNT"),
     ("if (in->off_press) { go(p, PC_OPENING", "if (0) { go(p, PC_OPENING"),
     ("fault(p, E_DROP, \"coil drive released", "go(p, PC_CLOSED, now); (void)(\"coil drive released"),
     ("else if (now - p->t_drop >= PC_GATE_WAIT_MS) {", "else if (0) {"),
     ("if (in->bq_dsg_fault) { fault(p, E_BQ", "if (0) { fault(p, E_BQ"),
     ("if (!in->sample_ok) { fault(p, E_SPI", "if (0) { fault(p, E_SPI"),
     ("if (!in->selftest_ok) return", "if (0) return"),
     ("if (in->stack_mv < PC_MIN_STACK_MV) return", "if (0) return"),
     ("{ *weld = true; return \"current with", "{ return NULL; (void)(\"current with"),
     ("else { *weld = true; return \"LOAD+ held", "else { return NULL; (void)(\"LOAD+ held"),
     ("p->fault = E_NONE; p->why = \"cleared\"; p->state = PC_READY;", "p->fault = E_NONE;"),
     ("bool closed = in->shunt_ok && (in->current_ma > PC_IDLE_MA || in->current_ma < -PC_IDLE_MA);", "bool closed = false;"),
     ("if (!p->retried) { p->retried = true; go(p, PC_PRECHARGE, now); }", "if (1) { go(p, PC_PRECHARGE, now); }"),
     ("if (dt < PC_OPERATE_MS) {", "if (0) {")]
# not mutated, equivalent today (kept as defence): first-wins in fault() (fault() is never called from FAULT) and the final outs = 0 in FAULT (every fault path returns zero outputs)
surv = []
d0 = tempfile.mkdtemp(); shutil.copytree(os.path.join(H, ".."), d0 + "/fw", ignore=shutil.ignore_patterns("web", ".pio", "build", "test_core", "test_sim", "test_host"))
assert subprocess.run("make -s test_core >/dev/null 2>&1 && ./test_core >/dev/null 2>&1", shell=True, cwd=d0 + "/fw/sim").returncode == 0, "baseline must pass"; shutil.rmtree(d0)
for a, b in M:
    if a not in S: print("NOT FOUND", a); continue
    d = tempfile.mkdtemp(); shutil.copytree(os.path.join(H, ".."), d + "/fw", ignore=shutil.ignore_patterns("web", ".pio", "build", "test_core", "test_sim", "test_host"))
    open(d + "/fw/core/pack_core.c", "w").write(S.replace(a, b, 1))
    r = subprocess.run("make -s test_core >/dev/null 2>&1 && timeout 120 ./test_core >/dev/null 2>&1", shell=True, cwd=d + "/fw/sim")
    if r.returncode == 0: surv.append(a[:60])
    shutil.rmtree(d)
print(len(M), "mutants, survived:", surv)
