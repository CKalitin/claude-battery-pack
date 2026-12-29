// A real game of Pac-Man that plays itself. One LED = one cell of the maze. The corridors avoid the board's gaps, so nobody vanishes.
// Ghosts as in the original: red aims at Pac-Man, pink 4 cells ahead, cyan mirrors red, orange turns away when near;
// they take turns between chasing and going to their corners, never turn round, and flee when Pac-Man eats a power pellet.
#pragma once
static const char MAZE[H][W + 1] = {                   // # wall, . dot, o power pellet, space = no dot
  "#####################",
  "###.......#.......###",
  "###.#####.#.#####.###",
  "#...#####.#.#####...#",
  "#.#...............#.#",
  "#.#.###.#####.###.#.#",
  "#o#.###...#...###.#o#",
  "#.#.#####.#.#####.#.#",
  "#...................#",
  "#.##.######.####.##.#",
  "#.##.######.####.##.#",
  "#.##.######.####.##.#",
  "#.##.######.####.##.#",
  "#.##.######.####.##.#",
  "#.........   .......#",
  "#.#####.### ###.###.#",
  "#.#####.### ###.###.#",
  "#.#####.### ###.###.#",
  "#.#####.### ###.###.#",
  "#.#####.### ###.###.#",
  " .........   ....... ",
  "#.######.###.######.#",
  "#.######.###.######.#",
  "#.######.###.######.#",
  "#.######.###.######.#",
  "#.######.###.######.#",
  "#.........P.........#",
  "#.###.####.####.###.#",
  "#o###.####.####.###o#",
  "#...................#",
  "###.####.###.####.###",
  "###.####.###.####.###",
  "###...............###",
  "#####################"};
static const int TICK = 25;                            // ms
static const int DX[4] = {0, -1, 0, 1}, DY[4] = {-1, 0, 1, 0};   // up, left, down, right
struct Actor { int x, y, px, py, d, t, len; };         // len = ticks for the current step, t = ticks done
struct Ghost : Actor { int wait; bool eyes, scared; };
static const int HX = 11, HY = 17, PX = 10, PY = 26;   // the ghosts' home, Pac-Man's start
static Actor pm; static Ghost gh[4];
static uint8_t food[H][W];
static int dots, lives, level, fright, clockT, freeze, mode, ghostsEaten;  // mode: 0 play, 1 ready, 2 dying, 3 level done, 4 over
static inline int wrapX(int x) { return (x + W) % W; }
static inline bool open_(int x, int y) { return y >= 0 && y < H && MAZE[y][wrapX(x)] != '#'; }
static bool gameOver() { return mode == 4; }

static uint16_t distG[H][W], distP[H][W];
static int qx[H * W], qy[H * W];
static int seed(uint16_t d[H][W], int n, int x, int y) { if (d[y][x] == 0) return n; d[y][x] = 0; qx[n] = x; qy[n] = y; return n + 1; }
static void flood(uint16_t d[H][W], int n, const uint16_t (*avoid)[W]) {   // steps to every cell; with avoid: only cells reached before a ghost
  for (int i = 0; i < n; i++) for (int k = 0; k < 4; k++) {
    int x = wrapX(qx[i] + DX[k]), y = qy[i] + DY[k], v = d[qy[i]][qx[i]] + 1;
    if (!open_(x, y) || d[y][x] != 0xFFFF || (avoid && avoid[y][x] <= v + 1)) continue;
    d[y][x] = v; qx[n] = x; qy[n++] = y;
  }
}
static void place_(Actor &a, int x, int y, int d) { a.x = a.px = x; a.y = a.py = y; a.d = d; a.t = 0; a.len = 1; }
static void startLife() {
  place_(pm, PX, PY, 1); fright = clockT = 0; mode = 1; freeze = 1500 / TICK;
  for (int g = 0; g < 4; g++) { place_(gh[g], HX, HY - 1 + g, 0); gh[g].wait = g * 2500 / TICK; gh[g].eyes = gh[g].scared = false; }
}
static void newLevel() {
  dots = 0;
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { food[y][x] = MAZE[y][x] == '.' ? 1 : MAZE[y][x] == 'o' ? 2 : 0; dots += food[y][x] > 0; }
  startLife();
}
static void gameNew() { lives = 3; level = ghostsEaten = 0; newLevel(); }

static void go(Actor &a, int k, int len) { a.px = a.x; a.py = a.y; a.x = wrapX(a.x + DX[k]); a.y += DY[k]; a.d = k; a.t = 0; a.len = len; }
static void pacThink() {                               // nearest food or scared ghost that is safe to reach; else run away
  memset(distG, 0xFF, sizeof distG); int n = 0;
  for (Ghost &g : gh) if (!g.eyes && !g.scared) { n = seed(distG, n, g.x, g.y); n = seed(distG, n, g.px, g.py); }
  flood(distG, n, 0);
  memset(distP, 0xFF, sizeof distP); n = seed(distP, 0, pm.x, pm.y); flood(distP, n, distG);
  int best = 1 << 20, bx = -1, by = -1;
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) if (food[y][x] && distP[y][x] != 0xFFFF && distP[y][x]) {
    int c = distP[y][x] * 4;
    if (food[y][x] == 2) c += distG[pm.y][pm.x] < 7 ? -24 : 40;   // keep the power pellet until a ghost is near
    if (c < best) best = c, bx = x, by = y;
  }
  for (Ghost &g : gh) if (g.scared && !g.eyes && distP[g.y][g.x] != 0xFFFF && distP[g.y][g.x] * 150 / TICK < fright) {
    int c = distP[g.y][g.x] * 2 - 20; if (c < best) best = c, bx = g.x, by = g.y;
  }
  int k = -1;
  if (bx >= 0 && (bx != pm.x || by != pm.y)) {         // walk back from the goal to the first step
    int x = bx, y = by;
    while (distP[y][x] > 0) for (int i = 0; i < 4; i++) {
      int X = wrapX(x + DX[i]), Y = y + DY[i];
      if (open_(X, Y) && distP[Y][X] + 1 == distP[y][x]) { k = i ^ 2; x = X; y = Y; break; }
    }
  } else {
    int far = -1;
    for (int i = 0; i < 4; i++) { int X = wrapX(pm.x + DX[i]), Y = pm.y + DY[i]; if (open_(X, Y)) { int v = distG[Y][X] == 0xFFFF ? 999 : distG[Y][X]; if (v > far) far = v, k = i; } }
  }
  go(pm, k, 150 / TICK);
}
static void ghostThink(int i) {
  Ghost &g = gh[i];
  if (g.eyes && g.x == HX && g.y == HY) { g.eyes = g.scared = false; }
  if (g.eyes) {                                        // shortest way home
    memset(distP, 0xFF, sizeof distP); flood(distP, seed(distP, 0, HX, HY), 0);
    for (int k = 0; k < 4; k++) { int X = wrapX(g.x + DX[k]), Y = g.y + DY[k]; if (open_(X, Y) && distP[Y][X] < distP[g.y][g.x]) { go(g, k, 75 / TICK); return; } }
  }
  static const int CX[4] = {19, 1, 17, 3}, CY[4] = {1, 1, 32, 32};
  const bool scatter = (clockT * TICK) % 23000 < 5000;
  int tx = pm.x, ty = pm.y;
  if (scatter) tx = CX[i], ty = CY[i];
  else if (i == 1) tx += 4 * DX[pm.d], ty += 4 * DY[pm.d];
  else if (i == 2) tx = 2 * (pm.x + 2 * DX[pm.d]) - gh[0].x, ty = 2 * (pm.y + 2 * DY[pm.d]) - gh[0].y;
  else if (i == 3 && (g.x - pm.x) * (g.x - pm.x) + (g.y - pm.y) * (g.y - pm.y) < 50) tx = CX[3], ty = CY[3];
  int best = 1 << 30, k = -1;
  for (int j = 0; j < 4; j++) {
    int X = wrapX(g.x + DX[j]), Y = g.y + DY[j];
    if (!open_(X, Y) || j == (g.d ^ 2)) continue;
    int c = g.scared ? (int)rnd(1000) : (X - tx) * (X - tx) + (Y - ty) * (Y - ty);
    if (c < best) best = c, k = j;
  }
  if (k < 0) k = g.d ^ 2;
  const int ms = g.scared ? 275 : level ? 150 : 175;   // Pac-Man needs 150 ms a cell; from the 2nd level the ghosts are as fast
  go(g, k, ms / TICK);
}
static volatile int steerD = -1; static volatile uint32_t steerT;   // the last arrow pressed on the page
static inline void steer(int d, uint32_t now) { steerT = now; steerD = d; }
static void pacSteered() {                             // turns when it can, otherwise straight on, otherwise waits
  const int d = steerD;
  if (open_(pm.x + DX[d], pm.y + DY[d])) go(pm, d, 150 / TICK);
  else if (open_(pm.x + DX[pm.d], pm.y + DY[pm.d])) go(pm, pm.d, 150 / TICK);
  else { pm.px = pm.x; pm.py = pm.y; pm.t = 0; pm.len = 1; }
}
static void gameTick(uint32_t now) {
  if (mode == 4) return;
  if (freeze) {
    if (--freeze == 0) {
      if (mode == 2) { if (--lives == 0) { mode = 4; return; } startLife(); }
      else if (mode == 3) { level++; newLevel(); }
      else mode = 0;
    }
    return;
  }
  clockT++;
  if (fright && --fright == 0) for (Ghost &g : gh) g.scared = false;
  if (++pm.t >= pm.len) {
    uint8_t &f = food[pm.y][pm.x];
    if (f) {
      dots--;
      if (f == 2) { fright = 7000 / TICK; for (Ghost &g : gh) if (!g.eyes) { g.scared = true; g.d ^= 2; } }
      f = 0;
      if (!dots) { mode = 3; freeze = 2000 / TICK; return; }
    }
    if (steerD >= 0 && now - steerT > 10000) steerD = -1;
    if (steerD >= 0) pacSteered(); else pacThink();
  }
  for (int i = 0; i < 4; i++) {
    Ghost &g = gh[i];
    if (g.wait) { g.wait--; continue; }
    if (++g.t >= g.len) ghostThink(i);
  }
  for (Ghost &g : gh) {
    const bool hit = (g.x == pm.x && g.y == pm.y) || (g.x == pm.px && g.y == pm.py && g.px == pm.x && g.py == pm.y);
    if (!hit || g.eyes) continue;
    if (g.scared) { g.eyes = true; g.scared = false; ghostsEaten++; }
    else { mode = 2; freeze = 1800 / TICK; return; }
  }
}
static void mix(int x, int y, C c, float f) {          // laid over what is there
  C &p = fb[y][x]; p.r += (c.r - p.r) * f; p.g += (c.g - p.g) * f; p.b += (c.b - p.b) * f;
}
static void actor(const Actor &a, C c) {               // glides from LED to LED
  float f = a.len > 1 ? (a.t + 1.0f) / a.len : 1; if (f > 1) f = 1;
  if (f < 1) mix(a.px, a.py, c, 1 - f);
  mix(a.x, a.y, c, f);
}
static void gameDraw() {
  static const C col[4] = {{70, 0, 0}, {60, 8, 30}, {0, 42, 46}, {62, 15, 0}};
  const bool blink = (clockT * TICK / 200) & 1;
  const bool flash = mode == 3 && (freeze * TICK / 250) & 1;
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
    fb[y][x] = MAZE[y][x] == '#' ? (flash ? C{14, 14, 14} : C{0, 0, 7}) : food[y][x] == 1 ? C{4, 3, 2} : food[y][x] == 2 && !blink ? C{30, 22, 14} : C{0, 0, 0};
  }
  for (int i = 0; i < lives - (mode == 2); i++) fb[H - 1][2 + 2 * i] = {30, 24, 0};    // lives, bottom left
  if (mode == 2) {                                     // caught: Pac-Man bursts and fades
    const float t = 1 - freeze * TICK / 1800.0f;
    for (int y = -5; y <= 5; y++) for (int x = -5; x <= 5; x++) {
      const int X = pm.x + x, Y = pm.y + y; if (X < 0 || X >= W || Y < 0 || Y >= H) continue;
      const float e = fabsf(sqrtf(x * x + y * y) - t * 5); if (e < 1) mix(X, Y, {70, 55, 0}, (1 - e) * (1 - t));
    }
    return;
  }
  if (mode == 3) { actor(pm, {70, 55, 0}); return; }
  for (int i = 3; i >= 0; i--) {
    const Ghost &g = gh[i];
    actor(g, g.eyes ? C{12, 12, 16} : g.scared ? (fright * TICK < 2000 && blink ? C{40, 40, 40} : C{0, 0, 90}) : col[i]);
  }
  actor(pm, {70, 55, 0});
}
static const char *mazeCheck() {                       // used by the preview only
  static char m[80]; static bool has[H][W]; memset(has, 0, sizeof has);
  for (int i = 0; i < N; i++) has[MY[i]][MX[i]] = true;
  memset(distP, 0xFF, sizeof distP); flood(distP, seed(distP, 0, PX, PY), 0);
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) if (open_(x, y)) {
    int n = 0; for (int k = 0; k < 4; k++) n += open_(x + DX[k], y + DY[k]);
    const char *e = !has[y][x] ? "corridor on a gap" : distP[y][x] == 0xFFFF ? "not reachable" : n < 2 ? "dead end" : 0;
    if (e) { snprintf(m, sizeof m, "%s at x %d y %d", e, x, y); return m; }
  }
  return 0;
}
