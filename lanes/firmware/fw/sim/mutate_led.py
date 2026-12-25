"""Mutation check for core/pc_led.c and pc_led.h: each planted fault must make test_led fail. python3 mutate_led.py
Left out because nothing can notice them today: the last led_limit in cap_frame and the "no LED at this node" test in glyph (second nets).
Faults in the map itself are planted by test_led_map.py."""
import os, shutil, subprocess, tempfile
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(H, "..", "core"); SRC = {f: open(os.path.join(C, f)).read() for f in ("pc_led.c", "pc_led.h", "led_map.h")}
c, h = "pc_led.c", "pc_led.h"
M = [(c, "budget << 16) / lit)", "budget << 17) / lit)"), (c, "cap > idle ? cap - idle : 0", "cap"),
     (c, "LED_CAP_TYP_MA - slot_ma);", "LED_CAP_PEAK_MA);"), (c, "led_limit(p + 3 * LED_MATRIX_FIRST, LED_MATRIX_N, LED_CAP_TYP_MA - slot_ma);", ""), (c, "return cap_frame(p);\n}\nuint32_t led_fault", "return led_frame_ua(p, LED_N);\n}\nuint32_t led_fault"),
     (c, "glyph(p, 10, 8, 7, H_LOW, level, RED);\n    return cap_frame(p);", "glyph(p, 10, 8, 7, H_LOW, level, RED);\n    return led_frame_ua(p, LED_N);"), (c, "- LED_SLOT[i] * 256", "- (20 - LED_SLOT[i]) * 256"), (c, "LED_SLOT_FIRST + i, soc", "LED_SLOT_FIRST + i + 1, soc"),
     (c, "soc < 15, LED_SLOT_LEVEL", "0, LED_SLOT_LEVEL"), (c, "p[3 * i + 2] = amber ? 0 : v;", "p[3 * i + 2] = v;"), (c, "if (soc < 0) return led_frame_ua(p, LED_N);\n    if (soc > 100) soc = 100;", "if (soc < 0) return led_frame_ua(p, LED_N);"),
     (c, "if (soc >= 0) slot_bar(p, soc);", "slot_bar(p, 100);"), (c, "if (ink == RED) p[3 * i + 1] = level;", "if (ink == RED) p[3 * i + 0] = level;"), (c, "(int16_t)(LED_MATRIX_FIRST + i)", "(int16_t)i"), (c, "glyph(p, code / 10, 3, 32,", "glyph(p, code / 10, 0, 32,"), (c, "glyph(p, code % 10, 12, 32,", "glyph(p, code % 10, 12, 30,"),
     (c, "H_LOW[5] = {2, 1, 1, 1, 2}", "H_LOW[5] = {2, 1, 2, 1, 2}"), (c, "soc < 15 ? AMBER : WHITE", "WHITE"), (c, "ink == AMBER, level", "ink == WHITE, level"), (c, "if (soc == 100) {", "if (0) {"), (c, "else if (soc >= 10) {", "else if (soc > 10) {"),
     (c, "glyph(p, soc / 10, 3, 7", "glyph(p, soc % 10, 3, 7"), (c, "glyph(p, soc % 10, 12, 7", "glyph(p, soc % 10, 12, 32"), (c, "else glyph(p, soc, 8, 7, H_LOW", "else glyph(p, 8, 8, 7, H_LOW"), (c, "glyph(p, 0, 14, 7", "glyph(p, 0, 15, 7"),
     (c, "{\n    at_init(); memset(p, 0, 3 * LED_N);\n    if (soc < 0) return led_frame_ua(p, LED_N);", "{\n    at_init(); memset(p, 0, 3 * LED_N);\n    if (soc < 0) soc = 0;"),
     (c, "at_init(); memset(p, 0, 3 * LED_N);\n    if (soc < 0)", "at_init(); memset(p, 0, 3 * LED_N + 3);\n    if (soc < 0)"), (h, "#define LED_CAP_TYP_MA  1000", "#define LED_CAP_TYP_MA  1300"), (h, "#define LED_IDLE_UA     1000", "#define LED_IDLE_UA     500"), (h, "#define LED_FULL_UA     5000", "#define LED_FULL_UA     2500")]
surv = []; bad = 0
for f, a, b in M:
    if a not in SRC[f]: print("NOT FOUND", a); bad = 1; continue
    d = tempfile.mkdtemp(); os.makedirs(d + "/core"); os.makedirs(d + "/sim")
    for n, t in SRC.items(): open(os.path.join(d, "core", n), "w").write(t.replace(a, b, 1) if n == f else t)
    shutil.copy(os.path.join(H, "test_led.c"), d + "/sim")
    if subprocess.run(["gcc", "-std=c99", "-w", "-O1", "-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-o", d + "/t", d + "/sim/test_led.c", d + "/core/pc_led.c"]).returncode: print("NO BUILD", a); bad = 1
    elif subprocess.run([d + "/t"], capture_output=True).returncode == 0: surv.append(a)
    shutil.rmtree(d)
print(len(M), "mutants, survived:", surv); raise SystemExit(bool(surv or bad))
