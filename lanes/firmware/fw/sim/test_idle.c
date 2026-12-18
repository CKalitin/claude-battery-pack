/* pc_idle: auto-off after idle (spec/ask-autooff.md). */
#include <stdio.h>
#include "../core/pc_idle.h"
static int n, f;
#define T(c, msg) do { n++; if (!(c)) { f++; printf("FAIL %s (%s:%d)\n", msg, __FILE__, __LINE__); } } while (0)
#define H 3600000u
static pc_idle_out_t run(pc_idle_t *s, pc_idle_in_t *x, uint32_t until) { pc_idle_out_t o = {0}; for (; x->now_ms < until; x->now_ms += 1000) { o = pc_idle_step(s, x); if (o.off) break; } return o; }
int main(void) {
    { pc_idle_t s; pc_idle_init(&s, 4 * H, 600000, 0); pc_idle_in_t x = {.closed = true, .shunt_ok = true, .current_ma = 450};   /* own draw 0.45 A */
      pc_idle_out_t o = run(&s, &x, 4 * H); T(!o.off && s.base_ok && s.base_ma == 450, "closed, own draw only: not off before 4 h, baseline learned");
      o = run(&s, &x, 4 * H + 61000); T(o.off, "closed, idle 4 h after the 1-minute baseline: off"); }
    { pc_idle_t s; pc_idle_init(&s, 4 * H, 600000, 0); pc_idle_in_t x = {.closed = true, .shunt_ok = true, .current_ma = 450};
      run(&s, &x, 3 * H); x.current_ma = 5450; pc_idle_step(&s, &x); x.current_ma = 450; pc_idle_out_t o = run(&s, &x, 6 * H); T(!o.off, "a 5 A load at 3 h restarts the 4 h");
      o = run(&s, &x, 7 * H + 1000); T(o.off, "then off 4 h after the load"); }
    { pc_idle_t s; pc_idle_init(&s, 4 * H, 600000, 0); pc_idle_in_t x = {.closed = true, .shunt_ok = true, .current_ma = 450};
      pc_idle_out_t o = run(&s, &x, 4 * H + 60000 - 300000 + 1000); T(o.warn && !o.off && o.left_s <= 300, "last 5 min: warning");
      x.activity = true; o = pc_idle_step(&s, &x); x.activity = false; T(!o.warn && o.left_s == 4 * 3600, "a button press clears the warning and restarts the timer"); }
    { pc_idle_t s; pc_idle_init(&s, 4 * H, 600000, 0); pc_idle_in_t x = {.closed = true, .shunt_ok = true, .current_ma = 450, .ac = true};
      pc_idle_out_t o = run(&s, &x, 10 * H); T(!o.off, "AC present (charging or charger plugged): never off"); }
    { pc_idle_t s; pc_idle_init(&s, 4 * H, 600000, 0); pc_idle_in_t x = {.closed = true, .shunt_ok = false};
      pc_idle_out_t o = run(&s, &x, 10 * H); T(!o.off, "no current reading: never off blind"); }
    { pc_idle_t s; pc_idle_init(&s, 4 * H, 600000, 0); pc_idle_in_t x = {.closed = true, .shunt_ok = true, .current_ma = 450};
      run(&s, &x, 30000); x.current_ma = 850; pc_idle_out_t o = run(&s, &x, 4 * H + 61000); T(o.off && s.base_ma > 450 && s.base_ma < 850, "a 0.4 A router from the first minute on: inside the band, off (the router case)"); }
    { pc_idle_t s; pc_idle_init(&s, 0, 600000, 0); pc_idle_in_t x = {.closed = true, .shunt_ok = true, .current_ma = 450};
      pc_idle_out_t o = run(&s, &x, 100 * H); T(!o.off && o.left_s == 0, "closed limit 0 (never, until FW-4): never off"); }
    { pc_idle_t s; pc_idle_init(&s, 4 * H, 600000, 0); pc_idle_in_t x = {.closed = false, .shunt_ok = true};
      pc_idle_out_t o = run(&s, &x, 599000); T(!o.off, "open: not off before 10 min"); o = run(&s, &x, 601000); T(o.off, "open: off at 10 min"); }
    { pc_idle_t s; pc_idle_init(&s, 4 * H, 600000, 0); pc_idle_in_t x = {.closed = false, .shunt_ok = true};
      run(&s, &x, 500000); x.closed = true; x.current_ma = 450; pc_idle_out_t o = pc_idle_step(&s, &x); T(!o.off && o.left_s == 4 * 3600, "a close restarts the timer on the closed limit"); }
    { pc_idle_t s; pc_idle_init(&s, 4 * H, 600000, 0xFFFF0000u); pc_idle_in_t x = {.now_ms = 0xFFFF0000u, .closed = false, .shunt_ok = true};
      pc_idle_out_t o = {0}; uint32_t k = 0;
      for (; k < 700; k++, x.now_ms += 1000) { o = pc_idle_step(&s, &x); if (o.off) break; }
      T(o.off && k == 600, "ms counter wraps 65 s in: off at exactly 10 min, not early or never"); }
    { pc_idle_t s; pc_idle_init(&s, 1 * H, 600000, 0); pc_idle_in_t x = {.closed = true, .shunt_ok = true, .current_ma = 450};   /* FW-4: 1 h */
      pc_idle_out_t o = run(&s, &x, 30 * 60000); x.current_ma = 550; o = run(&s, &x, 2 * H); T(o.off, "default 0.5 A band: a 100 mA load counts as idle, off after 1 h");
      pc_idle_init(&s, 1 * H, 600000, 0); s.band_ma = 150; x.current_ma = 450; run(&s, &x, 30 * 60000); x.current_ma = 650; o = run(&s, &x, 2 * H); T(!o.off, "band narrowed to 0.15 A: a 200 mA load keeps the pack on"); }
    { pc_idle_t s; pc_idle_init(&s, 1 * H, 600000, 0); pc_idle_in_t x = {.closed = true, .shunt_ok = true, .current_ma = 5450};   /* review B1: a 60 W load already running at the close */
      pc_idle_out_t o = run(&s, &x, 3 * H); T(!o.off && !s.base_ok, "load running from the close: never learned as own draw, never off");
      x.current_ma = 450; o = run(&s, &x, 3 * H + 30000); T(!o.off && !s.base_ok, "load removed: still learning 30 s later (window restarted by the load)");
      o = run(&s, &x, 3 * H + 60000 + 1000); T(!o.off && s.base_ok && s.base_ma == 450, "own draw learned 1 min after the load stopped");
      o = run(&s, &x, 4 * H + 62000); T(o.off, "then off 1 h later"); }
    { pc_idle_t s; pc_idle_init(&s, 1 * H, 600000, 0); pc_idle_in_t x = {.closed = true, .shunt_ok = true, .ac = true, .current_ma = -25000};   /* review M1: closed while charging */
      run(&s, &x, 2 * H); T(!s.base_ok, "charging from the close: nothing learned");
      x.ac = false; x.current_ma = 450; pc_idle_out_t o = run(&s, &x, 3 * H + 62000); T(o.off, "charger unplugged: learns own draw, off 1 h later"); }
    { pc_idle_t s; pc_idle_init(&s, 1 * H, 600000, 0); pc_idle_in_t x = {.closed = true, .shunt_ok = true, .current_ma = 1250};   /* router (0.8 A) running at the close: learned as own draw */
      run(&s, &x, 30 * 60000); x.current_ma = 450; pc_idle_out_t o = run(&s, &x, 30 * 60000 + 5000); T(!o.off && s.base_ok, "router unplugged: a few seconds below the baseline don't relearn yet");
      o = run(&s, &x, 30 * 60000 + 12000); T(!o.off && !s.base_ok, "router unplugged 10 s: learns again");
      o = run(&s, &x, 30 * 60000 + H + 75000); T(o.off, "then off 1 h after learning"); }
    { pc_idle_t s; pc_idle_init(&s, 1 * H, 600000, 0); pc_idle_in_t x = {.closed = false, .shunt_ok = true, .web = true};
      pc_idle_out_t o = run(&s, &x, H); T(!o.off, "contactor open, dashboard being read: stays on");
      pc_idle_init(&s, 1 * H, 600000, 0); x = (pc_idle_in_t){.closed = true, .shunt_ok = true, .current_ma = 450, .web = true};
      o = run(&s, &x, 2 * H); T(o.off, "contactor closed: an open dashboard tab does not hold off auto-off"); }
    { pc_idle_t s; pc_idle_init(&s, 1 * H, 600000, 0); pc_idle_in_t x = {.closed = true, .shunt_ok = true, .ac = true, .current_ma = 450};   /* AC present, quiet current (charger idle) */
      run(&s, &x, 2 * H); T(!s.base_ok, "AC present: nothing learned even at a quiet current"); }
    { pc_idle_t s; pc_idle_init(&s, 1 * H, 600000, 0); pc_idle_in_t x = {.closed = false, .shunt_ok = true, .hold = true};   /* review 2 B1 */
      pc_idle_out_t o = run(&s, &x, 3 * H); T(!o.off, "fault latched (hold): never off");
      x.hold = false; x.current_ma = 8000; o = run(&s, &x, 4 * H); T(!o.off, "open but 8 A flowing (a weld): never off");
      x.current_ma = 30; o = run(&s, &x, 4 * H + 601000); T(o.off, "open, board draw only: off 10 min later"); }
    { pc_idle_t s; pc_idle_init(&s, 1 * H, 600000, 0); pc_idle_in_t x = {.closed = true, .current_ma = 450}; pc_idle_out_t o = {0};   /* review 2 M1, M2: 100 Hz with one bad frame a minute and bursts */
      for (uint32_t k = 0; x.now_ms < 2 * H && !o.off; k++, x.now_ms += 10) {
          x.shunt_ok = k % 6000 != 0;                                                      /* one bad SPI frame a minute */
          x.current_ma = k % 50 < 5 ? 2950 : 200;                                          /* saving-mode bursts: 2.95 A for 50 ms in every 0.5 s, 0.45 A average */
          o = pc_idle_step(&s, &x); }
      T(o.off && x.now_ms < H + 70000 + 2000, "one bad frame a minute and inverter bursts: learns and switches off on time"); }
    { pc_idle_t s; pc_idle_init(&s, 1 * H, 600000, 0); pc_idle_in_t x = {.closed = true, .shunt_ok = true, .current_ma = 450};   /* review 2 M3: the repeat */
      pc_idle_out_t o = run(&s, &x, H + 61000); T(o.off && o.ask, "due: asks");
      x.now_ms += 1000; o = pc_idle_step(&s, &x); T(o.off && !o.ask, "asks once, not every tick");
      for (; x.now_ms < H + 61000 + 61000 && !o.ask; x.now_ms += 1000) { o = pc_idle_step(&s, &x); }
      T(o.ask && x.now_ms >= H + 61000 + 60000, "asks again 60 s later");
      x.activity = true; o = pc_idle_step(&s, &x); T(!o.off && !o.ask, "used again: not due, no ask"); }
    { pc_idle_t s; pc_idle_init(&s, 1 * H, 600000, 0); pc_idle_in_t x = {.closed = true, .shunt_ok = true, .current_ma = 450};   /* after learning: AC, lost reading */
      run(&s, &x, 2 * 60000); x.ac = true; pc_idle_out_t o = run(&s, &x, 3 * H); T(!o.off && s.base_ok, "learned, then AC plugged at a quiet current: never off");
      x.ac = false; x.shunt_ok = false; o = run(&s, &x, 6 * H); T(!o.off, "learned, then no current reading for hours: never off blind"); }
    { pc_idle_t s; pc_idle_init(&s, 1 * H, 600000, 0); pc_idle_in_t x = {.closed = true, .shunt_ok = true, .current_ma = -3000};   /* charging from DC (no AC sensed) at the close */
      run(&s, &x, 2 * H); T(!s.base_ok, "3 A into the pack: not learned as own draw"); }
    printf("idle: %d checks, %d failures\n", n, f);
    return f != 0;
}
