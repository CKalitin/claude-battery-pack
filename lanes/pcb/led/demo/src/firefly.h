// Firefly: one button. A firefly flutters through a dark cave, between crystals from the roof and the floor that shine when its light reaches them.
// Each tap is one wing beat. Touching a crystal or the floor ends the flight. Nobody there for 6 s: it flies by itself.
#pragma once
struct Gate { float x; int mid; bool past; };
static Gate gt[3]; static float fy, fv; static int ffEnd, ffBeat; static bool ffGo;
static const int FX = 5, GW = 5;                       // the firefly's column, a crystal's width
static float ffHalf() { return scoreA < 40 ? 6.6f - scoreA * 0.06f : 4.2f; }                // half the opening
static float ffSpeed() { return (6.4f + (scoreA < 40 ? scoreA * 0.08f : 3.2f)) * TICK / 1000; }
static int nextMid(int from) { int m; do m = 8 + rnd(18); while (abs(m - from) > 9 || abs(m - from) < 2); return m; }
static void fireflyNew() {
  scoreA = 0; ffEnd = ffBeat = 0; ffGo = false; fy = 15; fv = 0; actEdge = false; int m = 16;
  for (int i = 0; i < 3; i++) { m = nextMid(m); gt[i] = {(float)(W + 4 + 14 * i), m, false}; }
}
static float reach(int c) { return c == 2 ? 0 : c == 1 || c == 3 ? 1 : 3; }                 // crystals are pointed: the outer columns are shorter
static bool rock(int x, int y) {
  if (y >= H - 2) return true;
  for (auto &g : gt) { const int c = x - (int)lroundf(g.x); if (c >= 0 && c < GW && fabsf(y - g.mid) > ffHalf() + reach(c)) return true; }
  return false;
}
static void fireflyTick(uint32_t now) {
  if (fingerOn[0] && now - fingerT[0] > 6000) fingerOn[0] = false;
  const bool human = fingerOn[0];
  if (ffEnd) { if (--ffEnd == 0) fireflyNew(); if (ffEnd > 1000 / TICK) actEdge = false; else if (ffEnd && actEdge) fireflyNew(); return; }   // a tap skips the last second
  bool beat = false;
  if (human) { beat = actEdge; actEdge = false; if (beat) ffGo = true; }
  else {
    ffGo = true; const Gate *n = nullptr; for (auto &g : gt) if (g.x + GW > FX - 1 && (!n || g.x < n->x)) n = &g;
    beat = fy + fv * 2 > n->mid + 1.6f && fv > -0.1f;
  }
  if (!ffGo) { fy = 15 + sinf(now * 0.004f); return; }                                      // hovers until the first tap
  if (beat) fv = -0.56f, ffBeat = 6; else if (ffBeat) ffBeat--;
  fv += 0.046f; if (fv > 0.55f) fv = 0.55f;
  fy += fv; if (fy < 0) fy = 0, fv = 0;
  float last = 0; int m = 16; for (auto &g : gt) { g.x -= ffSpeed(); if (g.x > last) last = g.x, m = g.mid; }
  for (auto &g : gt) { if (!g.past && g.x + GW <= FX) { g.past = true; scoreA++; if (human && scoreA > scoreB) scoreB = scoreA; } if (g.x < -GW) g = {last + 14, nextMid(m), false}; }
  const int y = (int)lroundf(fy); if (rock(FX, y) || rock(FX + 1, y) || rock(FX, y + 1) || rock(FX + 1, y + 1)) ffEnd = 2600 / TICK;
}
static void fireflyDraw(uint32_t now) {
  static const C HUE[5] = {{10, 0, 34}, {0, 20, 30}, {34, 0, 16}, {0, 28, 10}, {34, 14, 0}};  // another cave every 10 gates
  const C k = HUE[scoreA / 10 % 5]; const float gx = FX + 0.5f, gy = fy + 0.5f, pulse = 0.85f + 0.15f * sinf(now * 0.006f); clr();
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
    const float d2 = (x - gx) * (x - gx) + (y - gy) * (y - gy), near_ = ffEnd ? 0 : pulse * clampf(1 - d2 / 90, 0, 1);
    if (rock(x, y)) { const float s = 0.28f + 0.9f * near_ + ((x * 7 + y * 5) % 11 == 0 ? 0.25f : 0); fb[y][x] = {(uint8_t)(k.r * s), (uint8_t)(k.g * s), (uint8_t)(k.b * s)}; }
    else if (d2 < 14 && !ffEnd) { const float s = pulse * (1 - d2 / 14); fb[y][x] = {(uint8_t)(6 * s), (uint8_t)(7 * s), 0}; }
  }
  if (ffEnd) { const float t = 1 - ffEnd * TICK / 2600.0f; if (t < 0.35f) boom(gx, gy, t / 0.35f); num(scoreA, 26, {50, 50, 40}); return; }
  const C w = ffBeat ? C{30, 36, 44} : C{8, 10, 14};
  for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) splat(FX + i, fy + j, i ? C{60, 50, 8} : C{44, 60, 0});
  splat(FX, fy + (ffBeat ? 2 : -1), w); splat(FX - 1, fy + (ffBeat ? 2 : -1), w);
}
