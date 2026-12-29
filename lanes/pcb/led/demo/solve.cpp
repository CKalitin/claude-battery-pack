// Finds a way through each level of the sand puzzle, with little ink: g++ -O2 -o solve solve.cpp && ./solve LEVEL SEED SECONDS -> level, share, ink, lines; or ./solve LEVEL 3,4-8,9 ... tries these lines
#include <cstdio>
#include <cstdlib>
#include <ctime>
static int nearC[4]; static void seen(int x, int y, int c);
#define SAND_SEEN(x, y, c) seen(x, y, c);
#include "src/anim.h"
static void seen(int x, int y, int c) { for (int i = 0; i < nCup; i++) { const Cup &q = cups[i]; const int dx = x < q.x ? q.x - x : x >= q.x + q.w ? x - q.x - q.w + 1 : 0, d = y > q.y ? 99 : dx * 2 + (q.y - y) + (c != q.c) * 25; if (d < nearC[i]) nearC[i] = d; } }
struct Way { int n; int v[8][4]; };
static double run(const Way &w, int &ink, int &pct) {
  sandLoad(sLevel); for (int i = 0; i < w.n; i++) sandLine((w.v[i][1] * W + w.v[i][0]) * 714 + w.v[i][3] * W + w.v[i][2]); ink = sInk; for (int &q : nearC) q = 99;
  sandPhase(1); while (sPhase == 1) sandStep(); pct = sandPct(); double s = 0;
  for (int i = 0; i < nCup; i++) s += (cups[i].got >= cups[i].need ? 1 : 0.9 * cups[i].got / cups[i].need) - 0.004 * nearC[i]; s /= nCup; return pct >= 100 ? 3 - 0.01 * ink : s - 0.0005 * ink;
}
int main(int c, char **a) {
  sLevel = atoi(a[1]);
  if (c > 2 && strchr(a[2], '-')) { Way w = {}; for (int i = 2; i < c; i++) { int *v = w.v[w.n++]; sscanf(a[i], "%d,%d-%d,%d", v, v + 1, v + 2, v + 3); } int ink, pct; run(w, ink, pct); printf("level %d by hand: %d %%, ink %d, %d steps\n", sLevel, pct, ink, sT); return 0; }
  rs = atoi(a[2]) * 7919 + 1; const double sec = atof(a[3]); const time_t t0 = time(0); Way best = {}; double bs = -9; int bi = 0, bp = 0; long n = 0;
  auto seg = [](int *v) { v[0] = rnd(W); v[1] = 3 + rnd(24); const int l = 2 + rnd(14), d = rnd(2) ? 1 : -1; v[2] = v[0] + d * (int)rnd(l + 1); v[3] = v[1] + l; v[2] = v[2] < 0 ? 0 : v[2] > W - 1 ? W - 1 : v[2]; v[3] = v[3] > 32 ? 32 : v[3]; };
  while (time(0) - t0 < sec) { Way cur = {}; cur.n = 1 + rnd(5); for (int i = 0; i < cur.n; i++) seg(cur.v[i]); int ink, pct; double s = run(cur, ink, pct); n++;
    for (int fail = 0; fail < 900 && time(0) - t0 < sec; n++) { Way q = cur; const int r = rnd(10); if (r == 0 && q.n < 8) seg(q.v[q.n++]); else if (r == 1 && q.n > 1) { const int k = rnd(q.n); for (int j = 0; j < 4; j++) q.v[k][j] = q.v[q.n - 1][j]; q.n--; } else if (r == 2) seg(q.v[rnd(q.n)]); else { int *v = q.v[rnd(q.n)]; for (int k = 0, m = 1 + rnd(15); k < 4; k++) if (m >> k & 1) { v[k] += (int)rnd(5) - 2; const int hi = k & 1 ? 32 : W - 1; v[k] = v[k] < 0 ? 0 : v[k] > hi ? hi : v[k]; } }
      const double e = run(q, ink, pct); if (e > s) { fail = 0; } else fail++; if (e >= s - 0.02 * (rnd(100) < 5)) { cur = q; s = e; } if (e > bs) bs = e, best = q, bi = ink, bp = pct; } }
  printf("%d %d %d", sLevel, bp, bi); for (int i = 0; i < best.n; i++) printf(" %d,%d-%d,%d", best.v[i][0], best.v[i][1], best.v[i][2], best.v[i][3]); printf("  # %ld tries\n", n);
}
