// Sand puzzle: draw walls on the phone, press Pour, get enough grains of the right colour into every cup. Ink and sand are limited.
// One grain is one LED. It falls, slides off at 45 degrees and stays on anything flatter. The same drawing always gives the same result.
#pragma once
#include "levels.h"
enum { VOID, INKED, SLAB, HOT, PAINT, CUP, INSIDE };
static uint8_t box[H][W], grain[H][W], tint[H][W], still[H][W];                          // tint: colour of a paint gate or a cup
struct Cup { int8_t x, y, w, h; uint8_t c; int need, got; }; struct Tap { int8_t x; uint8_t c; int n, left; };
static Cup cups[4]; static Tap taps[3]; static int nCup, nTap, sLevel, sPhase, sInk, sT, sQuiet, sEnd; static uint32_t sLf;      // phase 0 drawing, 1 pouring, 2 done, 3 missed
static volatile uint32_t sq[128]; static volatile uint8_t sqIn, sqOut;                    // what the phone said, in order: kind << 24 | value
static inline void sandSay(int kind, uint32_t v) { const uint8_t n = (sqIn + 1) & 127; if (n != sqOut) sq[sqIn] = (uint32_t)kind << 24 | v, sqIn = n; }
static const C SAND[8] = {{0, 0, 0}, {62, 38, 2}, {0, 44, 62}, {64, 4, 34}, {60, 14, 0}, {14, 56, 0}, {30, 8, 64}, {44, 44, 36}};
static bool endless() { return taps[0].n == 0; }
static void sandLoad(int n) {
  sLevel = n < 0 ? 0 : n >= LEVELS ? LEVELS - 1 : n; nCup = nTap = sPhase = sInk = sEnd = sT = 0; memset(box, 0, sizeof box); memset(grain, 0, sizeof grain); memset(tint, 0, sizeof tint);
  for (int i = LAT[sLevel]; i < LAT[sLevel + 1]; i++) { const Item &q = ITEMS[i];
    if (q.t == 'S') { taps[nTap++] = {q.x, q.a, q.b, 0}; continue; }
    if (q.t == 'C') { cups[nCup++] = {q.x, q.y, q.w, q.h, q.a, q.b, 0}; for (int y = q.y; y <= q.y + q.h; y++) for (int x = q.x - 1; x <= q.x + q.w; x++) if (in(x, y)) box[y][x] = x < q.x || x == q.x + q.w || y == q.y + q.h ? CUP : INSIDE, tint[y][x] = q.a; continue; }
    for (int y = q.y; y < q.y + q.h; y++) for (int x = q.x; x < q.x + q.w; x++) box[y][x] = q.t == 'R' ? SLAB : q.t == 'L' ? HOT : PAINT, tint[y][x] = q.a; }
}
static bool sandFree(int x, int y) { if (!in(x, y) || box[y][x] > INKED) return false; for (int i = 0; i < nTap; i++) if (y < 3 && abs(x - taps[i].x) < 2) return false; return true; }
static void sandLine(uint32_t v) {                     // from cell a to cell b: a * 714 + b, plus 714 * 714 to rub out. The page does exactly the same
  const bool rub = v >= 714 * 714; v %= 714 * 714; int x = v / 714 % W, y = v / 714 / W; const int X = v % 714 % W, Y = v % 714 / W;
  const int dx = abs(X - x), dy = -abs(Y - y), sx = x < X ? 1 : -1, sy = y < Y ? 1 : -1; int e = dx + dy;
  if (sPhase == 0 || (sPhase == 1 && endless())) for (;;) {
    if (sandFree(x, y)) { if (rub && box[y][x]) box[y][x] = VOID, sInk--; else if (!rub && !box[y][x] && sInk < INK[sLevel]) box[y][x] = INKED, grain[y][x] = 0, sInk++; }
    if (x == X && y == Y) break; const int e2 = 2 * e; if (e2 >= dy) e += dy, x += sx; if (e2 <= dx) e += dx, y += sy; }
}
static void sandPhase(int p) {
  sPhase = p; if (p > 1) return; memset(grain, 0, sizeof grain); memset(still, 0, sizeof still); sLf = 12345; sT = sQuiet = 0;
  for (int i = 0; i < nCup; i++) cups[i].got = 0; for (int i = 0; i < nTap; i++) taps[i].left = p ? taps[i].n : 0;
}
static int sandPct() { if (!nCup) return 0; int p = 100; for (int i = 0; i < nCup; i++) { const int q = cups[i].got * 100 / cups[i].need; if (q < p) p = q; } return p; }
static bool opened(int x, int y) { return in(x, y) && (box[y][x] == VOID || box[y][x] == PAINT || box[y][x] == INSIDE || box[y][x] == HOT); }
#ifndef SAND_SEEN
#define SAND_SEEN(x, y, c)
#endif
static void sandStep() {
  sT++; bool any = false;
  for (int y = H - 1; y >= 0; y--) for (int i = 0; i < W; i++) { const int x = sT & 1 ? i : W - 1 - i; const uint8_t g = grain[y][x]; if (!g) continue;
    if (y == H - 1) { grain[y][x] = 0; any = true; continue; }                              // off the bottom: lost
    int X = x; bool go = opened(x, y + 1) && !grain[y + 1][x];
    if (!go) { sLf = sLf * 1103515245 + 12345; int d = sLf >> 16 & 1 ? 1 : -1; for (int k = 0; k < 2 && !go; k++, d = -d) if (opened(x + d, y) && box[y][x + d] != HOT && opened(x + d, y + 1) && !grain[y + 1][x + d]) go = true, X = x + d; }   // not through between two corners
    if (!go) { if (still[y][x] < 255) still[y][x]++; if (!sPhase && !endless() && still[y][x] > 24) grain[y][x] = 0; continue; }
    grain[y][x] = 0; any = true; const uint8_t t = box[y + 1][X]; SAND_SEEN(X, y + 1, g)
    if (t == HOT) continue;
    if (t == INSIDE) { if (sPhase) for (int c = 0; c < nCup; c++) if (X >= cups[c].x && X < cups[c].x + cups[c].w && g == cups[c].c && cups[c].got < cups[c].need) cups[c].got++; continue; }
    grain[y + 1][X] = t == PAINT ? tint[y + 1][X] : g; still[y + 1][X] = 0; }
  for (int i = 0; i < nTap; i++) { Tap &t = taps[i]; const bool drip = !sPhase && !endless() && sT % 40 == 1;                       // while drawing a single test grain falls now and then
    if ((t.left || drip || (sPhase == 1 && endless())) && sT % 2 && !grain[1][t.x]) { grain[1][t.x] = t.c ? t.c : 1 + sT / 90 % 7; still[1][t.x] = 0; any = true; if (t.left) t.left--; } }
  if (sPhase != 1 || endless()) return;
  sQuiet = any ? 0 : sQuiet + 1; bool full = true; for (int i = 0; i < nCup; i++) full &= cups[i].got >= cups[i].need;
  if (full) sPhase = 2, sEnd = 3200 / TICK; else if (sQuiet > 12 || sT > 1500) sPhase = 3, sEnd = 2200 / TICK;
}
static void sandNew() { sandLoad(sLevel); }
static void sandTick() {
  while (sqOut != sqIn) { const uint32_t q = sq[sqOut]; sqOut = (sqOut + 1) & 127; const int k = q >> 24, v = q & 0xFFFFFF; if (k == 0) sandLine(v); else if (k == 1) sandLoad(v); else if (v == 2) sandLoad(sLevel); else if (v == 1 ? sPhase != 2 : sPhase == 1 || sPhase == 3) sandPhase(v); }
  static int beat = 0; if (sPhase < 2) { if (++beat % 3) sandStep(); }                      // 27 steps a second
  else if (--sEnd <= 0) { if (sPhase == 2) sandLoad(sLevel + 1); else sandPhase(0); }
  scoreA = sLevel; scoreB = sPhase * 1000 + sandPct();
}
static void sandDraw(uint32_t now) {
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { C c = {0, 0, 0}; const C t = SAND[tint[y][x]];
    switch (box[y][x]) { case INKED: c = {40, 40, 40}; break; case SLAB: c = {9, 9, 11}; break; case HOT: c = {(uint8_t)(26 + (x * 7 + now / 90) % 5 * 5), (uint8_t)((x * 5 + now / 130) % 4), 0}; break;
      case PAINT: if ((x + now / 160) % 2 == 0) c = {(uint8_t)(t.r / 3), (uint8_t)(t.g / 3), (uint8_t)(t.b / 3)}; break; case CUP: c = {(uint8_t)(t.r / 2), (uint8_t)(t.g / 2), (uint8_t)(t.b / 2)}; break; }
    if (const uint8_t g = grain[y][x]) { const C q = SAND[g]; const int k = 3 + (x * 5 + y * 3 + (still[y][x] ? 0 : sT)) % 3; c = {(uint8_t)(q.r * k / 5), (uint8_t)(q.g * k / 5), (uint8_t)(q.b * k / 5)}; }
    fb[y][x] = c; }
  for (int i = 0; i < nTap; i++) { const C c = taps[i].c ? SAND[taps[i].c] : SAND[1 + sT / 90 % 7]; for (int k = -1; k < 2; k++) dot(taps[i].x + k, 0, c); }
  for (int i = 0; i < nCup; i++) { const Cup &q = cups[i]; const int all_ = q.w * q.h, n = q.got * all_ / q.need; const C c = SAND[q.c]; const bool fl = q.got >= q.need && (now / 150) & 1;
    for (int k = 0; k < n; k++) dot(q.x + k % q.w, q.y + q.h - 1 - k / q.w, fl && sPhase == 2 ? C{70, 70, 70} : c); }
  if (sPhase == 2) for (int k = 0; k < 40; k++) { const int x = (k * 13 + 5) % W, y = ((int)(now / 45) + k * 11) % 40; if (y < 26) dot(x, y, SAND[1 + k % 7]); }                                                            // confetti
  if (sPhase == 3 && (now / 200) & 1) for (int i = 0; i < nCup; i++) if (cups[i].got < cups[i].need) for (int x = cups[i].x - 1; x <= cups[i].x + cups[i].w; x++) dot(x, cups[i].y + cups[i].h, {70, 0, 0});   // these got too little
}
