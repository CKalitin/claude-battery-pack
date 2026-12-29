// Jump and run in the manner of the old side-scrollers: run right, jump pits and pipes, stomp the walkers, hit the yellow blocks, reach the flag.
// Own levels, made from the level number, so each one is always the same. Board upright: the play is in rows 20 to 33, nearly free of gaps.
// Positions are in 1/256 LED (the chip has no floating point unit). Nobody there for 6 s: it plays by itself, by trying its next jump ahead of time.
#pragma once
enum { AIR, SOIL, BRICK, PRIZE, USED, PIPE, STONE, COIN, CASTLE };
static const int LONG = 210, TOP = 14, FLOOR = 32, FLAG = LONG - 9, NE = 24, U = 256;
static uint8_t lvl[LONG][H - TOP];
struct Run { int x, y, vx, vy, air; bool ground, left; };
struct Walk { int x, y, v, home; uint8_t st; };        // st: 0 gone, 1 walks, more: squashed, counting down
static Run me; static Walk en[NE]; static int nEn, seg[40], nSeg, cam, ruLevel, ruLives, ruDead, ruWin, ruEnd, ruShow, ruPress, ruStep;
static volatile int walkDir = 0; static volatile uint32_t walkT;
static inline void walk(int d, uint32_t now) { walkDir = d; walkT = now; if (d && !fingerOn[0]) finger(0, 500, now); else if (d) fingerT[0] = now; }
static int tile(int c, int r) { return c < 0 || c >= LONG ? (int)STONE : r < TOP || r >= H ? (int)AIR : lvl[c][r - TOP]; }
static bool solid(int c, int r) { const int t = tile(c, r); return t && t < COIN; }
static void put_(int c, int r, int t) { if (c >= 0 && c < LONG && r >= TOP && r < H) lvl[c][r - TOP] = t; }
static uint32_t ls; static int lr(int n) { ls ^= ls << 13; ls ^= ls >> 17; ls ^= ls << 5; return ls % n; }
static void foe(int c, int r) { if (nEn < NE) { en[nEn++] = {c * U, (r - 2) * U, -(18 + 2 * (ruLevel > 8 ? 8 : ruLevel)), c * U, 1}; } }
static void column(int c, bool ground) { for (int r = FLOOR; r < H; r++) put_(c, r, ground ? SOIL : AIR); }
static void levelMake() {
  memset(lvl, 0, sizeof lvl); nEn = nSeg = 0; ls = 7919 * ruLevel + 12345; for (int i = 0; i < 9; i++) lr(2);
  for (int c = 0; c < LONG; c++) column(c, true);
  const int hard = ruLevel > 8 ? 8 : ruLevel; int c = 10, was = -1; seg[nSeg++] = 1;
  while (c < LONG - 46) {
    int k; do k = lr(6); while (k == was); was = k; seg[nSeg++] = c; c += 4;                  // every piece starts with 4 LEDs of flat ground
    if (k == 0) { foe(c + 5, FLOOR); if (hard > 1) foe(c + 9, FLOOR); for (int i = 0; i < 3; i++) put_(c + 2 + 2 * i, 28, COIN); c += 11; }
    else if (k == 1) { const int w = 3 + lr(1 + (hard > 4 ? 2 : hard / 2)); for (int i = 0; i < w; i++) column(c + i, false), put_(c + i, i && i < w - 1 ? 25 : 26, COIN); c += w + 2; }
    else if (k == 2) { const int w = 5 + lr(3), p = lr(w); for (int i = 0; i < w; i++) put_(c + i, 26, i == p || i == (p + 3) % w ? PRIZE : BRICK); foe(c + w + 2, FLOOR); c += w + 4; }
    else if (k == 3) { const int h = 3 + lr(hard > 2 ? 2 : 1); for (int n = 0; n < 1 + (hard > 1); n++) { for (int i = 0; i < 3; i++) for (int j = 0; j < h; j++) put_(c + i, FLOOR - 1 - j, PIPE); if (!n) foe(c + 8, FLOOR); c += 11; } c -= 4; }
    else if (k == 4) { const int h = 3 + lr(2), pit = hard > 1 ? 3 : 0; for (int s = 0; s < h; s++) for (int j = 0; j <= s; j++) for (int i = 0; i < 2; i++) put_(c + 2 * s + i, FLOOR - 1 - j, STONE), put_(c + 4 * h + pit - 1 - 2 * s - i, FLOOR - 1 - j, STONE);
      for (int i = 0; i < pit; i++) column(c + 2 * h + i, false);
      c += 4 * h + pit; }
    else { const int n = 1 + (hard > 3); const int w = 4 + n * 7; for (int i = 0; i < w; i++) column(c + i, false);
      for (int m = 0; m < n; m++) for (int i = 0; i < 4; i++) put_(c + 4 + 7 * m + i, 29, BRICK), i % 3 ? put_(c + 4 + 7 * m + i, 27, COIN) : (void)0;
      c += w; }
  }
  seg[nSeg++] = c; for (int s = 0; s < 4; s++) for (int j = 0; j <= s; j++) for (int i = 0; i < 2; i++) put_(LONG - 22 + 2 * s + i, FLOOR - 1 - j, STONE);
  for (int i = 0; i < 5; i++) for (int r = i % 2 ? 28 : 27; r < FLOOR; r++) if (i != 2 || r < 30) put_(LONG - 6 + i, r, CASTLE);
}
static void runnerPlace(int c) { me = {c * U, (FLOOR - 3) * U, 0, 0, 0, true, false}; cam = c > 5 ? c - 5 : 0; for (int i = 0; i < nEn; i++) if (en[i].st) en[i].x = en[i].home, en[i].st = 1; ruPress = 0; actEdge = false; }
static void levelStart() { levelMake(); runnerPlace(2); ruShow = 1500 / TICK; ruDead = ruWin = 0; }
static void runnerNew() { ruLevel = 1; scoreA = 0; scoreB = ruLives = 3; ruEnd = 0; walkDir = 0; levelStart(); }
static int gain, lastCoin;
static void got(int c, int r, bool dry, int left) { if (dry) { if (lastCoin != c * 100 + r) gain++, lastCoin = c * 100 + r; } else { put_(c, r, left); scoreA++; } }
// one step of runner and walkers; 1 = dead, 2 = at the flag. dry: only thinking about it
static int runStep(Run &p, Walk *e, int dir, bool jump, bool hold, bool dry, int wall) {
  const int aim = dir * 48, by_ = p.ground ? 7 : 5; p.vx += clampf(aim - p.vx, -by_, by_); if (dir) p.left = dir < 0;
  int nx = p.x + p.vx; if (nx < wall) nx = wall, p.vx = 0;
  const int r0 = p.y >> 8, r1 = (p.y + 3 * U - 1) >> 8, side = p.vx > 0 ? (nx + 2 * U - 1) >> 8 : nx >> 8;
  if (p.vx) for (int r = r0; r <= r1; r++) if (solid(side, r)) { nx = p.vx > 0 ? (side - 2) * U : (side + 1) * U; p.vx = 0; break; }
  p.x = nx;
  if (jump && p.air < 4) { p.vy = -244; p.air = 9; } else { p.vy += 15; if (p.vy < -100 && !hold) p.vy = -100; if (p.vy > 235) p.vy = 235; }
  int ny = p.y + p.vy; const int c0 = p.x >> 8, c1 = (p.x + 2 * U - 1) >> 8, end = p.vy > 0 ? (ny + 3 * U - 1) >> 8 : ny >> 8; p.ground = false;
  bool hit = false; for (int c = c0; c <= c1; c++) hit |= solid(c, end);
  if (hit && p.vy > 0) { ny = (end - 3) * U; p.vy = 0; p.ground = true; }
  else if (hit) { ny = (end + 1) * U; p.vy = 0; int c = (p.x + U) >> 8; if (!solid(c, end)) c = solid(c0, end) ? c0 : c1;
    const int t = tile(c, end); if (t == PRIZE) got(c, end, dry, USED); else if (t == BRICK && !dry && end < 28) put_(c, end, AIR); }
  p.y = ny; if (p.ground) p.air = 0; else if (p.air < 9) p.air++;
  if (p.y > 35 * U) return 1;
  for (int c = p.x >> 8; c <= (p.x + 2 * U - 1) >> 8; c++) for (int r = p.y >> 8; r <= (p.y + 3 * U - 1) >> 8; r++) if (tile(c, r) == COIN) got(c, r, dry, AIR);
  for (int i = 0; i < nEn; i++) { Walk &w = e[i]; if (!w.st) continue; if (w.st > 1) { if (--w.st == 1) w.st = 0; continue; }
    if (w.x - p.x > 21 * U || p.x - w.x > 12 * U) continue;
    const int x = w.x + w.v, c = w.v < 0 ? x >> 8 : (x + 2 * U - 1) >> 8, r = w.y >> 8; if (solid(c, r + 1) || !solid(c, r + 2)) w.v = -w.v; else w.x = x;
    if (abs(w.x - p.x) < 2 * U - 60 && p.y + 3 * U > w.y + 40 && p.y < w.y + 2 * U) { if (p.vy > 0 && p.y + 3 * U < w.y + 320) { w.st = 14; p.vy = hold ? -200 : -140; p.air = 9; if (dry) gain++; else scoreA++; } else return 1; }
  }
  return (p.x >> 8) + 1 >= FLAG ? 2 : 0;
}
static int autoDir, autoHold;                          // the board's own player
static bool think() {                                  // true: jump now, held for autoHold steps
  static const int K[6] = {0, 2, 6, 10, 17, -1}; static Walk w[NE]; int best = -1 << 30, pick = 0;
  for (int o = 0; o < 6; o++) {
    Run p = me; memcpy(w, en, sizeof w); gain = 0; lastCoin = -1; const int k = K[o]; int t = 0, on = 0, res = 0;
    for (; t < (k > 0 ? 60 : 14) && !res && on < 3; t++) { res = runStep(p, w, k < 0 ? 0 : 1, k > 0 && !t, t < k, true, cam * U); if (k > 0 && t > k && p.ground) on++; }
    const int v = res == 1 ? -100000 + t * 100 : k < 0 ? -50 : k == 0 ? (p.x - me.x > 3 * U / 2 ? 1000 : -100) : (p.x - me.x) / t + gain * 1100 - k;   // walk if that works, jump for prizes or when it doesn't
    if (v > best) best = v, pick = o;
  }
  autoDir = K[pick] < 0 ? 0 : 1; autoHold = K[pick]; return K[pick] > 0;
}
static void runnerTick(uint32_t now) {
  if (ruEnd) { if (--ruEnd == 0) runnerNew(); return; }
  if (ruShow) ruShow--;
  if (ruDead) { me.vy += 15; me.y += me.vy; if (--ruDead) return;
    scoreB = --ruLives; if (!ruLives) { ruEnd = 4000 / TICK; return; }
    int c = seg[0]; for (int i = 0; i < nSeg; i++) if (seg[i] <= (me.x >> 8) - 6) c = seg[i]; runnerPlace(c + 1); return; }
  if (ruWin) { runStep(me, en, me.x >> 8 < LONG - 5, false, false, false, 0); if (--ruWin == 0) { ruLevel++; levelStart(); } return; }
  if (fingerOn[0] && now - fingerT[0] > 6000) fingerOn[0] = false;
  if (now - actT > 1500) actHeld = false;
  if (now - walkT > 1500) walkDir = 0;
  int dir, res; bool jump, hold;
  if (fingerOn[0]) { if (actEdge) ruPress = 6, actEdge = false; dir = walkDir == 1 ? -1 : walkDir == 2; jump = ruPress && me.air < 4; hold = actHeld; if (jump) ruPress = 0; else if (ruPress) ruPress--; }
  else { jump = me.ground && think(); dir = autoDir; hold = jump || autoHold > 0; if (!me.ground || jump) autoHold--; }
  res = runStep(me, en, dir, jump, hold, false, cam * U);
  if (me.ground && me.vx) ruStep++;
  const int c = (me.x >> 8) - 7; if (c > cam) cam = c; if (cam > LONG - W) cam = LONG - W;
  if (res == 1) { ruDead = 1100 / TICK; me.vy = me.y > 34 * U ? 0 : -200; } else if (res == 2) ruWin = 2600 / TICK;
}
static void runnerDraw(uint32_t now) {
  static const C TC[9] = {{0, 0, 0}, {22, 7, 0}, {30, 8, 2}, {52, 30, 0}, {10, 6, 3}, {4, 20, 34}, {16, 13, 11}, {55, 34, 0}, {14, 14, 16}};
  if (ruEnd) { clr(); num(scoreA, 26, (ruEnd * TICK / 300) & 1 ? C{50, 8, 0} : C{40, 40, 40}); return; }
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) fb[y][x] = {0, 1, 5};
  for (int x = 0; x < W; x++) { const int s = (x + cam / 3) % 17, h = (x + cam / 2) % 26; if (s < 7) fb[3][x] = {8, 8, 10}; if (s > 0 && s < 5) fb[2][x] = {8, 8, 10};      // clouds and hills, slower than the ground
    for (int r = 0; r < 4 && h < 9; r++) if (abs(h - 4) + r < 5) fb[FLOOR - 1 - r][x] = {0, 5, 1}; }
  for (int x = 0; x < W; x++) { const int c = cam + x; for (int r = TOP; r < H; r++) { const int t = tile(c, r); if (!t) continue; C q = TC[t];
      if (t == SOIL && r == FLOOR) q = {4, 20, 0}; else if (t == SOIL && (c + r) & 1) q = {14, 4, 0};
      if (t == BRICK && c & 1) q = {20, 5, 1};
      if (t == PRIZE && (now / 180) % 4 == 0) q = {60, 50, 16};
      if (t == PIPE && tile(c, r - 1) != PIPE) q = {24, 44, 56};
      if (t == COIN && ((now / 120) + c) % 5 == 0) q = {60, 56, 30};
      fb[r][x] = q; }
    if (c == FLAG) { for (int r = 21; r < FLOOR; r++) fb[r][x] = {24, 24, 24}; }
    const int f = 22 + (ruWin ? (2600 / TICK - ruWin) / 5 : 0), F = f > 28 ? 28 : f; if (c >= FLAG - 3 && c < FLAG) for (int r = 0; r < 3; r++) if (c >= FLAG - 3 + r) fb[F + r][x] = {0, 44, 8}; }
  for (int i = 0; i < nEn; i++) if (en[i].st) { const int x = (en[i].x + U / 2 >> 8) - cam, y = en[i].y >> 8; const bool a = (now / 200) & 1;
    if (en[i].st == 1) { dot(x, y, {44, 0, 30}); dot(x + 1, y, {44, 0, 30}); dot(x, y + 1, a ? C{44, 30, 24} : C{8, 0, 5}); dot(x + 1, y + 1, a ? C{8, 0, 5} : C{44, 30, 24}); } else { dot(x, y + 1, {20, 0, 14}); dot(x + 1, y + 1, {20, 0, 14}); } }
  if (!(ruWin && me.x >> 8 >= LONG - 5)) { const int x = (me.x + U / 2 >> 8) - cam, y = (me.y + U / 2) >> 8, f = me.left ? 0 : 1; const bool s = me.ground && me.vx && (ruStep / 4) & 1;
    dot(x + f, y, {0, 44, 60}); dot(x + 1 - f, y, {50, 50, 50}); dot(x + f, y + 1, {64, 22, 0}); dot(x + 1 - f, y + 1, {30, 30, 34});   // an astronaut: visor, helmet, orange suit, pack
     dot(x, y + 2, s ? C{16, 5, 0} : C{64, 22, 0}); dot(x + 1, y + 2, {64, 22, 0}); }
  for (int i = 0; i < ruLives; i++) dot(1 + 2 * i, 0, {50, 0, 0});
  if (ruShow) num(ruLevel, 4, {50, 50, 50});
}
