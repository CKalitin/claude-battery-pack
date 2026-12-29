// Frog Jump (Night Shift until 28 Dec 2026, so the names in here start with ns and night): a small frog hops up through a dark factory, one lane at a time. Drones run over it, coolant is crossed on moving platforms, laser gates open and close.
// A cell is 3 x 3 LEDs: 7 columns, 11 lanes in view. x in 1/256 LED. Every moving thing is a function of the step count T, so the board's own player can look ahead.
#pragma once
enum { FLOOR_, DRONE, COOL, LASER };
struct Lane { uint8_t type, block, w, period; int v, off; };                                // block: pillars, one bit a column
static const int NL = 32, CELL = 3 * 256, HOP = 4, OVER = 875 / TICK;      // OVER: from the crash to the new game; a key starts it after 0.55 s
static Lane ln[NL]; static int nsMade, nsLeft, nsKind, nsOpen, nsT, nsLane, nsX, nsFrom, nsFromX, nsHop, nsEnd, nsBump, nsBumpD, nsBumpN, nsBumpC, nsTick; static bool nsGo, nsMine; static float nsCam, nsCreep;
static volatile int hop1 = -1, hop2 = -1;
static inline void hopKey(int d, uint32_t now) { if (hop1 < 0) hop1 = d; else hop2 = d; finger(0, 500, now); }
static Lane &lane(int n) { return ln[n & (NL - 1)]; }
static void laneMake() {
  const int n = nsMade++, hard = n > 80 ? 8 : n / 10; Lane &l = lane(n); l = {FLOOR_, 0, 0, 1, 0, 0};
  if (n > 3 && !nsLeft) { static int was = 0; if (nsKind) nsKind = 0, nsLeft = 1 + (rnd(3) == 0); else { do nsKind = 1 + rnd(3); while (nsKind == was); was = nsKind; nsLeft = nsKind == LASER ? 1 : 1 + rnd(nsKind == COOL ? 2 : hard > 2 ? 3 : 2); } }
  if (n > 3) nsLeft--;
  l.type = n > 3 ? nsKind : FLOOR_; const Lane before = n ? lane(n - 1) : l; const int sg = l.type != FLOOR_ && before.type == l.type ? (before.v > 0 ? -1 : 1) : rnd(2) ? 1 : -1;   // neighbours run opposite ways: at the same speed they might never line up
  if (l.type == FLOOR_) { const int to = rnd(7), a = to < nsOpen ? to : nsOpen, b = to < nsOpen ? nsOpen : to;     // one way through always stays open: from the last open column to the next
    if (n > 1) for (int k = 0; k < 3; k++) { const int c = rnd(7); if (c < a || c > b) l.block |= 1 << c; } nsOpen = to;
    const int was = n ? lane(n - 1).block : 0;              // no dead ends: from every free stretch of the lane before, at least one column leads on
    for (int a = 0; a < 7; a++) if (!(was >> a & 1)) { int b = a; while (b < 6 && !(was >> (b + 1) & 1)) b++; const int run = ((2 << b) - 1) & ~((1 << a) - 1); if ((l.block & run) == run) l.block &= ~(1 << (a + rnd(b - a + 1))); a = b; } }
  else if (l.type == DRONE) { l.w = rnd(3) ? 4 : 7; l.period = l.w + 11 + rnd(6) - (hard > 4 ? 2 : 0); l.v = sg * (int)(30 + rnd(30) + 5 * hard); }              // 3 to 9 LEDs a second
  else if (l.type == COOL) { l.w = hard > 4 ? 7 : 9; l.period = l.w + 5 + rnd(4); l.v = sg * (int)(16 + rnd(14) + 2 * hard); }
  l.off = rnd(256 * 20);
}
static int into(const Lane &l, int x, int T) { const int p = l.period * 256; int r = (x - l.off - l.v * T) % p; return r < 0 ? r + p : r; }    // how far x is past the start of the thing before it
static int laser(const Lane &l, int T) { const int p = (T + l.off) % 130; return p < 26 ? 2 : p > 95 ? 1 : 0; }                              // 2 on, 1 about to
static bool hurt(int n, int x, int T, int slack) {     // frog at x in lane n: is it hit
  const Lane &l = lane(n);
  if (l.type == DRONE) { const int r = into(l, x + slack, T); return r < l.w * 256 || r + CELL - 2 * slack > l.period * 256; }
  return l.type == LASER && laser(l, T) == 2;
}
static bool wet(int n, int x, int T, int slack) { const Lane &l = lane(n); if (l.type != COOL) return false; const int r = into(l, x + CELL / 2, T); return r < slack || r > l.w * 256 - slack || x < -256 || x > 19 * 256; }
static bool target(int n, int x, int d, int &tn, int &tx) {                                  // where a hop leads; false: a wall or a pillar
  tn = n + (d == 0) - (d == 2); tx = x + (d == 3 ? CELL : d == 1 ? -CELL : 0); if (tn < 0 || tn < nsMade - NL + 2) return false;
  if (lane(tn).type != COOL) { int c = (tx + CELL / 2) >> 8; if (c < 0 || c >= 21) return false; c /= 3; if (lane(tn).block >> c & 1) return false; tx = c * CELL; }
  else if (tx < 0 || tx > 18 * 256) return false;
  return true;
}
static void nightNew() {
  scoreA = nsMade = nsLeft = nsKind = nsT = nsLane = nsHop = nsEnd = nsBump = nsTick = 0; nsOpen = 3; nsX = nsFromX = 3 * CELL; nsFrom = 0; nsGo = false; nsCam = -2; nsCreep = 0; hop1 = -1; hop2 = -1;
  for (int i = 0; i < 16; i++) laneMake();
}
static int nsThink() {                                 // tries all ways for 16 hops ahead and takes the one that is furthest up for the longest; -1 = wait
  struct S { int x; int16_t val; int8_t first; }; static S a[2][6][21]; const int L = 6; memset(a, 0, sizeof a);
  a[0][1][nsX < 0 ? 0 : nsX >> 8] = {nsX, 1, 9}; const int base = nsLane - 1;
  for (int s = 0; s < 16; s++) { auto &from = a[s & 1], &to = a[~s & 1]; memset(to, 0, sizeof to); const int T = nsT + s * HOP; bool any = false;
    for (int i = 0; i < L; i++) for (int k = 0; k < 21; k++) if (from[i][k].val) for (int d = 0; d < 5; d++) {
      const S &q = from[i][k]; int n = base + i, x = q.x, tn = n, tx = x; if (n < 0) continue;
      if (d < 4 && !target(n, x, d, tn, tx)) continue; if (tn - base < 0 || tn - base >= L) continue;
      if (d > 3 || d & 1) tx += lane(n).type == COOL ? lane(n).v * HOP : 0;
      bool bad = false; for (int t = 1; t <= HOP && !bad; t++) bad = d > 3 || d & 1 ? hurt(tn, tx, T + t, -200) : (t < 3 && hurt(n, x, T + t, -100)) || (t > 1 && hurt(tn, tx, T + t, -200));
      if (bad || wet(tn, tx, T + HOP, 300) || tx < 0 || tx > 18 * 256) continue;
      S &o = to[tn - base][tx >> 8]; const int16_t v = q.val + 4 * (tn - base) + (d == 4); if (v > o.val) o = {tx, v, (int8_t)(s ? q.first : d == 4 ? 9 : d)}; any = true;
    }
    if (!any) { int b = 0, f = 9; for (auto &r : from) for (auto &q : r) if (q.val > b) b = q.val, f = q.first; return f == 9 ? -1 : f; }
  }
  int b = 0, f = 9; for (auto &r : a[0]) for (auto &q : r) if (q.val > b) b = q.val, f = q.first;
  return f == 9 ? -1 : f;
}
static void nightTick(uint32_t now) {
  if (fingerOn[0] && now - fingerT[0] > 6000) fingerOn[0] = false;
  // A game belongs to one player from start to end: the first key starts a new one, and the board only plays again once that is over.
  if (!nsMine && hop1 >= 0) { nightNew(); nsMine = true; return; }
  if (nsMine && !nsGo && !fingerOn[0]) nsMine = false;
  const bool human = nsMine;
  if (nsEnd) { if (nsEnd > 325 / TICK) { hop1 = -1; hop2 = -1; } if (--nsEnd == 0 || hop1 >= 0) nightNew(); return; }
  nsT++; const Lane &on = lane(nsLane);
  if (on.type == COOL && (!nsHop || nsFrom == nsLane)) nsX += on.v, nsFromX += on.v;         // the platform carries it
  if (nsHop) nsHop--;
  if (!nsHop) {
    if (nsLane > scoreA) { scoreA = nsLane; nsTick = 8; nsCreep = nsCreep > 3 ? nsCreep - 3 : 0; if (human && scoreA > scoreB) scoreB = scoreA; }      // on landing, before the next hop starts
    nsFrom = nsLane; nsFromX = nsX; int d = -1;
    if (human) { d = hop1; hop1 = hop2; hop2 = -1; } else if (!wet(nsLane, nsX, nsT, 0) && !hurt(nsLane, nsX, nsT, 200)) d = nsThink();
    int n = -1, x = -1; if (d >= 0 && !wet(nsLane, nsX, nsT, 0) && target(nsLane, nsX, d, n, x)) { nsLane = n; nsX = x; nsHop = HOP; nsGo = true; }
    else if (d >= 0) nsBump = 12, nsBumpD = d, nsBumpN = n, nsBumpC = x < 0 ? -1 : (x + CELL / 2) / CELL;                      // blocked: show by what
  }
  if (nsBump) nsBump--;
  if (nsTick) nsTick--;
  while (nsMade < nsLane + 16) laneMake();
  const bool half = nsHop > HOP / 2; const float goal = 3 * nsLane - 2 + nsCreep;          // the frog's lane and the next one stay below the board's gaps
  nsCam += (goal - nsCam) * 0.35f; if (nsGo) nsCreep += 0.008f;              // the view creeps on, so waiting for ever is no way out
  if (hurt(half ? nsFrom : nsLane, half ? nsFromX : nsX, nsT, 200) || (!nsHop && wet(nsLane, nsX, nsT, 0)) || nsCreep > 4) nsEnd = OVER;
}
static void nightScore(int v, int lit) {               // over the map, no strip of its own: figures 6 x 8 in rows 0 to 7, from 1000 on 3 x 8, so that five fit. The map shines through; right beside a figure it is dimmer
  static const uint8_t R[8] = {0, 0, 1, 1, 2, 3, 3, 4}; static uint8_t on[10][W + 2]; memset(on, 0, sizeof on);
  int n = 1; for (int q = v; q > 9; q /= 10) n++; const int w = n > 3 ? 1 : 2, step = 3 * w + 1, x0 = (W + 1 - step * n) / 2;
  for (int k = n - 1; k >= 0; k--, v /= 10) for (int r = 0; r < 8; r++) for (int i = 0; i < 3 * w; i++) { const int x = x0 + step * k + i; if (x >= 0 && x < W) on[r + 1][x + 1] = FONT[v % 10][R[r]] >> (2 - i / w) & 1; }
  for (int y = 0; y < 9; y++) for (int x = 0; x < W; x++) { C &c = fb[y][x]; const bool me = on[y + 1][x + 1]; bool by = false; for (int a = 0; a < 9; a++) { const int yy = y + a / 3, xx = x + a % 3; if (yy < 10 && on[yy][xx]) by = true; }
    if (me) c = {(uint8_t)(lit + c.r / 6), (uint8_t)(lit + c.g / 6), (uint8_t)(lit + c.b / 6)}; else if (by) c = {(uint8_t)(c.r / 5), (uint8_t)(c.g / 5), (uint8_t)(c.b / 5)}; }
}
static void nightDraw(uint32_t now) {
  const int cam = (int)floorf(nsCam); clr();
  for (int y = 0; y < H; y++) { const int up = H - 1 - y + cam, n = up < 0 ? -1 : up / 3, r = up - 3 * n; if (n < 0 || n >= nsMade || n < nsMade - NL) continue; const Lane &l = lane(n);      // r: 0 lowest row of the lane
    for (int x = 0; x < W; x++) { C c = {0, 0, 0};
      if (l.type == FLOOR_) { c = (x / 3 + n) & 1 ? C{0, 1, 1} : C{1, 1, 1}; if (l.block >> (x / 3) & 1) c = nsBump && n == nsBumpN && x / 3 == nsBumpC ? C{110, 110, 110} : r == 2 ? C{72, 6, 120} : C{48, 0, 84}; }
      else if (l.type == DRONE) { const int q = into(l, x * 256 + 128, nsT) >> 8; if (q < l.w) { const bool nose = l.v > 0 ? q == l.w - 1 : q == 0; c = nose ? C{60, 56, 30} : r == 1 ? C{50, 6, 0} : C{30, 2, 8}; } else if (r == 0 && x % 4 == 0) c = {5, 4, 0}; }
      else if (l.type == COOL) { const int q = into(l, x * 256 + 128, nsT) >> 8; if (q < l.w) c = q == 0 || q == l.w - 1 ? C{12, 7, 1} : C{26, 15, 2}; else c = (x * 5 + r * 3 + now / 220) % 7 == 0 ? C{0, 12, 18} : C{0, 3, 10}; }
      else { const int s = laser(l, nsT); c = (x + r) & 1 ? C{1, 1, 1} : C{0, 0, 1}; if (x == 0 || x == W - 1) c = s ? C{50, 0, 10} : C{0, 24, 4}; else if (r == 1 && s == 2) c = {70, 0, 24}; else if (r == 1 && s == 1 && (now / 90) & 1 && x % 2 == 0) c = {24, 0, 6}; else if (s == 2) c = {12, 0, 4}; }
      fb[y][x] = c; } }
  nightScore(scoreA, nsEnd ? (nsEnd * TICK / 150) & 1 ? 50 : 16 : 30 + 3 * nsTick);     // flares up at every new lane, blinks when it is over
  const float f = nsHop ? 1 - (float)nsHop / HOP : 1; const float px = (nsFromX + (nsX - nsFromX) * f) / 256, pl = 3 * (nsFrom + (nsLane - nsFrom) * f) + (nsHop ? 1 : 0);
  const int nudge = nsBump > 8 && !nsHop, x = (int)lroundf(px) + (nudge ? (nsBumpD == 3) - (nsBumpD == 1) : 0), y = H - 1 - (int)lroundf(pl) + cam - (nudge ? (nsBumpD == 0) - (nsBumpD == 2) : 0);
  if (nsEnd) { const float t = 1 - (float)nsEnd / OVER; if (t < 0.7f) boom(x + 1, y - 1, t / 0.7f); return; }
  for (int i = 0; i < 3; i++) { dot(x + i, y - 1, i == 1 ? C{34, 70, 8} : C{6, 64, 2}); dot(x + i, y, i == 1 ? C{4, 26, 0} : C{6, 64, 2}); }
  dot(x + 1, y - 2, {34, 70, 8}); dot(x, y - 2, {0, 0, 0}); dot(x + 2, y - 2, {0, 0, 0});
}
