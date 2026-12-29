// Alien shooter after Blastar (1984): freighters cross the top and drop hydrogen bombs and status beams, one ship below shoots back.
// Slide moves the ship, the button fires (held: again and again). Nobody there for 6 s: it plays by itself.
#pragma once
static volatile bool actHeld = false, actEdge = false; static volatile uint32_t actT;     // the button on the page
static inline void act(bool on, uint32_t now) {
  if (on && !actHeld) actEdge = true;
  actHeld = on; actT = now;
  if (on && !fingerOn[0]) finger(0, (int)((pad[0] - HALF) / (W - 1 - 2 * HALF) * 1000), now); else if (on) fingerT[0] = now;
}
struct Alien { float x, y, v; int kind, boom, wait; };
struct Shot { float x, y; int kind; };                 // 0 none, 1 mine, 2 bomb, 3 beam
static Alien al[2]; static Shot shot[12];
static int alLives, alHurt, alStun, alEnd, alLoad, alHits[3];                             // alHits: for the test
static const uint8_t SHAPE[3][4] = {{0b0011100, 0b0111110, 0b1101011, 0b1111111}, {0b0100010, 0b0111110, 0b1101011, 0b0100010}, {0b0001000, 0b0111110, 0b1010101, 0b0111110}};
static const C AC[3] = {{0, 44, 6}, {46, 0, 26}, {44, 22, 0}};
static const int SHIP_Y = 29;                          // its nose; it is 3 high
static int alLevel() { return scoreA / 8; }
static void alSpawn(int s) {
  Alien &a = al[s]; const bool left = rnd(2); const int two = alLevel() > 0;
  a.v = (7.0f + (alLevel() > 7 ? 7 : alLevel()) + rnd(3)) * TICK / 1000 * (left ? 1 : -1); a.x = left ? -4 : W + 3; a.y = two ? s * 5 : rnd(5); a.kind = rnd(3); a.boom = 0; a.wait = (300 + rnd(900)) / TICK;
}
static void alienNew() { scoreA = 0; scoreB = alLives = 5; alHurt = alStun = alEnd = alLoad = 0; actEdge = false; pad[0] = 10; memset(shot, 0, sizeof shot); alSpawn(0); alSpawn(1); }
static bool alShoot(float x, float y, int kind) { for (auto &s : shot) if (!s.kind) { s = {x, y, kind}; return true; } return false; }
static void alienTick(uint32_t now) {
  if (alEnd) { if (--alEnd == 0) alienNew(); return; }
  if (actHeld && now - actT > 1500) actHeld = false;   // the phone went away with the button down
  const int n = alLevel() > 0 ? 2 : 1; const bool human = fingerOn[0];
  // the board's own pilot: under where the freighter will be, but away from what falls
  float aim = 10; bool good = false; float best = 99;
  for (int s = 0; s < n; s++) if (!al[s].wait && !al[s].boom) { const float at = al[s].x + al[s].v * (SHIP_Y - al[s].y - 2) / 0.65f, d = fabsf(at - pad[0]); if (at > 1 && at < W - 2 && d < best) best = d, aim = at, good = d < 2; }
  if (!human) for (auto &s : shot) if (s.kind > 1 && s.y > 17 && s.y < 32 && fabsf(s.x - pad[0]) < 3.6f) { aim = s.x < pad[0] || s.x > W - 6 ? pad[0] + 5 : pad[0] - 5; if (s.x < 5) aim = pad[0] + 5; }
  if (alHurt) { if (--alHurt == 0) { if (!alLives) { alEnd = 4000 / TICK; return; } } }
  else if (alStun) alStun--;
  else {
    padStep(0, aim, 11.0f * TICK / 1000, now);
    if (alLoad) alLoad--;
    int mine = 0; for (auto &s : shot) mine += s.kind == 1;
    if (!alLoad && mine < 3 && (human ? actEdge || actHeld : good) && alShoot(pad[0], SHIP_Y - 1, 1)) { alLoad = (human ? 300 : 550) / TICK; actEdge = false; }
  }
  for (int s = 0; s < n; s++) { Alien &a = al[s];
    if (a.wait) { a.wait--; continue; }
    if (a.boom) { if (--a.boom == 0) alSpawn(s); continue; }
    a.x += a.v; if (a.x < -5 || a.x > W + 4) { alSpawn(s); continue; }
    if (a.x > 1 && a.x < W - 2 && !alHurt && rnd(1000) < (uint32_t)(fabsf(a.x - pad[0]) < 5 ? 34 : 13) + 2 * alLevel()) { int up = 0; for (auto &q : shot) up += q.kind > 1; if (up < 2 + alLevel() / 2 && up < 7) alShoot(a.x, a.y + 4, rnd(4) ? 2 : 3); }
  }
  for (auto &q : shot) if (q.kind) {
    q.y += q.kind == 1 ? -0.65f : q.kind == 2 ? 0.27f + 0.015f * (alLevel() > 8 ? 8 : alLevel()) : 0.5f;
    if (q.y < -1 || q.y > H) { q.kind = 0; continue; }
    if (q.kind == 1) {
      for (int s = 0; s < n && q.kind; s++) { Alien &a = al[s]; if (!a.wait && !a.boom && fabsf(q.x - a.x) < 3.9f && q.y >= a.y - 0.5f && q.y < a.y + 4) { a.boom = 500 / TICK; q.kind = 0; scoreA++; } }
      for (auto &b : shot) if (q.kind && b.kind == 2 && fabsf(b.x - q.x) < 1.3f && fabsf(b.y - q.y) < 1.2f) { b.kind = 0; q.kind = 0; }
    } else if (!alHurt && fabsf(q.x - pad[0]) < 2.4f && q.y > SHIP_Y - 0.5f && q.y < SHIP_Y + 3) {
      alHits[q.kind - 1]++; if (q.kind == 3) { alStun = 1000 / TICK; q.kind = 0; } else { alHurt = 1200 / TICK; alStun = 0; scoreB = --alLives; for (auto &b : shot) b.kind = 0; }
    }
  }
}
static void boom(float x, float y, float t) {          // t from 0 to 1: a ring that grows and fades
  for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) { const float d = fabsf(hypotf(i - x, j - y) - t * 5); if (d < 1.2f) mix(i, j, {60, (uint8_t)(34 * (1 - t)), 0}, (1 - d / 1.2f) * (1 - t * 0.8f)); }
}
static void alienDraw(uint32_t now) {
  clr();
  for (int i = 0; i < 14; i++) { const int x = i * 8 % W, y = (i * 13 + now / 400) % 28; fb[y][x] = {2, 2, (uint8_t)(3 + (i & 1) * 2)}; }
  if (alEnd) { num(scoreA, 26, (alEnd * TICK / 300) & 1 ? C{50, 8, 0} : C{40, 40, 40}); return; }
  for (int s = 0; s < (alLevel() > 0 ? 2 : 1); s++) { const Alien &a = al[s]; if (a.wait) continue;
    if (a.boom) { boom(a.x, a.y + 1.5f, 1 - a.boom * TICK / 500.0f); continue; }
    const int x0 = (int)lroundf(a.x) - 3, y0 = (int)a.y;
    for (int r = 0; r < 4; r++) for (int i = 0; i < 7; i++) if (SHAPE[a.kind][r] >> (6 - i) & 1) dot(x0 + i, y0 + r, r == 2 && (i + now / 150) % 4 == 0 ? C{50, 50, 50} : AC[a.kind]);
  }
  for (auto &q : shot) if (q.kind == 1) { splat(q.x, q.y, {50, 50, 20}); splat(q.x, q.y + 1, {24, 24, 6}); }
    else if (q.kind == 2) { splat(q.x, q.y, {75, 10, 0}); splat(q.x, q.y - 1, {40, 4, 0}); }
    else if (q.kind == 3) for (int k = 0; k < 4; k++) splat(q.x, q.y - k, {(uint8_t)(30 - 6 * k), 0, (uint8_t)(60 - 12 * k)});
  for (int i = 0; i < alLives; i++) dot(1 + 2 * i, 33, {0, 16, 20});
  if (alHurt) { if (alHurt * TICK > 400) boom(pad[0], SHIP_Y + 1, 1 - (alHurt * TICK - 400) / 800.0f); return; }
  const int x = (int)lroundf(pad[0]); const C c = alStun ? ((now / 80) & 1 ? C{40, 0, 60} : C{8, 0, 14}) : C{0, 34, 44};
  dot(x, SHIP_Y, alStun ? c : C{50, 50, 50}); for (int i = -1; i < 2; i++) dot(x + i, SHIP_Y + 1, c); for (int i = -2; i < 3; i++) if (i) dot(x + i, SHIP_Y + 2, c);
  if (!alStun && (now / 60) & 1) dot(x, SHIP_Y + 2, {60, 20, 0});
}
