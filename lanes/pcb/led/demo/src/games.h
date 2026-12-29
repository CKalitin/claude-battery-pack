// Snake, Pong and Breakout, board upright with its wire end up. Positions are in LEDs; one step every TICK ms.
#pragma once
static int scoreA, scoreB;                             // shown on the page: Snake length eaten, Pong bottom and top, Breakout bricks and lives
static const uint8_t FONT[10][5] = {{7,5,5,5,7},{2,6,2,2,7},{7,1,7,4,7},{7,1,7,1,7},{5,5,7,1,1},{7,4,7,1,7},{7,4,7,5,7},{7,1,2,2,2},{7,5,7,5,7},{7,5,7,1,7}};
static void numAt(int v, int x0, int y, C c) {                   // 3 x 5 figures, centred on column x0; rows 0 to 8 and 26 to 33 have no gaps
  const int n = v > 99 ? 3 : v > 9 ? 2 : 1;
  for (int k = n - 1; k >= 0; k--, v /= 10) for (int r = 0; r < 5; r++) for (int i = 0; i < 3; i++)
    if (FONT[v % 10][r] >> (2 - i) & 1) dot(x0 + 1 - 2 * n + 4 * k + i, y + r, c);
}
static void num(int v, int y, C c) { numAt(v, 10, y, c); }
static void splat(float x, float y, C c) {             // a point between LEDs is shared out, so it glides and shows beside a gap
  const int X = (int)floorf(x), Y = (int)floorf(y); const float fx = x - X, fy = y - Y;
  for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) if (X + i >= 0 && X + i < W && Y + j >= 0 && Y + j < H) mix(X + i, Y + j, c, (i ? fx : 1 - fx) * (j ? fy : 1 - fy));
}
static bool lit(int x, int y) {                        // is there an LED here
  static bool has[H][W], done = false;
  if (!done) { for (int i = 0; i < N; i++) has[MY[i]][MX[i]] = true; done = true; }
  return has[y][x];
}

// ---- paddles: where the fingers are, 0 to 1000 from left to right. [0] bottom, [1] top. No finger for 6 s: the board plays that side.
static volatile int fingerX[2] = {500, 500}; static volatile uint32_t fingerT[2]; static volatile bool fingerOn[2];
static inline void finger(int side, int x, uint32_t now) { fingerX[side] = x; fingerT[side] = now; fingerOn[side] = true; }
static float pad[2];
static const float HALF = 2;                           // a paddle is 5 LEDs wide
static float clampf(float v, float lo, float hi) { return v < lo ? lo : v > hi ? hi : v; }
static void padStep(int side, float aim, float fastest, uint32_t now) {
  if (fingerOn[side] && now - fingerT[side] > 6000) fingerOn[side] = false;
  const float want_ = fingerOn[side] ? HALF + fingerX[side] / 1000.0f * (W - 1 - 2 * HALF) : clampf(aim, HALF, W - 1 - HALF), d = want_ - pad[side];
  pad[side] += fingerOn[side] ? d * 0.7f : clampf(d, -fastest, fastest);
}
static void padDraw(int side, int y, C c) {
  for (int x = 0; x < W; x++) { const float in = HALF + 1 - fabsf(x - pad[side]); if (in > 0) mix(x, y, c, in > 1 ? 1 : in); }
}
static float bx, by, vx, vy, speed;
static void aimBall(float off, int dir) { const float a = clampf(off / 3, -1, 1) * 0.95f; vx = speed * sinf(a); vy = dir * speed * cosf(a); }

// ---- Pong: first to 7
static int pongWait, pongEnd, serveTo;
static void pongServe(int to) { serveTo = to; bx = 10; by = 16.5f; speed = 15.0f * TICK / 1000; aimBall(((int)rnd(41) - 20) / 10.0f, to ? -1 : 1); pongWait = 1300 / TICK; }
static void pongNew() { scoreA = scoreB = pongEnd = 0; pad[0] = pad[1] = 10; pongServe(rnd(2)); }
static void pongTick(uint32_t now) {
  static float slip[2];
  for (int s = 0; s < 2; s++) { const bool coming = s ? vy < 0 : vy > 0; padStep(s, coming ? bx + slip[s] : 10, 10.5f * TICK / 1000, now); }
  if (pongEnd) { if (--pongEnd == 0) pongNew(); return; }
  if (pongWait) { pongWait--; return; }
  const float oy = by; bx += vx; by += vy;
  if (bx < 0) bx = -bx, vx = -vx; else if (bx > W - 1) bx = 2 * (W - 1) - bx, vx = -vx;
  for (int s = 0; s < 2; s++) {
    const float line = s ? 2 : 31; const bool cross = s ? oy >= line && by < line : oy <= line && by > line;
    if (!cross || fabsf(bx - pad[s]) > HALF + 0.9f) continue;
    speed = clampf(speed * 1.05f, 0, 0.8f); by = line; aimBall(bx - pad[s] + ((int)rnd(21) - 10) / 40.0f, s ? 1 : -1);
    slip[!s] = ((int)rnd(61) - 30) / 13.0f;            // the board's own player isn't perfect
  }
  if (by < -1 || by > H) { const int to = by < 0; (to ? scoreA : scoreB)++; if (scoreA > 6 || scoreB > 6) pongEnd = 3500 / TICK; else pongServe(to); }
}
static void pongDraw() {
  static const C A = {0, 34, 40}, B = {52, 14, 0};
  clr();
  for (int x = 0; x < W; x += 2) dot(x, 20, {3, 3, 4});
  if (pongEnd) { const bool top = scoreB > scoreA; if ((pongEnd * TICK / 250) & 1) for (int y = top ? 0 : 26; y < (top ? 8 : H); y++) for (int x = 0; x < W; x++) fb[y][x] = top ? C{16, 5, 0} : C{0, 11, 13}; }
  if (pongEnd || pongWait) { num(scoreB, 3, B); num(scoreA, 26, A); }
  padDraw(0, 32, A); padDraw(1, 1, B);
  if (!pongEnd) splat(bx, by, {60, 60, 60});
}

// ---- Breakout: 6 rows of 7 bricks, 3 lives
static uint8_t brick[6][7]; static int bricks, brLives, brWait, brEnd, brLevel;
static void brServe() { bx = pad[0]; by = 31; speed = (13.0f + 2 * brLevel) * TICK / 1000; brWait = 1200 / TICK; }
static void brWall() { memset(brick, 1, sizeof brick); bricks = 42; brServe(); }
static void breakNew() { scoreA = brEnd = brLevel = 0; scoreB = brLives = 3; pad[0] = 10; brWall(); }
static bool brHit(int x, int y) { const int r = y - 3, c = x / 3; if (r < 0 || r > 5 || x < 0 || x >= W || !brick[r][c]) return false; brick[r][c] = 0; bricks--; scoreA++; return true; }
static void breakTick(uint32_t now) {
  static float slip = 0;
  padStep(0, bx + slip, 14.0f * TICK / 1000, now);
  if (brEnd) { if (--brEnd == 0) breakNew(); return; }
  if (brWait) { bx = pad[0]; by = 31; if (--brWait == 0) aimBall(((int)rnd(31) - 15) / 10.0f, -1); return; }
  bx += vx; if (bx < 0) bx = -bx, vx = -vx; else if (bx > W - 1) bx = 2 * (W - 1) - bx, vx = -vx;
  if (brHit((int)(bx + 0.5f), (int)(by + 0.5f))) vx = -vx, bx += vx;
  const float oy = by; by += vy; if (by < 0) by = -by, vy = -vy;
  if (brHit((int)(bx + 0.5f), (int)(by + 0.5f))) vy = -vy, by += vy;
  if (oy <= 31 && by > 31 && fabsf(bx - pad[0]) <= HALF + 0.9f) { by = 31; speed = clampf(speed * 1.02f, 0, 0.75f); aimBall(bx - pad[0], -1); slip = ((int)rnd(61) - 30) / 13.0f; }
  if (!bricks) { brLevel++; brWall(); }
  else if (by > H) { scoreB = --brLives; if (brLives) brServe(); else brEnd = 3500 / TICK; }
}
static void breakDraw() {
  static const C col[6] = {{40, 0, 0}, {40, 10, 0}, {30, 20, 0}, {0, 28, 0}, {0, 14, 32}, {18, 0, 34}};
  clr();
  for (int r = 0; r < 6; r++) for (int x = 0; x < W; x++) if (brick[r][x / 3]) { C c = col[r]; if ((x / 3 + r) & 1) c = {(uint8_t)(c.r / 2), (uint8_t)(c.g / 2), (uint8_t)(c.b / 2)}; fb[3 + r][x] = c; }
  for (int i = 0; i < brLives; i++) dot(1 + 2 * i, 33, {24, 24, 24});
  padDraw(0, 32, {0, 34, 40});
  if (brEnd) num(scoreA, 26, (brEnd * TICK / 300) & 1 ? C{50, 8, 0} : C{40, 40, 40}); else splat(bx, by, {60, 60, 60});
}

// ---- Snake: goes round the edges, dies only on itself. Waits for the first arrow.
static uint16_t body[H * W]; static int snLen, snHead, snDir, snT, snEnd, snGrow, foodX, foodY; static bool snGo;
static volatile int turn1 = -1, turn2 = -1;            // the next two arrows
static inline void snakeKey(int d) { if (turn1 < 0) turn1 = d; else if (d != turn1) turn2 = d; }
static int cell(int i) { return body[(snHead - i + H * W) % (H * W)]; }       // i = 0 is the head
static bool onSnake(int c, int from) { for (int i = from; i < snLen; i++) if (cell(i) == c) return true; return false; }
static void newFood() { do { foodX = rnd(W); foodY = rnd(H); } while (!lit(foodX, foodY) || onSnake(foodY * W + foodX, 0)); }
static void snakeNew() { snLen = 4; snHead = 3; snDir = 3; snT = snEnd = snGrow = 0; snGo = false; turn1 = -1; turn2 = -1; scoreA = scoreB = 0; for (int i = 0; i < 4; i++) body[i] = 29 * W + 6 + i; newFood(); }
static int snakeMs() { const int m = 150 - scoreA * 2; return m < 75 ? 75 : m; }
static void snakeTick() {
  if (snEnd) { if (--snEnd == 0) snakeNew(); return; }
  if (!snGo) { if (turn1 < 0) return; if (turn1 == 1) turn1 = 0; snGo = true; }   // it faces right, so left first means up
  snT += TICK; if (snT < snakeMs()) return; snT -= snakeMs();
  while (turn1 >= 0) { const int d = turn1; turn1 = turn2; turn2 = -1; if (d != snDir && d != (snDir ^ 2)) { snDir = d; break; } }
  const int h = cell(0), x = (h % W + DX[snDir] + W) % W, y = (h / W + DY[snDir] + H) % H, c = y * W + x;
  if (snGrow) { snGrow--; snLen++; }
  if (onSnake(c, 0) && c != cell(snLen - 1)) { snEnd = 3000 / TICK; return; }
  snHead = (snHead + 1) % (H * W); body[snHead] = c;
  if (x == foodX && y == foodY) { scoreA++; snGrow += 2; newFood(); }
}
static void snakeDraw(uint32_t now) {
  clr();
  const bool dead = snEnd && (snEnd * TICK / 250) & 1;
  for (int i = snLen - 1; i >= 0; i--) { const int c = cell(i); const uint8_t g = i ? 26 - 16 * i / snLen : 60; fb[c / W][c % W] = dead ? C{40, 0, 0} : i ? C{0, g, 2} : C{34, g, 10}; }
  const float p = 0.65f + 0.35f * sinf(now * 0.008f);
  if (snEnd) num(scoreA, 1, {40, 40, 40}); else fb[foodY][foodX] = {(uint8_t)(75 * p), 0, (uint8_t)(6 * p)};
}
