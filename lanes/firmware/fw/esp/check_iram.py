"""Is safe_off really usable with the flash cache off? Checked on the built ELF, because the host tests can't see it (spec/runtime-safety.md §11). mkbuild.sh runs it after every build.
Rules: safe_off and its wraps are in IRAM; safe_off calls nothing, loads its constants from IRAM and none of them points into flash; each wrap calls safe_off before anything else.
python3 check_iram.py firmware.elf"""
import os, re, subprocess, sys
T = os.path.expanduser("~/.platformio/packages/toolchain-xtensa-esp-elf/bin/xtensa-esp32s3-elf-"); ELF = sys.argv[1]
def run(*a): return subprocess.run([T + a[0], *a[1:], ELF], check=True, capture_output=True, text=True).stdout
SYM = {p[-1]: int(p[0], 16) for p in (l.split() for l in run("nm").splitlines()) if len(p) == 3}
LO, HI = SYM["_iram_text_start"], SYM["_iram_text_end"]; bad = []
def iram(a): return LO <= a < HI
def flash(a): return 0x42000000 <= a < 0x44000000 or 0x3C000000 <= a < 0x3E000000   # code and constants through the cache
def code(f): return [m.groups() for m in re.finditer(r"^\s*[0-9a-f]+:\s+(\S+)[ \t]*(.*)$", run("objdump", "-d", "--no-show-raw-insn", "--disassemble=" + f), re.M)]
def loads(f, ins):
    for op, arg in ins:
        if op != "l32r": continue
        m = re.match(r"\w+, ([0-9a-f]+) <[^>]*> \(([0-9a-f]+)", arg)
        if not m: bad.append(f"{f}: can't read '{op} {arg}'"); continue
        if not iram(int(m[1], 16)): bad.append(f"{f}: constant at 0x{m[1]}, outside IRAM")
        if flash(int(m[2], 16)): bad.append(f"{f}: uses flash address 0x{m[2]}")
WRAPS = ["__wrap_" + f for f in ("panicHandler", "xt_unhandled_exception", "esp_task_wdt_impl_timeout_triggered", "esp_restart")]
for f in ["safe_off"] + WRAPS:
    if f not in SYM: bad.append(f"{f}: not in the image"); continue
    if not iram(SYM[f]): bad.append(f"{f}: at 0x{SYM[f]:x}, outside IRAM")
    ins = code(f); jumps = [i for i, (op, _) in enumerate(ins) if op.startswith("call") or op.startswith(("b", "loop")) and not op.startswith("break") or op in ("j", "jx")]   # b...: a conditional branch could skip the writes
    if not ins: bad.append(f"{f}: no code found"); continue
    if f == "safe_off":
        if jumps: bad.append(f"{f}: calls or jumps: {ins[jumps[0]]}")
        loads(f, ins)
    elif not jumps or not re.match(r"call\d+$", ins[jumps[0]][0]) or "<safe_off>" not in ins[jumps[0]][1]: bad.append(f"{f}: safe_off is not the first call")
    else: loads(f, ins[:jumps[0]])
for x in bad: print("FAIL iram:", x)
sys.exit(bool(bad))
