// Battle: two armies fight by themselves, seen from above. Cyan attacks from the top, yellow from the bottom; who destroys the other headquarters wins and raises the flag.
// One soldier is one LED, a tank 3 x 3. Rocks, houses, trees and the bridge can be shot to pieces; the ford always stays. Tanks crush soldiers and trees. Whole numbers only.
#pragma once
enum { GRASS, WATER, BRIDGE_, FORD, ROCK, HOUSE, TREE, RUBBLE, BASE, WRECK };
struct Man { int8_t x, y; uint8_t side, hp, rocket, step, load, hold; };
struct Tank { int8_t x, y, bx, by; uint8_t side; int16_t hp; uint8_t step, load, hot; };
struct Bang { int8_t x, y, r; uint8_t t; };
struct Round { int x, y, vx, vy; uint8_t side, kind, life, on; };                         // kind 0 bullet, 1 rocket, 2 tank shell
struct Plane { int x; int8_t y, dir, next; bool on; };
static const int NM = 72, NT = 6, NB = 90, NX = 24;
static uint8_t ter[H][W], thp[H][W], blood[H][W], scar[H][W], occ[H][W];                  // occ: 1 + man, or 100 + tank
static uint16_t fld[4][H][W]; static uint8_t stale;                                       // steps to the enemy base: for the men of side 0 and 1, then the tanks
static Man men[NM]; static Tank tk[NT]; static Bang bang[NX]; static Round rd_[NB]; static Plane pl[2];
static int baT, baseHp[2], fallen[2], nextWave[2], nextAir[2], baWin, baOver; static long crushed, broken, bridges;  // the last three: for the test
static const int BASEHP = 260;
static int isqrt_(int v) { int r = 0; for (int b = 1 << 14; b; b >>= 1) if ((r + b) * (r + b) <= v) r += b; return r; }
static bool in(int x, int y) { return x >= 0 && x < W && y >= 0 && y < H; }
static bool blocks(int t) { return t == ROCK || t == HOUSE || t == BASE || t == WRECK; }  // stops bullets
static bool walkable(int t) { return t != WATER && !blocks(t); }
static int sgn(int v) { return (v > 0) - (v < 0); }
static int manCost(int x, int y) { switch (ter[y][x]) { case GRASS: case BRIDGE_: return 10; case RUBBLE: case TREE: return 14; case FORD: return 20; default: return 0; } }
static int tankCost(int x, int y, int side) {          // of its middle; 0 = can't. It may go where rocks or houses are: it shoots its way
  if (x < 1 || y < 1 || x > W - 2 || y > H - 2) return 0;
  int c = 10; for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) switch (ter[y + j][x + i]) { case WATER: case BASE: return 0; case ROCK: case HOUSE: case WRECK: c += 14; break; case FORD: c += 1; break; }
  return c;
}
static void field(int k) {                             // from the enemy base outwards
  static uint16_t q[1024]; static bool inQ[H][W]; auto &f = fld[k]; const bool tank = k > 1; const int foeY = (k & 1) ? 1 : H - 2; int a = 0, b = 0;
  static uint8_t cost[H][W]; for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) cost[y][x] = tank ? tankCost(x, y, 0) : manCost(x, y);   // once a cell: the chip is slow
  memset(f, 255, sizeof f); memset(inQ, 0, sizeof inQ);
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) if (abs(y - foeY) <= (tank ? 4 : 2) && abs(x - 10) <= 4 && cost[y][x]) f[y][x] = 0, q[b++ & 1023] = y * W + x, inQ[y][x] = true;
  while (a != b) { const int c = q[a++ & 1023], x = c % W, y = c / W; inQ[y][x] = false;
    for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) { const int X = x + i, Y = y + j; if ((!i && !j) || !in(X, Y)) continue;
      int w = cost[Y][X]; if (!w) continue; if (i && j) w = w * 14 / 10;
      if (f[y][x] + w < f[Y][X]) { f[Y][X] = f[y][x] + w; if (!inQ[Y][X]) inQ[Y][X] = true, q[b++ & 1023] = Y * W + X; } } }
}
static void bleed(int x, int y, int dx, int dy, int much) {                               // sprays on in the direction of the shot
  for (int i = 0; i < much; i++) { const int k = rnd(3), X = x + dx * k + (int)rnd(k ? 3 : 2) - (k ? 1 : 0), Y = y + dy * k + (int)rnd(k ? 3 : 2) - (k ? 1 : 0); if (in(X, Y) && ter[Y][X] != WATER) { const int b = blood[Y][X] + 90 + rnd(80); blood[Y][X] = b > 255 ? 255 : b; } }
}
static void manDown(Man &m, int dx, int dy, int much) { if (!m.hp) return; m.hp = 0; occ[m.y][m.x] = 0; fallen[m.side]++; bleed(m.x, m.y, dx, dy, much); }
static void blast(int x, int y, int r, int side, int hurtTank, int hurtBase, bool all);
static void burst(int x, int y, int r) { for (auto &b : bang) if (!b.t) { b = {(int8_t)x, (int8_t)y, (int8_t)r, 1}; return; } }
static void tankHit(Tank &t, int d) {
  if (t.hp <= 0) return; t.hp -= d; t.hot = 6; if (t.hp > 0) return;
  for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) { occ[t.y + j][t.x + i] = 0; uint8_t &q = ter[t.y + j][t.x + i]; if (q == GRASS || q == RUBBLE) q = WRECK, thp[t.y + j][t.x + i] = 10 + rnd(8); }
  fallen[t.side] += 4; stale = 15; blast(t.x, t.y, 3, 2, 10, 0, true);
}
static void dig(int x, int y, int d) {                 // damage to what stands there
  uint8_t &t = ter[y][x]; if (t == GRASS || t == RUBBLE) { scar[y][x] = scar[y][x] > 180 ? 255 : scar[y][x] + 70; return; }
  if (t != ROCK && t != HOUSE && t != TREE && t != BRIDGE_ && t != WRECK) return;
  if (thp[y][x] > d) { thp[y][x] -= d; return; }
  if (t == BRIDGE_) { bridges++; if (occ[y][x] && occ[y][x] < 100) manDown(men[occ[y][x] - 1], 0, 0, 0); }
  broken += t == ROCK || t == HOUSE; t = t == BRIDGE_ ? WATER : t == TREE ? GRASS : RUBBLE; stale = 15;
}
static void baseHit(int s, int d) { if (baseHp[s] > 0 && !baOver) { baseHp[s] -= d * (baT > 6000 ? 3 : baT > 4000 ? 2 : 1); if (baseHp[s] <= 0) baseHp[s] = 0, baWin = !s, baOver = 9500 / TICK; } }
static void blast(int x, int y, int r, int side, int hurtTank, int hurtBase, bool all) {  // side: who fired
  burst(x, y, r); bool base = false;
  for (int j = -r; j <= r; j++) for (int i = -r; i <= r; i++) { const int X = x + i, Y = y + j; if (!in(X, Y) || i * i + j * j > r * r + 1) continue;
    if (ter[Y][X] == BASE) base = true; dig(X, Y, i * i + j * j < 3 ? 9 : 5); if (blood[Y][X] > 60) blood[Y][X] = 60;
    const int o = occ[Y][X]; if (o && o < 100 && (all || men[o - 1].side != side) && rnd(4)) manDown(men[o - 1], sgn(i), sgn(j), 5); }
  for (auto &t : tk) if (t.hp > 0 && (all || t.side != side) && abs(t.x - x) <= r + 1 && abs(t.y - y) <= r + 1) tankHit(t, hurtTank);
  if (base && hurtBase) baseHit(y < H / 2 ? 0 : 1, hurtBase);
}
static void battleMap() {
  memset(thp, 0, sizeof thp); memset(blood, 0, sizeof blood); memset(scar, 0, sizeof scar); memset(ter, GRASS, sizeof ter);
  int r = 15 + rnd(2); const bool flip = rnd(2); const int br = flip ? 13 : 3, fo = flip ? 3 : 13;                       // left columns of bridge (5) and ford (5)
  for (int x = 0; x < W; x++) { const int step = (int)rnd(3) - 1; if (x % 2) r += step; r = r < 14 ? 14 : r > 17 ? 17 : r;
    for (int y = r; y < r + 3; y++) ter[y][x] = x >= br && x < br + 5 ? BRIDGE_ : x >= fo && x < fo + 5 ? FORD : WATER, thp[y][x] = 24; }
  auto freeAt = [](int x, int y, int w, int h) { for (int j = -1; j <= h; j++) for (int i = -1; i <= w; i++) if (in(x + i, y + j) && ter[y + j][x + i] != GRASS) return false; return true; };
  for (int half = 0; half < 2; half++) {
    for (int k = 0, n = 0; k < 60 && n < 2; k++) { const int w = 3 + rnd(3), h = 3 + rnd(2), x = 1 + rnd(W - 1 - w), y = half ? 21 + rnd(7 - h + 1) : 5 + rnd(8 - h + 1); if (!freeAt(x, y, w, h)) continue; n++;
      for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) ter[y + j][x + i] = HOUSE, thp[y + j][x + i] = 12; }
    for (int k = 0, n = 0; k < 60 && n < 3; k++) { const int x = 1 + rnd(W - 3), y = half ? 21 + rnd(7) : 5 + rnd(8); if (!freeAt(x, y, 2, 2)) continue; n++; for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) if (i + j < 2 || rnd(2)) ter[y + j][x + i] = ROCK, thp[y + j][x + i] = 18; }
    for (int k = 0; k < 9; k++) { const int x = rnd(W), y = half ? 20 + rnd(9) : 5 + rnd(9); if (ter[y][x] == GRASS) ter[y][x] = TREE, thp[y][x] = 3; }
    for (int y = half ? H - 3 : 0, j = 0; j < 3; j++) for (int x = 8; x < 13; x++) ter[y + j][x] = BASE;
  }
}
static void addMan(int s, bool rocket) {
  for (int k = 0; k < 12; k++) { const int x = rnd(W), y = s ? H - 1 - rnd(5) : rnd(5); if (!walkable(ter[y][x]) || occ[y][x]) continue;
    for (int i = 0; i < NM; i++) if (!men[i].hp) { men[i] = {(int8_t)x, (int8_t)y, (uint8_t)s, 2, rocket, (uint8_t)rnd(12), (uint8_t)(10 + rnd(20)), 0}; occ[y][x] = i + 1; return; } return; }
}
static void addTank(int s) {
  int n = 0; for (auto &t : tk) n += t.hp > 0 && t.side == s; if (n >= NT / 2) return;
  for (int k = 0; k < 6; k++) { const int x = rnd(2) ? 2 + rnd(4) : W - 3 - rnd(4), y = s ? H - 2 : 1; bool ok = true; for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) ok &= occ[y + j][x + i] < 100 && !blocks(ter[y + j][x + i]); if (!ok) continue;
    for (int i = 0; i < NT; i++) if (tk[i].hp <= 0) { tk[i] = {(int8_t)x, (int8_t)y, 0, (int8_t)(s ? -1 : 1), (uint8_t)s, 44, 10, 60, 0}; for (int b = -1; b < 2; b++) for (int a = -1; a < 2; a++) { const int o = occ[y + b][x + a]; if (o) men[o - 1].hp = 0; occ[y + b][x + a] = 100 + i; } return; } return; }
}
static void battleStart() {
  do { battleMap(); for (int k = 0; k < 4; k++) field(k); } while (fld[0][4][3] == 65535 || fld[1][29][17] == 65535 || fld[2][3][3] == 65535 || fld[3][30][17] == 65535 || fld[2][3][17] == 65535 || fld[3][30][3] == 65535);
  memset(occ, 0, sizeof occ); memset(men, 0, sizeof men); memset(tk, 0, sizeof tk); memset(rd_, 0, sizeof rd_); memset(bang, 0, sizeof bang); memset(pl, 0, sizeof pl);
  baT = baOver = stale = 0; for (int s = 0; s < 2; s++) { baseHp[s] = BASEHP; fallen[s] = 0; nextWave[s] = 0; nextAir[s] = 700 + rnd(900); }
}
static void battleNew() { scoreA = scoreB = 0; battleStart(); }
static bool sees(int x, int y, int X, int Y) {         // nothing solid between
  const int n = abs(X - x) > abs(Y - y) ? abs(X - x) : abs(Y - y); for (int i = 1; i < n; i++) if (blocks(ter[(y * n + (Y - y) * i + n / 2) / n][(x * n + (X - x) * i + n / 2) / n])) return false; return true;
}
static void fire_(int x, int y, int X, int Y, int side, int kind) {
  const int dx = X - x, dy = Y - y, d = isqrt_(dx * dx + dy * dy); if (!d) return; const int v = kind ? 150 : 200;
  for (auto &r : rd_) if (!r.on) { r = {x * 256 + 128, y * 256 + 128, dx * v * 16 / d, dy * v * 16 / d, (uint8_t)side, (uint8_t)kind, (uint8_t)(kind ? d * 16 / v + 1 : 13 * 256 / v), 1}; return; }
}
static bool nearest(int x, int y, int side, int range, bool tanksFirst, int &X, int &Y) {
  int best = range * range + 1; bool tank = false;
  for (auto &t : tk) if (t.hp > 0 && t.side != side) { const int d = (t.x - x) * (t.x - x) + (t.y - y) * (t.y - y); if (d < best && sees(x, y, t.x, t.y)) best = d, X = t.x, Y = t.y, tank = true; }
  if (tank && tanksFirst) return true; if (tank && !tanksFirst) best = best < 9 ? best : range * range + 1;
  bool any = tank; for (auto &m : men) if (m.hp && m.side != side) { const int d = (m.x - x) * (m.x - x) + (m.y - y) * (m.y - y); if (d < best && sees(x, y, m.x, m.y)) best = d, X = m.x, Y = m.y, any = true; }
  return any;
}
static void manTick(Man &m, int id) {
  const int s = m.side, by_ = s ? 1 : H - 2;           // the enemy base
  if (m.load) m.load--; if (m.hold) m.hold--; if (m.step) m.step--;
  if (!m.load) { int X, Y; bool go = nearest(m.x, m.y, s, m.rocket ? 9 : 7, m.rocket, X, Y);
    if (!go && abs(m.y - by_) < 8 && abs(m.x - 10) < 8) { X = 8 + rnd(5); Y = by_; go = true; }
    if (go) { const int d = abs(X - m.x) + abs(Y - m.y); if (d > 4 && !m.rocket) X += (int)rnd(3) - 1, Y += (int)rnd(3) - 1; fire_(m.x, m.y, X, Y, s, m.rocket); m.load = (m.rocket ? 90 : 20) + rnd(24); if (rnd(3)) m.hold = 14 + rnd(16); }
    else m.load = 5; }
  if (m.step || m.hold) return;
  int best = 1 << 30, X = m.x, Y = m.y; const auto &f = fld[s];
  for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) { const int x = m.x + i, y = m.y + j; if ((!i && !j) || !in(x, y) || occ[y][x] || !walkable(ter[y][x]) || f[y][x] == 65535) continue; const int v = f[y][x] + rnd(16); if (v < best) best = v, X = x, Y = y; }
  if (best < f[m.y][m.x] + 14) { occ[m.y][m.x] = 0; m.x = X; m.y = Y; occ[Y][X] = id + 1; }
  m.step = ter[m.y][m.x] == FORD ? 18 : 9 + rnd(5);
}
static void tankTick(Tank &t, int id) {
  const int s = t.side, by_ = s ? 1 : H - 2; if (t.load) t.load--; if (t.hot) t.hot--; if (t.step) t.step--;
  int nx = t.x, ny = t.y, best = fld[2 + s][t.y][t.x]; bool shut = false;
  if (!t.step || !t.load) for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) { const int x = t.x + i, y = t.y + j; if ((!i && !j) || !in(x, y) || fld[2 + s][y][x] >= best) continue; best = fld[2 + s][y][x]; nx = x; ny = y; }
  int wx = 0, wy = 0; if (nx != t.x || ny != t.y) for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) if (blocks(ter[ny + j][nx + i])) shut = true, wx = nx + i, wy = ny + j;
  if (!t.load) { int X, Y; bool go = nearest(t.x, t.y, s, 11, true, X, Y); if (shut && (!go || rnd(2))) X = wx, Y = wy, go = true;
    if (!go && abs(t.y - by_) < 11) X = 8 + rnd(5), Y = by_, go = true;
    if (go) { t.bx = sgn(X - t.x) * (2 * abs(X - t.x) >= abs(Y - t.y)); t.by = sgn(Y - t.y) * (2 * abs(Y - t.y) >= abs(X - t.x)); fire_(t.x, t.y, X, Y, s, 2); t.load = 75 + rnd(30); } else t.load = 8; }
  if (t.step || shut || (nx == t.x && ny == t.y)) return;
  for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) { const int o = occ[ny + j][nx + i]; if (o >= 100 && o != 100 + id) { t.step = 12; return; } if (ter[ny + j][nx + i] == WATER) return; }
  const int dx = nx - t.x, dy = ny - t.y; for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) occ[t.y + j][t.x + i] = 0;
  t.x = nx; t.y = ny; if (t.load > 20) t.bx = dx, t.by = dy;
  for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) { const int x = nx + i, y = ny + j, o = occ[y][x];
    if (o) { Man &m = men[o - 1]; if (m.side != s) { manDown(m, dx, dy, 9); crushed++; }                              // rolled over
      else { bool moved = false; for (int k = 0; k < 24 && !moved; k++) { const int X = x + (int)rnd(7) - 3, Y = y + (int)rnd(7) - 3; if (in(X, Y) && !occ[Y][X] && walkable(ter[Y][X]) && (abs(X - nx) > 1 || abs(Y - ny) > 1)) m.x = X, m.y = Y, occ[Y][X] = o, moved = true; } if (!moved) m.hp = 0; } }   // its own men jump aside
    if (ter[y][x] == TREE) ter[y][x] = GRASS; occ[y][x] = 100 + id; }
  t.step = ter[ny][nx] == FORD ? 30 : 19;
}
static void battleTick() {
  baT++;
  if (baOver) { if (baOver > 7500 / TICK && baOver % 7 == 0) burst(8 + rnd(5), (baWin ? 0 : H - 3) + rnd(3), 2 + rnd(2)); if (--baOver == 0) { battleStart(); return; }
    if (baOver == 7500 / TICK) { (baWin ? scoreB : scoreA)++; for (int j = 0; j < 3; j++) for (int x = 8; x < 13; x++) ter[(baWin ? 0 : H - 3) + j][x] = RUBBLE; } }
  if (stale) for (int k = 0; k < 4; k++) if (stale >> k & 1) { field(k); stale &= ~(1 << k); break; }                       // one a step is enough
  if (!baOver) for (int s = 0; s < 2; s++) {
    if (--nextWave[s] < 0) { int more = (fallen[!s] - fallen[s]) / 5; more = more > 5 ? 5 : more < -3 ? -3 : more; int have = 0; for (auto &m : men) have += m.hp && m.side == s;                     // the side that is ahead gets a little more, so it comes to an end
      for (int i = 0; i < 11 + more && have + i < NM / 2; i++) addMan(s, i % 5 == 4); addTank(s); if (baT > 2500 && more > 2) addTank(s); nextWave[s] = 380 + rnd(80); }
    if (--nextAir[s] < 0 && !pl[s].on) { int k = 0; for (int c = 0; c < 40; c++) { const Man &m = men[rnd(NM)]; if (m.hp && m.side != s && m.y > 2 && m.y < H - 3) { k = m.y; break; } } if (k) { const int d = rnd(2) ? 1 : -1; pl[s] = {d > 0 ? -5 * 256 : (W + 4) * 256, (int8_t)k, (int8_t)d, 0, true}; } nextAir[s] = 1000 + rnd(1000); }
  }
  for (int s = 0; s < 2; s++) if (pl[s].on) { Plane &p = pl[s]; p.x += p.dir * 100; const int x = p.x >> 8, behind = x - 3 * p.dir; if (p.next) p.next--; else if (behind > 1 && behind < W - 2) { blast(behind, p.y + (int)rnd(3) - 1, 2, s, 16, 12, false); p.next = 9; } if (x < -6 || x > W + 6) p.on = false; }
  if (!baOver || baOver > 7500 / TICK) { const int from = rnd(NM); for (int i = 0; i < NM; i++) { const int k = (i + from) % NM; if (men[k].hp) manTick(men[k], k); } for (int i = 0; i < NT; i++) if (tk[i].hp > 0) tankTick(tk[i], i); }
  for (auto &r : rd_) if (r.on) { r.x += r.vx / 16; r.y += r.vy / 16; const int x = r.x >> 8, y = r.y >> 8; if (r.x < 0 || r.y < 0 || !in(x, y)) { r.on = 0; continue; }
    const int o = occ[y][x], t = ter[y][x]; const bool foe_ = o && (o < 100 ? men[o - 1].side : tk[o - 100].side) != r.side; bool stop = foe_ || (blocks(t) && !(t == BASE && (y < H / 2 ? 0 : 1) == r.side)) || !--r.life;
    if (!stop) continue; r.on = 0;
    if (r.kind) { blast(x, y, r.kind == 2 ? 2 : 1, r.side, r.kind == 2 ? 15 : 13, r.kind == 2 ? 12 : 8, false); continue; }
    if (foe_ && o < 100) { Man &m = men[o - 1]; bool cover = false; for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) if (in(x + i, y + j)) cover |= blocks(ter[y + j][x + i]) || ter[y + j][x + i] == RUBBLE; if (cover && rnd(5) < 2) continue; if (m.hp > 1) m.hp--; else manDown(m, sgn(r.vx), sgn(r.vy), 4); }
    else if (foe_) { if (!rnd(4)) tankHit(tk[o - 100], 1); } else if (t == BASE) baseHit(y < H / 2 ? 0 : 1, 1); else if (blocks(t)) dig(x, y, 1); }
  for (auto &b : bang) if (b.t && ++b.t > 16) b.t = 0;
  if (baT % 40 == 0) for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { if (blood[y][x]) blood[y][x] -= ter[y][x] == FORD ? (blood[y][x] > 40 ? 40 : blood[y][x]) : blood[y][x] > 7 ? 7 : blood[y][x]; if (ter[y][x] == WRECK && !rnd(14)) ter[y][x] = RUBBLE, stale = 15; }
}
static void battleDraw(uint32_t now) {
  static const C ARMY[2] = {{0, 44, 64}, {62, 46, 0}}, HULL[2] = {{0, 12, 24}, {24, 15, 0}};
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { const int n = (x * 7 + y * 13 + x * y) % 5; C c; const int h = thp[y][x];
    switch (ter[y][x]) {
      case WATER: { const int w = (x * 3 + y * 5 + now / 260) % 9; c = w == 0 ? C{2, 14, 26} : w < 3 ? C{0, 7, 22} : C{0, 4, 15}; break; }
      case FORD: c = (x * 3 + y * 5 + now / 260) % 7 ? C{5, 9, 10} : C{5, 14, 18}; break;
      case BRIDGE_: c = y & 1 ? C{20, 11, 3} : C{14, 7, 2}; break;
      case ROCK: { const uint8_t v = 8 + h * 2 / 3; c = {v, v, (uint8_t)(v + 1)}; break; }
      case HOUSE: { const uint8_t v = 8 + h; const bool edge = !in(x - 1, y) || !in(x + 1, y) || !in(x, y - 1) || !in(x, y + 1) || ter[y][x - 1] != HOUSE || ter[y][x + 1] != HOUSE || ter[y - 1][x] != HOUSE || ter[y + 1][x] != HOUSE; c = edge ? C{v, (uint8_t)(v * 3 / 4), v} : C{(uint8_t)(v * 3 / 4), (uint8_t)(v / 3), (uint8_t)(v * 3 / 4)}; break; }
      case TREE: c = {0, 15, 2}; break;
      case RUBBLE: c = n < 2 ? C{10, 8, 7} : C{6, 5, 4}; break;
      case WRECK: c = rnd(3) ? C{7, 6, 6} : C{44, 14, 0}; break;
      case BASE: { const int s = y > H / 2, k = x - 8, r = s ? H - 1 - y : y; c = r == 1 ? (k * BASEHP < baseHp[s] * 5 ? ARMY[s] : C{6, 0, 0}) : HULL[s]; if (r == 1 && k == 2 && (now / 400) & 1) c = {50, 50, 50}; break; }
      default: c = n < 2 ? C{3, 6, 1} : n < 4 ? C{2, 5, 1} : C{4, 6, 1}; if (scar[y][x]) { const int k = 255 - scar[y][x] * 3 / 4; c = {(uint8_t)(4 * k / 255 + 1), (uint8_t)(6 * k / 255), 1}; } }
    if (blood[y][x] && ter[y][x] != WATER) { const int b = blood[y][x]; c = {(uint8_t)((c.r * (255 - b) + (b > 170 ? 30 : 18) * b) / 255), (uint8_t)(c.g * (255 - b) / 255), (uint8_t)(c.b * (255 - b) / 255)}; }
    fb[y][x] = c; }
  for (auto &m : men) if (m.hp) { C c = ARMY[m.side]; if (m.rocket) c = {(uint8_t)(c.r + 24 > 70 ? 70 : c.r + 24), c.g, (uint8_t)(c.b + 22 > 70 ? 70 : c.b + 22)}; fb[m.y][m.x] = c; }
  for (auto &t : tk) if (t.hp > 0) { for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) dot(t.x + i, t.y + j, t.hot ? C{50, 24, 10} : i || j ? HULL[t.side] : ARMY[t.side]); dot(t.x + t.bx, t.y + t.by, ARMY[t.side]); dot(t.x + 2 * t.bx, t.y + 2 * t.by, {34, 34, 34}); }
  for (auto &r : rd_) if (r.on) dot(r.x >> 8, r.y >> 8, r.kind ? C{70, 34, 6} : r.side ? C{44, 38, 14} : C{16, 40, 44});
  for (auto &b : bang) if (b.t) { const int R = b.r * 256 * (b.t < 6 ? b.t : 6) / 6 + 128, k = 17 - b.t; for (int j = -b.r - 1; j <= b.r + 1; j++) for (int i = -b.r - 1; i <= b.r + 1; i++) { const int d = isqrt_((i * i + j * j) * 65536); if (d > R || !in(b.x + i, b.y + j)) continue;
      C &q = fb[b.y + j][b.x + i]; if (b.t < 4) q = {70, 64, 44}; else if (b.t < 11) q = {(uint8_t)(66 - 2 * b.t), (uint8_t)(d < R / 2 ? 38 - 2 * b.t : 16), 0}; else if (rnd(3)) q = {(uint8_t)(k * 2 + 4), (uint8_t)(k + 3), (uint8_t)(k + 2)}; } }
  for (int s = 0; s < 2; s++) if (pl[s].on) { const int x = pl[s].x >> 8, y = pl[s].y, d = pl[s].dir; const C g = {42, 42, 46}; for (int i = -3; i < 3; i++) dot(x + i * d, y, g); for (int j = 1; j < 4; j++) dot(x - (j - 1) * d, y - j, j == 3 ? ARMY[s] : g), dot(x - (j - 1) * d, y + j, j == 3 ? ARMY[s] : g); dot(x - 3 * d, y - 1, g); dot(x - 3 * d, y + 1, g); }
  if (baOver && baOver < 7000 / TICK) {                // the winner's flag, waving
    for (auto &r : fb) for (auto &c : r) c = {(uint8_t)(c.r / 4), (uint8_t)(c.g / 4), (uint8_t)(c.b / 4)};
    const int t = 7000 / TICK - baOver, up = t < 40 ? (40 - t) / 5 : 0;
    for (int y = 1; y < 27; y++) dot(2, y, {30, 30, 30});
    for (int x = 0; x < 16; x++) { const int w = lroundf(1.3f * sinf(now * 0.006f - x * 0.55f) * (x < 4 ? x / 4.0f : 1)); for (int y = 0; y < 9; y++) { C c = ARMY[baWin]; if (w > 0) c = {(uint8_t)(c.r * 2 / 3), (uint8_t)(c.g * 2 / 3), (uint8_t)(c.b * 2 / 3)}; if ((x - 7) * (x - 7) + (y - 4) * (y - 4) < 6) c = {60, 60, 60}; dot(3 + x, 1 + up + y + w, c); } }
    numAt(scoreA, 5, 27, ARMY[0]); numAt(scoreB, 16, 27, ARMY[1]);
  }
}
