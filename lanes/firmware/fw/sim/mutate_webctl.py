"""Mutation check for core/pc_webctl.c: each change must make test_webctl fail. python3 mutate_webctl.py"""
import os, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(H, "..", "core"); L = os.path.join(H, "..", "selftest")
S = open(os.path.join(C, "pc_webctl.c")).read()
M = [("case PC_PRE_GATE: case PC_PRE_WAIT:", "case PC_PRE_WAIT:"), ("case PC_INV_OFF: case PC_OPENING:", "case PC_OPENING:"),
     ("strlen(s) != WC_CODE_LEN", "strlen(s) < WC_CODE_LEN"), ("h >= 'a' && h <= 'f'", "h >= 'a' && h <= 'z'"), ("(60 - 4 * i)", "(56 - 4 * i)"),
     ('v->cls == WC_S_FAULT ? st_code_name(v->core_fault) : "none"', '"none"'), ('v->st_latched ? st_code_name(v->st_fault) : "none"', '"none"'), ('v->cls == WC_S_FAULT ? st_code_name(v->core_fault) : "none"', 'st_code_name(v->core_fault)'), ('v->st_latched ? st_code_name(v->st_fault) : "none"', 'st_code_name(v->st_fault)'),
     ("v->btn_down ? WC_R_HELD : ", ""), ("if (v->cls != WC_S_READY && v->cls != WC_S_FAULT) return WC_R_ACTIVE;", ""),
     ("mv[i] < WC_REQUAL_MV) return false;", "mv[i] < 2900) return false;"), ("for (int i = 0; i < 4; i++) if (mv", "for (int i = 0; i < 3; i++) if (mv"), ("return false; return ok; }", "return false; return true; }"),
     ("if (v->ota_busy) return WC_R_OTA;", ""), ("if (v->off_pending) return WC_R_OFF;", ""), ("if (v->job) return WC_R_JOB;", ""),
     ("v->cls == WC_S_CLOSED || v->cls == WC_S_CLOSING ? WC_OK", "v->cls == WC_S_CLOSED ? WC_OK"), ("v->cls == WC_S_CLOSED || v->cls == WC_S_CLOSING ? WC_OK : WC_R_NOT_CLOSED", "WC_OK"),
     ("v->cls == WC_S_FAULT || v->st_latched;", "v->cls == WC_S_FAULT;"), ("v->cls == WC_S_FAULT || v->st_latched;", "v->st_latched;"),
     (" : faulted ? WC_R_FAULT : ", " : "), ("v->cls != WC_S_READY ? WC_R_NOT_READY : ", ""), ("v->ota_unverified ? WC_R_UNVERIFIED : ", ""), ("!v->close_ok ? WC_R_SELFTEST : ", ""),
     ("if (!faulted) return WC_R_NO_FAULT;", ""), ("v->core_fault == E_X2 || ", ""), ("v->core_fault == E_X2 || v->st_fault == E_X2", "v->core_fault == E_X2"),
     ("(v->core_fault == E_BQ || v->st_fault == E_BQ) && ", ""), ("v->core_fault == E_BQ || ", ""), ("(v->core_fault == E_BQ || v->st_fault == E_BQ)", "(v->core_fault == E_BQ)"), ("v->min_cell_mv < WC_REQUAL_MV", "v->min_cell_mv <= WC_REQUAL_MV"),
     ("same && !btn ? 0u : 1u", "same ? 0u : 1u"), ("same && !btn ? 0u : 1u", "0u"), ("same && !btn ? 0u : 1u", "1u")]
M += [("v->%s == n.%s && " % (k, k), "") for k in ("cls", "core_fault", "st_fault", "st_latched", "off_pending", "job", "btn_down")] + [("&& v->ota_busy == n.ota_busy", ""), ("&& v->ota_unverified == n.ota_unverified ", ""), (" && v->jobs == n.jobs", "")]
M += [("if (w->armed != WC_NONE && (uint32_t)(now - w->arm_ms) >= WC_ARM_MS) w->armed = WC_NONE;", ""), ("if (w->phase != WC_PENDING) return WC_NONE;", "if (w->phase == WC_IDLE) return WC_NONE;"),
      ("(uint32_t)(now - w->t) >= WC_PEND_MS ? WC_R_LATE : ", ""), ("(uint32_t)(now - w->t) >= WC_PEND_MS ?", "(uint32_t)(now - w->t) > WC_PEND_MS ?"), ("w->epoch != v->epoch ? WC_R_CHANGED : ", ""), ("WC_R_CHANGED : wc_check(v, w->cmd);", "WC_R_CHANGED : WC_OK;"),
      ("w->phase = WC_TAKEN; w->t = now; return w->cmd;", "w->t = now; return w->cmd;"), ("w->phase = WC_TAKEN; w->t = now;", "w->phase = WC_TAKEN;"),
      ("(uint32_t)(now - t) >= WC_ACT_MS ? WC_R_LATE : ", ""), ("v->epoch != epoch ? WC_R_CHANGED : ", ""), ("WC_R_CHANGED : wc_check(v, c);", "WC_R_CHANGED : WC_OK;"),
      ("if (w->phase == WC_TAKEN) finish(w, ok, why);", "finish(w, ok, why);"), ("if (e != BTN_NONE) web = WC_NONE;", ""), ("web == WC_CLOSE) && s == PC_READY", "web == WC_CLOSE)"),
      ("(e == BTN_SHORT || web == WC_CLOSE)", "(e == BTN_SHORT || web != WC_NONE)"), (" && !idle_off && !off_pending", " && !off_pending"), (" && !off_pending && !unverified", " && !unverified"), (" && !unverified && !ota", " && !ota"), (" && !unverified && !ota", " && !unverified"),
      ("|| web == WC_OPEN) && active", ") && active"), ("web == WC_OPEN) && active;", "web == WC_OPEN);"), ("idle_off || web == WC_OPEN", "web == WC_OPEN"), ("e == BTN_OFF || ", ""),
      ("!w->have || ", ""), ("(uint32_t)(now - w->v_ms) >= WC_VIEW_MS || ", ""), ("|| w->phase != WC_IDLE ? WC_R_BUSY", "? WC_R_BUSY"),
      ("if ((r = wc_check(&w->v, c)) != WC_OK) return r;\n    char must", "char must"), ("(!seen || strcmp(seen, must) != 0)", "(seen && strcmp(seen, must) != 0)"), ("if (c != WC_OPEN && (!seen || strcmp(seen, must) != 0)) return WC_R_SEEN;", ""), ("if (c == WC_CLEAR) wc_seen(&w->v, must);", ""),
      ("w->armed != c || ", ""), ("w->code != code || ", ""), (" || (uint32_t)(now - w->arm_ms) >= WC_ARM_MS) return WC_R_CODE;", ") return WC_R_CODE;"), ("return WC_R_CODE;   /*", "{ w->armed = WC_NONE; return WC_R_CODE; }   /*"),
      ("w->armed = WC_NONE;                                              /* used", "/* used"), ("wc_ref_t r = fresh(w, now); if (r != WC_OK) return r;\n    if (w->arm", "wc_ref_t r;\n    if (w->arm"),
      ("if (w->arm_epoch != w->v.epoch) return WC_R_CHANGED;", ""), ("if ((r = wc_check(&w->v, c)) != WC_OK) return r;\n    w->phase", "w->phase"),
      ("if (dt < WC_PEND_MS) return WC_WAIT;", "return WC_WAIT;"), ("if (dt < WC_RES_MS) return WC_WAIT;", ""), ("w->ok ? WC_ACCEPTED : WC_REFUSED", "WC_ACCEPTED"), ("w->phase = WC_IDLE; return r;", "return r;"),
      ("void wc_cancel(wc_t *w) { w->armed = WC_NONE;", "void wc_cancel(wc_t *w) {"), ("if (w->phase == WC_PENDING) finish(w, false, wc_ref_name(WC_R_CHANGED));", ""), ("if (w->phase == WC_PENDING) finish(w, false, wc_ref_name(WC_R_CHANGED));", "finish(w, false, wc_ref_name(WC_R_CHANGED));")]
d = tempfile.mkdtemp(); os.makedirs(d + "/core"); os.makedirs(d + "/sim"); os.makedirs(d + "/selftest")
for f in os.listdir(C): shutil.copy(os.path.join(C, f), d + "/core")
for f in ("selftest.c", "selftest.h", "st_boot_aux.c", "st_boot_aux.h", "st_button.h", "st_log.h", "st_web.c", "st_web.h"): shutil.copy(os.path.join(L, f), d + "/selftest")
shutil.copy(os.path.join(H, "test_webctl.c"), d + "/sim")
def run(src):   # None = does not build, else True when the test passes
    open(d + "/core/pc_webctl.c", "w").write(src)
    fs = ["sim/test_webctl.c", "core/pc_webctl.c", "core/pc_ctl.c", "selftest/st_web.c", "core/pack_core.c", "selftest/selftest.c", "selftest/st_boot_aux.c", "core/pc_temp.c"]
    if subprocess.run(["gcc", "-std=c99", "-w", "-O1", "-I" + d + "/selftest", "-I" + d + "/core", "-o", d + "/t"] + [d + "/" + f for f in fs] + ["-lm"]).returncode: return None
    try: return subprocess.run([d + "/t"], capture_output=True, timeout=30).returncode == 0
    except subprocess.TimeoutExpired: return False
assert run(S) is True, "the unchanged code must pass first"
surv, bad = [], []
for a, b in M:
    if a not in S: bad.append(("NOT FOUND", a)); continue
    r = run(S.replace(a, b, 1))
    if r is None: bad.append(("NO BUILD", a))
    elif r: surv.append((a, b))
shutil.rmtree(d)
for x in bad: print(*x)
print(len(M), "mutants, survived:", surv); sys.exit(bool(surv or bad))
