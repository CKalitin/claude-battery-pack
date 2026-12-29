// Battle: two armies fight by themselves, drawn for a very coarse screen. Black ground, few and big things, one meaning a colour:
// cyan army from the top, orange from the bottom; soldier 2 x 2, tank 5 x 5 with a white barrel; grey = rock, blue = river (black gap = crossing), white = shots, red = blood.
// The bar at each end is the headquarters: it loses LEDs as it is hit, and when it is gone the other army raises its flag. Whole numbers only.
#pragma once
enum { OPEN, RIVER, ROCK, HQ };
struct Man { int8_t x, y; uint8_t hp, step, load, hold, hit; };                            // x, y: upper left LED
struct Tank { int8_t x, y, bx, by; int16_t hp; uint8_t step, load, hit; };                 // x, y: the middle
struct Round { int x, y, vx, vy; uint8_t side, shell, life; };
struct Bang { int8_t x, y, r; uint8_t t; };
static const int MEN = 7, NS = 24, NX = 10, R1 = 14, R2 = 19, TANKHP = 20;                 // river rows
static uint8_t ter[H][W], blood[H][W]; static uint16_t fld[2][2][H][W]; static bool stale;  // steps to the enemy bar [side][tank]
static Man men[2][MEN]; static Tank tk[2]; static Round sh[NS]; static Bang bang[NX];
static int baT, hq[2], nextMan[2], nextTank[2], fallen[2], baWin, baOver; static long crushed, broken, tanksLost;       // the last three: for the test
static bool in(int x, int y) { return x >= 0 && x < W && y >= 0 && y < H; }
static int sgn(int v) { return (v > 0) - (v < 0); }
static int isqrt_(int v) { int r = 0; for (int b = 1 << 14; b; b >>= 1) if ((r + b) * (r + b) <= v) r += b; return r; }
static int cost(int x, int y, bool tank) {             // 0 = can't stand there; a tank may plan through rock, it shoots its way
  int c = 10; for (int j = tank ? -2 : 0; j < (tank ? 3 : 2); j++) for (int i = tank ? -2 : 0; i < (tank ? 3 : 2); i++) { if (!in(x + i, y + j)) return 0; const int t = ter[y + j][x + i]; if (t == RIVER || t == HQ || (t == ROCK && !tank)) return 0; if (t == ROCK) c += 3; }
  return c;
}
static void field(int s, bool tank) {
  static uint16_t q[1024]; static bool inQ[H][W]; static uint8_t c[H][W]; auto &f = fld[s][tank]; int a = 0, b = 0; memset(f, 255, sizeof f); memset(inQ, 0, sizeof inQ);
  const int goal = tank ? (s ? 5 : H - 6) : (s ? 4 : H - 6);
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) if ((c[y][x] = cost(x, y, tank)) && y == goal) f[y][x] = 0, q[b++ & 1023] = y * W + x, inQ[y][x] = true;
  while (a != b) { const int k = q[a++ & 1023], x = k % W, y = k / W; inQ[y][x] = false;
    for (int d = 0; d < 4; d++) { const int X = x + (d == 0) - (d == 1), Y = y + (d == 2) - (d == 3); if (!in(X, Y) || !c[Y][X] || f[y][x] + c[Y][X] >= f[Y][X]) continue; f[Y][X] = f[y][x] + c[Y][X]; if (!inQ[Y][X]) inQ[Y][X] = true, q[b++ & 1023] = Y * W + X; } }
}
static void burst(int x, int y, int r) { for (auto &b : bang) if (!b.t) { b = {(int8_t)x, (int8_t)y, (int8_t)r, 1}; return; } }
static void manDown(int s, Man &m, int r) {            // a red splash, bigger under a tank
  if (!m.hp) return; m.hp = 0; fallen[s]++;
  for (int j = -r; j <= r + 1; j++) for (int i = -r; i <= r + 1; i++) { const int d = (2 * i - 1) * (2 * i - 1) + (2 * j - 1) * (2 * j - 1); if (in(m.x + i, m.y + j) && ter[m.y + j][m.x + i] != RIVER && (d < 4 || (d < 8 * r * r + 4 && rnd(2)))) blood[m.y + j][m.x + i] = 255; }
}
static void hqHit(int s, int x, int n) {               // takes the n LEDs nearest to the hit
  if (baOver) return; if (baT > 1800) n *= 2; if (baT > 3000) n *= 2;     // after 45 and 75 s
  while (n-- > 0 && hq[s]) { int best = 99, X = 0, Y = 0; for (int j = 0; j < 2; j++) for (int i = 0; i < W; i++) { const int y = s ? H - 1 - j : j, d = 2 * abs(i - x) + (j ? 0 : 3); if (ter[y][i] == HQ && d < best) best = d, X = i, Y = y; } ter[Y][X] = OPEN; hq[s]--; }
  if (!hq[s]) baWin = !s, baOver = 9000 / TICK;
}
static void tankHit(int s, int d) { Tank &t = tk[s]; if (t.hp <= 0) return; t.hp -= d; t.hit = 5; if (t.hp <= 0) burst(t.x, t.y, 5), tanksLost++, nextTank[s] = 420 + rnd(240); }
static void blast(int x, int y, int side) {            // a shell lands
  burst(x, y, 3); int far = -1;
  for (int j = -2; j < 3; j++) for (int i = -2; i < 3; i++) if (in(x + i, y + j) && i * i + j * j < 7) { uint8_t &t = ter[y + j][x + i]; if (t == ROCK) t = OPEN, broken++, stale = true; if (t == HQ) far = y + j > H / 2; }
  if (far >= 0 && far != side) hqHit(far, x, 6);
  for (auto &m : men[!side]) if (m.hp && abs(2 * m.x + 1 - 2 * x) < 6 && abs(2 * m.y + 1 - 2 * y) < 6) manDown(!side, m, 1);
  if (abs(tk[!side].x - x) < 4 && abs(tk[!side].y - y) < 4) tankHit(!side, 7);
}
static void battleStart() {
  memset(blood, 0, sizeof blood); memset(men, 0, sizeof men); memset(tk, 0, sizeof tk); memset(sh, 0, sizeof sh); memset(bang, 0, sizeof bang); memset(ter, OPEN, sizeof ter);
  const int br = 2 + rnd(9);                           // the crossing: 9 wide, so a tank and soldiers fit side by side
  for (int y = R1; y <= R2; y++) for (int x = 0; x < W; x++) if (x < br || x >= br + 9) ter[y][x] = RIVER;
  for (int s = 0; s < 2; s++) { const int w = 4 + rnd(2), v = 4 + rnd(2), a = 1 + rnd(4), b = W - 1 - v - rnd(4);           // two big rocks a side
    for (int j = 0; j < 4; j++) for (int x = 0; x < W; x++) if ((x >= a && x < a + w) || (x >= b && x < b + v)) ter[s ? H - 6 - 3 + j : 5 + j][x] = ROCK;
    for (int j = 0; j < 2; j++) for (int x = 2; x < W - 2; x++) ter[s ? H - 1 - j : j][x] = HQ; hq[s] = 2 * (W - 4); fallen[s] = 0; nextMan[s] = 10; nextTank[s] = 240 + rnd(200); }
  for (int s = 0; s < 2; s++) for (int t = 0; t < 2; t++) field(s, t); baT = baOver = 0; stale = false;
}
static void battleNew() { scoreA = scoreB = 0; battleStart(); }
static bool sees(int x, int y, int X, int Y) { const int n = abs(X - x) > abs(Y - y) ? abs(X - x) : abs(Y - y); for (int i = 1; i < n; i++) if (ter[(y * n + (Y - y) * i + n / 2) / n][(x * n + (X - x) * i + n / 2) / n] == ROCK) return false; return true; }
static void shoot(int x, int y, int X, int Y, int side, bool shell) {
  const int dx = X - x, dy = Y - y, d = isqrt_((dx * dx + dy * dy) * 16); if (!d) return; const int v = shell ? 100 : 130;            // 16 and 20 LEDs a second: the eye can follow
  for (auto &r : sh) if (!r.life) { r = {x * 256 + 128, y * 256 + 128, dx * v * 4 / d, dy * v * 4 / d, (uint8_t)side, shell, (uint8_t)(shell ? d * 64 / v + 1 : 22)}; return; }
}
static bool roomFor(int s, int x, int y, const Man *me) {                                   // soldiers never touch: two would look like one bigger thing
  if (!cost(x, y, false)) return false;
  for (auto &a : men) for (auto &m : a) if (m.hp && &m != me && abs(m.x - x) < 3 && abs(m.y - y) < 3 && (!me || abs(m.x - x) + abs(m.y - y) <= abs(m.x - me->x) + abs(m.y - me->y))) return false;
  const Tank &t = tk[s]; return t.hp <= 0 || x > t.x + 3 || x < t.x - 4 || y > t.y + 3 || y < t.y - 4 || (me && abs(2 * x + 1 - 2 * t.x) + abs(2 * y + 1 - 2 * t.y) > abs(2 * me->x + 1 - 2 * t.x) + abs(2 * me->y + 1 - 2 * t.y));   // out of its own tank's way
}
static void manTick(int s, Man &m) {
  if (m.load) m.load--; if (m.hold) m.hold--; if (m.step) m.step--; if (m.hit) m.hit--;
  const Tank &foe = tk[!s], &own = tk[s];
  if (!m.load) { int best = 82, X = 0, Y = 0; for (auto &e : men[!s]) if (e.hp) { const int d = (e.x - m.x) * (e.x - m.x) + (e.y - m.y) * (e.y - m.y); if (d < best && sees(m.x, m.y, e.x, e.y)) best = d, X = e.x + rnd(2), Y = e.y + rnd(2); }
    if (best > 81 && foe.hp > 0 && (2 * foe.x - 2 * m.x - 1) * (2 * foe.x - 2 * m.x - 1) + (2 * foe.y - 2 * m.y - 1) * (2 * foe.y - 2 * m.y - 1) < 400 && sees(m.x, m.y, foe.x, foe.y)) best = 1, X = foe.x, Y = foe.y;
    if (best > 81 && (s ? m.y : H - 2 - m.y) < 9) { int n = 99; for (int i = 0; i < W; i++) for (int j = 0; j < 2; j++) { const int y = s ? j : H - 1 - j; if (ter[y][i] == HQ && abs(i - m.x) < n && abs(i - m.x) < 9) n = abs(i - m.x), X = i, Y = y, best = 1; } }
    if (best <= 81) { shoot(m.x + rnd(2), m.y + (s ? 0 : 1), X, Y, s, false); m.load = 32 + rnd(26); m.hold = 16; } else m.load = 6; }
  if (m.step || m.hold) return; m.step = 11 + rnd(4);
  int best = 1 << 30, bx = m.x, by = m.y; const auto &f = fld[s][0]; const bool near = own.hp > 0 && abs(2 * own.x - 2 * m.x - 1) < 10 && abs(2 * own.y - 2 * m.y - 1) < 10;
  for (int d = 0; d < 4; d++) { const int x = m.x + (d == 0) - (d == 1), y = m.y + (d == 2) - (d == 3); if (!in(x, y) || f[y][x] == 65535 || !roomFor(s, x, y, &m)) continue; const int v = f[y][x] + rnd(near ? 40 : 14); if (v < best) best = v, bx = x, by = y; }
  if (best < f[m.y][m.x] + (near ? 40 : 12)) m.x = bx, m.y = by;
}
static void tankTick(int s) {
  Tank &t = tk[s], &foe = tk[!s]; if (t.load) t.load--; if (t.step) t.step--; if (t.hit) t.hit--;
  const auto &f = fld[s][1]; int nx = t.x, ny = t.y, best = f[t.y][t.x]; for (int d = 0; d < 4; d++) { const int x = t.x + (d == 0) - (d == 1), y = t.y + (d == 2) - (d == 3); if (in(x, y) && f[y][x] < best) best = f[y][x], nx = x, ny = y; }
  int wx = -1, wy = 0; for (int j = -2; j < 3; j++) for (int i = -2; i < 3; i++) if (ter[ny + (s ? -j : j)][nx + i] == ROCK) wx = nx + i, wy = ny + (s ? -j : j);
  if (!t.load) { int X = -1, Y = 0; if (foe.hp > 0 && abs(foe.x - t.x) < 13 && abs(foe.y - t.y) < 13 && sees(t.x, t.y, foe.x, foe.y)) X = foe.x, Y = foe.y;
    else if (wx >= 0) X = wx, Y = wy;
    else if (abs(t.y - (s ? 1 : H - 2)) < 9) { int n = 99; for (int i = 0; i < W; i++) for (int j = 0; j < 2; j++) { const int y = s ? j : H - 1 - j; if (ter[y][i] == HQ && abs(i - t.x) < n) n = abs(i - t.x), X = i, Y = y; } }
    else for (auto &e : men[!s]) if (e.hp && abs(2 * e.y + 1 - 2 * t.y) > 10 && abs(2 * e.y + 1 - 2 * t.y) < 24 && abs(e.x - t.x) < 9 && sees(t.x, t.y, e.x, e.y)) { X = e.x; Y = e.y + s; break; }                       // those close by it runs over
    if (X >= 0) { const int dx = X - t.x, dy = Y - t.y; if (abs(dx) > abs(dy)) t.bx = sgn(dx), t.by = 0; else t.bx = 0, t.by = sgn(dy); shoot(t.x + 2 * t.bx, t.y + 2 * t.by, X, Y, s, true); t.load = 80 + rnd(30); } else t.load = 8; }
  if (t.step || wx >= 0 || (nx == t.x && ny == t.y) || (foe.hp > 0 && abs(foe.x - nx) < 6 && abs(foe.y - ny) < 6)) return;
  if (t.load < 60) t.bx = nx - t.x, t.by = ny - t.y; t.x = nx; t.y = ny; t.step = 20;
  for (int k = 0; k < 2; k++) for (auto &m : men[k]) if (m.hp && k != s && m.x + 1 >= t.x - 2 && m.x <= t.x + 2 && m.y + 1 >= t.y - 2 && m.y <= t.y + 2) manDown(k, m, 2), crushed++;                 // rolled over
}
static void battleTick() {
  baT++; for (auto &b : bang) if (b.t && ++b.t > 20) b.t = 0;
  for (auto &r : blood) for (auto &b : r) if (b) b--;                                      // about 6 s
  if (baOver) { if (baOver > 7000 / TICK && baOver % 8 == 0) burst(2 + rnd(W - 4), baWin ? 1 : H - 2, 3); if (--baOver == 7000 / TICK) (baWin ? scoreB : scoreA)++; if (!baOver) battleStart(); if (baOver < 7000 / TICK) return; }
  if (stale && baT % 4 < 4) { const int k = baT & 3; field(k >> 1, k & 1); static int left = 0; if (!left) left = 4; if (!--left) stale = false; }                     // one a step
  const int behind = baT < 4800 ? -1 : hq[0] != hq[1] ? hq[0] > hq[1] : fallen[1] > fallen[0];            // after 2 min who is behind gets nothing more, so no battle drags on
  if (!baOver) for (int s = 0; s < 2; s++) if (s != behind) {
    if (--nextMan[s] < 0) { nextMan[s] = 34; int have = 0; Man *free = 0; for (auto &m : men[s]) if (m.hp) have++; else free = &m;
      if (free) { const int x = 2 + rnd(W - 5), y = s ? H - 4 : 2; if (roomFor(s, x, y, 0)) { *free = {(int8_t)x, (int8_t)y, 3, 0, (uint8_t)(20 + rnd(20)), 0, 0}; nextMan[s] = have < 3 ? 40 : 90; const int lead = fallen[s] - fallen[!s]; nextMan[s] += lead > 8 ? 40 : lead > 3 ? 20 : 0; } } }   // who is ahead gets men faster, so it comes to an end
    if (tk[s].hp <= 0 && --nextTank[s] < 0) { const int x = 2 + rnd(W - 4), y = s ? H - 5 : 4; if (fld[s][1][y][x] != 65535) { tk[s] = {(int8_t)x, (int8_t)y, 0, (int8_t)(s ? -1 : 1), TANKHP, 20, 60, 0}; for (auto &m : men[!s]) if (m.hp && abs(2 * m.x + 1 - 2 * x) < 8 && abs(2 * m.y + 1 - 2 * y) < 8) manDown(!s, m, 2); } }
  }
  const int first = rnd(2); for (int k = 0; k < 2; k++) { const int s = k ^ first; for (auto &m : men[s]) if (m.hp) manTick(s, m); if (tk[s].hp > 0) tankTick(s); }
  for (auto &r : sh) if (r.life) { r.x += r.vx; r.y += r.vy; const int x = r.x >> 8, y = r.y >> 8; r.life--; if (r.x < 0 || r.y < 0 || !in(x, y)) { r.life = 0; continue; }
    const int s = r.side, foeHq = s ? y < 2 : y > H - 3; const Tank &t = tk[!s]; const bool onTank = t.hp > 0 && abs(t.x - x) < 3 && abs(t.y - y) < 3; Man *hit = 0; for (auto &m : men[!s]) if (m.hp && x >= m.x && x <= m.x + 1 && y >= m.y && y <= m.y + 1) hit = &m;
    if (r.shell) { if (!r.life || onTank || ter[y][x] == ROCK || (ter[y][x] == HQ && foeHq)) r.life = 0, blast(x, y, s); continue; }
    if (hit) { r.life = 0; hit->hit = 4; if (--hit->hp == 0) hit->hp = 1, manDown(!s, *hit, 1); }
    else if (onTank) r.life = 0, tankHit(!s, 1);
    else if (ter[y][x] == ROCK) { r.life = 0; if (!rnd(3)) ter[y][x] = OPEN, broken++, stale = true; }
    else if (ter[y][x] == HQ && foeHq) { r.life = 0; hqHit(!s, x, 1); } }
}
static void battleDraw(uint32_t now) {
  static const C ARMY[2] = {{0, 56, 70}, {76, 26, 0}}, HULL[2] = {{0, 24, 32}, {36, 11, 0}}; clr();
  if (baOver && baOver < 7000 / TICK) {                // the winner's flag, waving, and the battles won so far
    const int t = 7000 / TICK - baOver, up = t < 40 ? (40 - t) / 5 : 0; for (int y = 1; y < 25; y++) dot(2, y, {30, 30, 30});
    for (int x = 0; x < 16; x++) { const int w = lroundf(1.3f * sinf(now * 0.006f - x * 0.55f) * (x < 4 ? x / 4.0f : 1)); for (int y = 0; y < 9; y++) { C c = ARMY[baWin]; if (w > 0) c = {(uint8_t)(c.r * 2 / 3), (uint8_t)(c.g * 2 / 3), (uint8_t)(c.b * 2 / 3)}; if ((x - 7) * (x - 7) + (y - 4) * (y - 4) < 6) c = {60, 60, 60}; dot(3 + x, 1 + up + y + w, c); } }
    numAt(scoreA, 5, 27, ARMY[0]); numAt(scoreB, 16, 27, ARMY[1]); return;
  }
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { const int t = ter[y][x]; if (t == RIVER) fb[y][x] = {0, 0, 16}; else if (t == ROCK) fb[y][x] = {15, 15, 15}; else if (t == HQ) fb[y][x] = ARMY[y > H / 2]; else if (blood[y][x]) fb[y][x] = {(uint8_t)(blood[y][x] > 225 ? 60 : 2 + blood[y][x] / 11), 0, 0}; }
  for (int s = 0; s < 2; s++) { const Tank &t = tk[s]; if (t.hp > 0) { for (int j = -2; j < 3; j++) for (int i = -2; i < 3; i++) dot(t.x + i, t.y + j, t.hit > 2 ? C{50, 50, 50} : HULL[s]); for (int k = 0; k < 4; k++) dot(t.x + k * t.bx, t.y + k * t.by, {64, 64, 64}); }
    for (auto &m : men[s]) if (m.hp) for (int k = 0; k < 4; k++) dot(m.x + k % 2, m.y + k / 2, m.hit > 1 ? C{60, 60, 60} : ARMY[s]); }
  for (auto &r : sh) if (r.life) { const int x = r.x >> 8, y = r.y >> 8; dot(x, y, {58, 58, 58}); if (r.shell) dot(x + 1, y, {58, 58, 40}), dot(x, y + 1, {58, 58, 40}), dot(x + 1, y + 1, {58, 58, 40}); }
  for (auto &b : bang) if (b.t) { const int R = b.r * 256 * (b.t < 7 ? b.t : 7) / 7 + 128; for (int j = -b.r; j <= b.r; j++) for (int i = -b.r; i <= b.r; i++) { const int d = isqrt_((i * i + j * j) * 256) * 16; if (d <= R && !(b.t > 13 && d < (b.t - 13) * b.r * 40)) dot(b.x + i, b.y + j, b.t < 5 ? C{70, 66, 50} : b.t < 12 ? C{70, 44, 0} : C{34, 12, 0}); } }
}
