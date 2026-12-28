#!/usr/bin/env python3
"""Compile the firmware's real sources for the PC, one shared object per build variant, from the lists the ESP build uses:
CMakeLists.txt (sources, --wrap), Kconfig.projbuild (defaults), sdkconfig.defaults (watchdog, rollback). Used by the Makefile and mutate_glue.py.
usage: build.py [--out DIR] [variant ...]"""
import os, re, subprocess, sys, concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__)); FW = os.path.dirname(HERE); MAIN = FW + "/esp/main"
TOKEN = "hosttest-dummy-token"                                   # invented; the real one is never read
VARIANTS = {                                                     # off, on, bu, rt, hang* as esp/mkbuild.sh; the others differ from "on" in what the board carries
    "off": {}, "on": {"BMS_CORE_BENCH": 1, "BMS_OTA_TOKEN": TOKEN}, "bu": {"BMS_BRINGUP": 1}, "buotp": {"BMS_BRINGUP": 1, "BMS_BRINGUP_OTP": 1}, "buotp-hwd": {"BMS_BRINGUP": 1, "BMS_BRINGUP_OTP": 1, "BMS_HWD": 1}, "on-hwd": {"BMS_CORE_BENCH": 1, "BMS_OTA_TOKEN": TOKEN, "BMS_HWD": 1}, "rt-k1101": {"BMS_BRINGUP": 1, "BMS_RESET_TEST": 1, "BMS_K1101_FITTED": 1}, "rt": {"BMS_BRINGUP": 1, "BMS_RESET_TEST": 1},
    "k1101": {"BMS_CORE_BENCH": 1, "BMS_OTA_TOKEN": TOKEN, "BMS_K1101_FITTED": 1, "BMS_LOADP_BLEED": 1}, "hang": {"BMS_CORE_BENCH": 1, "BMS_OTA_TOKEN": TOKEN, "BMS_HANG_TEST": 1}, "hangint": {"BMS_CORE_BENCH": 1, "BMS_OTA_TOKEN": TOKEN, "BMS_HANG_TEST": 2}, "hangpre": {"BMS_CORE_BENCH": 1, "BMS_OTA_TOKEN": TOKEN, "BMS_HANG_TEST": 3},
    "neg": {"BMS_CORE_BENCH": 1, "BMS_OTA_TOKEN": TOKEN, "BMS_SHUNT_SIGN": -1}}
def config(var, rd):
    c, name = {}, None
    for l in rd(MAIN + "/Kconfig.projbuild").splitlines():
        m = re.match(r"config (\w+)", l)
        if m: name = m[1]; continue
        m = re.match(r"\s+default (.+)", l)
        if m and name: c[name] = m[1].strip()
    d = {}
    for l in rd(FW + "/esp/sdkconfig.defaults").splitlines():
        m = re.match(r"CONFIG_(\w+)=(.*)", l)
        if m: d[m[1]] = m[2]
    for k, v in d.items():
        if k in c: c[k] = v
    for k, v in VARIANTS[var].items():
        if k not in c: sys.exit(f"build.py: {k} is no longer in Kconfig.projbuild")
        c[k] = f'"{v}"' if isinstance(v, str) else str(v)
    o = ["#define CONFIG_FREERTOS_HZ " + d.get("FREERTOS_HZ", "100")]
    for k, v in c.items():
        if v != "n": o.append(f"#define CONFIG_{k} {1 if v == 'y' else v}")
    on = lambda k: d.get(k) == "y"
    return "\n".join(o) + "\n", (on("ESP_TASK_WDT_EN") and on("ESP_TASK_WDT_INIT"), on("ESP_TASK_WDT_PANIC"), on("BOOTLOADER_APP_ROLLBACK_ENABLE"), int(d.get("ESP_TASK_WDT_TIMEOUT_S", "5")) * 1000, d.get("ESP_TASK_WDT_CHECK_IDLE_TASK_CPU0") != "n")
def sources(rd):
    t = rd(MAIN + "/CMakeLists.txt"); s = re.findall(r'"([\w.]+\.c)"', t); w = re.search(r"foreach\(f ([^)]*)\)", t)
    out = []
    for f in s:
        p = [d + "/" + f for d in (MAIN, FW + "/selftest", FW + "/core") if os.path.exists(d + "/" + f)]
        if len(p) != 1: sys.exit(f"build.py: {f}: {len(p)} files")
        out.append(p[0])
    return out, (w[1].split() if w and "--wrap=${f}" in t else [])
def write(p, s):
    if not os.path.exists(p) or open(p).read() != s: open(p, "w").write(s)
def build(var, out, edits=None, base=None, warn=True, jobs=4):
    """edits: {absolute source path: new text}. base: a finished out folder whose objects are reused for files that have no edit. Returns the .so path; raises CalledProcessError."""
    edits = edits or {}; rd = lambda p: edits[p] if p in edits else open(p).read()
    d = f"{out}/{var}"; os.makedirs(d, exist_ok=True); conf, (en, panic, rb, ms, idle) = config(var, rd); src, wraps = sources(rd)
    write(d + "/sdkconfig.h", conf); write(d + "/ht_cfg.c", f'''#include "model.h"
extern char __start_ht_noinit[], __stop_ht_noinit[]; __attribute__((section("ht_noinit"), used)) static char pad[8];
const ht_cfg_t ht_cfg = {{{int(en)}, {int(panic)}, {int(rb)}, {int(idle)}, {ms}, " {" ".join(wraps)} ", __start_ht_noinit, __stop_ht_noinit, "{var}"}};
__asm__(".section .rodata\\n.global _binary_index_html_start\\n.global _binary_index_html_end\\n_binary_index_html_start:\\n.incbin \\"{FW}/../web/dashboard/index.html\\"\\n.byte 0\\n_binary_index_html_end:\\n.previous");
''')
    same = base and open(f"{base}/{var}/sdkconfig.h").read() == conf
    for p in edits: os.makedirs(d + "/src", exist_ok=True); write(d + "/src/" + os.path.basename(p), edits[p])
    # an edited file first on the include path: an edited header reaches everybody
    inc = ["-I" + d + "/src", "-I" + d, "-I" + HERE + "/stub", "-I" + HERE, "-I" + MAIN, "-I" + FW + "/selftest", "-I" + FW + "/core"]
    hdr = any(p.endswith(".h") for p in edits)
    flags = ["-O1", "-g", "-fPIC", "-std=gnu17", "-Wall", "-Wextra", "-Wno-unused-parameter", "-Wno-missing-field-initializers", "-Wno-unused-function", "-Wno-unused-variable", "-fno-builtin-printf", "-U_FORTIFY_SOURCE", "-include", "ht_idf.h"] + ([] if warn else ["-w"])
    def cc(p):
        o = f"{d}/{os.path.basename(p)[:-2]}.o"
        if same and not hdr and p not in edits: return f"{base}/{var}/{os.path.basename(o)}"
        subprocess.run(["gcc", *flags, *inc, "-c", f"{d}/src/{os.path.basename(p)}" if p in edits else p, "-o", o], check=True, capture_output=not warn); return o
    with cf.ThreadPoolExecutor(jobs) as ex: objs = list(ex.map(cc, src + [d + "/ht_cfg.c"]))
    so = d + ".so"; subprocess.run(["gcc", "-shared", "-Wl,-z,now", "-Wl,-z,noseparate-code", "-Wl,--wrap=printf", *[f"-Wl,--wrap={w}" for w in wraps], "-o", so, *objs, "-lm"], check=True, capture_output=not warn); return so
if __name__ == "__main__":
    a = sys.argv[1:]; out = HERE + "/build"
    if a[:1] == ["--out"]: out = os.path.abspath(a[1]); a = a[2:]
    for v in a or VARIANTS: build(v, out); print("built", v)
