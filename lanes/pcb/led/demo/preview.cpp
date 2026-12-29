// Runs the same pictures on a PC and writes raw frames (34 x 21 x RGB, 255 where the board has no LED is not marked).
#include <stdio.h>
#include <stdlib.h>
#include <string>
#include <vector>
#include "src/anim.h"
#include "src/film.h"
static uint32_t top = 0;
static void out(FILE *f, bool chain, const uint8_t *film_) {
  static C o[H][W]; memset(o, 0, sizeof o); uint32_t s = 0;
  for (int i = 0; i < N; i++) { C c = chain ? film(film_, i) : fb[MY[i]][MX[i]]; o[MY[i]][MX[i]] = c; s += c.r + c.g + c.b; }
  if (s > top) top = s;
  fwrite(o, 1, sizeof o, f);
}
int main(int, char **a) {
  const std::string d = a[2]; FILE *f = fopen((d + "/fire.raw").c_str(), "wb");
  for (int n = 0; n < 550; n++) { fireStep(n); out(f, false, 0); }
  fclose(f); printf("fire: light %.2f A at most\n", top / 255.0 * 0.005); top = 0;
  f = fopen((d + "/pac.raw").c_str(), "wb"); gameNew(); int n = 0;
  for (; !gameOver() && n < 240000 / TICK; n++) { gameTick(0); gameDraw(); out(f, false, 0); }
  fclose(f); printf("Pac-Man: %.2f A, first game %d s\n", top / 255.0 * 0.005, n * TICK / 1000); top = 0;
  const char *bad = mazeCheck(); if (bad) { printf("MAZE: %s\n", bad); return 1; }
  long sec = 0, lv = 0, dead = 0, eat = 0; int lo = 1 << 30, hi = 0; const int G = 300;     // many games: how long, how good
  for (int g = 0; g < G; g++) { rs = 1000 + g * 77; gameNew(); int k = 0; while (!gameOver() && k < 600000 / TICK) { gameTick(0); k++; }
    k = k * TICK / 1000; sec += k; if (k < lo) lo = k; if (k > hi) hi = k; lv += level; dead += gameOver(); eat += ghostsEaten; }
  printf("%d games: %d to %d s, mean %.0f s; levels cleared %.2f, ghosts eaten %.1f a game, ended by losing all lives %ld\n", G, lo, hi, (double)sec / G, (double)lv / G, (double)eat / G, dead);
  f = fopen((d + "/games.raw").c_str(), "wb"); uint32_t ms = 100000; rs = 7; int bad2 = 0;
  // Snake with a simple player: towards the food, never straight into itself
  int best = 0, deaths = 0; long eaten = 0; snakeNew();
  for (int i = 0; i < 40 * 60 * 20; i++, ms += TICK) {
    const int h = cell(0); int k = -1, s = 1 << 20;
    for (int q = 0; q < 4; q++) { const int x = (h % W + DX[q] + W) % W, y = (h / W + DY[q] + H) % H; if (q == (snDir ^ 2) || onSnake(y * W + x, 0)) continue; const int c = abs(x - foodX) + abs(y - foodY); if (c < s) s = c, k = q; }
    if (k >= 0 && !snEnd) { turn1 = k; turn2 = -1; }
    const int was = scoreA; snakeTick(); eaten += scoreA > was; if (scoreA > best) best = scoreA; deaths += snEnd == 3000 / TICK; bad2 += !lit(foodX, foodY) || snLen < 4 || snLen > 700;
    if (i < 4000 && i % 800 == 799) { snakeDraw(ms); out(f, false, 0); }
  }
  printf("Snake, 20 min: %ld eaten, best %d, %d deaths, faults %d\n", eaten, best, deaths, bad2);
  // Pong: board against board, then a finger that follows the ball against the board
  for (int human = 0; human < 2; human++) { int w[2] = {0, 0}, pts = 0; pongNew(); bad2 = 0;
    for (int i = 0; i < 40 * 60 * 30; i++, ms += TICK) {
      if (human && i % 4 == 0) finger(0, (int)clampf((bx - 2 + sinf(i * .01f)) / 16 * 1000, 0, 1000), ms);
      const int was = scoreA + scoreB; pongTick(ms); if (scoreA + scoreB > was) { pts++; if (pongEnd) w[scoreB > scoreA]++; }
      bad2 += bx < 0 || bx > 20 || by < -2 || by > 35 || pad[0] < 1.9f || pad[0] > 18.1f || pad[1] < 1.9f || pad[1] > 18.1f;
      if (!human && i < 1000 && i % 200 == 30) { pongDraw(); out(f, false, 0); } }
    printf("Pong, 30 min, %s: %d points (one every %.1f s), games bottom %d top %d, faults %d\n", human ? "finger below, board above" : "board on both sides", pts, 1800.0 / pts, w[0], w[1], bad2); }
  fingerOn[0] = false; breakNew(); bad2 = 0; int over = 0, lev = 0, top2 = 0;
  for (int i = 0; i < 40 * 60 * 30; i++, ms += TICK) { breakTick(ms); over += brEnd == 3500 / TICK; if (brLevel > lev) lev = brLevel; if (scoreA > top2) top2 = scoreA;
    int c = 0; for (auto &r : brick) for (int q : r) c += q; bad2 += c != bricks || bx < 0 || bx > 20 || by < 0 || by > 35; if (i < 5000 && i % 1000 == 900) { breakDraw(); out(f, false, 0); } }
  printf("Breakout, 30 min by itself: %d games over, best level %d, best score %d, faults %d\n", over, lev + 1, top2, bad2);
  for (int human = 0; human < 2; human++) { fingerOn[0] = false; alienNew(); bad2 = 0; int ov = 0, tot = 0; top2 = 0;     // 1: a finger that chases the freighter, never dodges, holds the button
    for (int i = 0; i < 40 * 60 * 20; i++, ms += TICK) {
      if (human && i % 4 == 0) { finger(0, (int)clampf((al[0].x + al[0].v * 38 - 2) / 16 * 1000, 0, 1000), ms); act(i % 40 < 32, ms); }
      const int was = scoreA; alienTick(ms); tot += scoreA > was; ov += alEnd == 4000 / TICK; if (scoreA > top2) top2 = scoreA;
      bad2 += pad[0] < 1.9f || pad[0] > 18.1f || alLives < 0 || alLives > 5; alienDraw(ms); int l = 0; for (auto &r : fb) for (auto &c : r) l += c.r + c.g + c.b; if ((unsigned)l > top) top = l;
      if (human && i > 1200 && i < 6000 && i % 480 == 17) out(f, false, 0); }
    printf("Alien, 20 min, %s: %d destroyed, %d games over, best %d, bombs hit %d, beams %d, faults %d\n", human ? "simple finger" : "by itself", tot, ov, top2, alHits[1], alHits[2], bad2); }
  long levels = 0, died = 0, stuck = 0; int far = 0, quiet = 0, lastX = 0, atSame = 0, worst = 0, lastDie = -1; fingerOn[0] = false; runnerNew();   // the jump and run by itself, lives without end: can every level be finished
  for (int i = 0; i < 40 * 60 * 60; i++, ms += TICK) {
    const int l0 = ruLevel, d0 = ruDead; ruLives = 3; runnerTick(ms); if (ruLevel != l0) { levels++; far = ruLevel; lastDie = -1; atSame = 0; if (ruLevel > 40) runnerNew(); }
    if (ruDead && !d0) { died++; const int at = ruLevel * 1000 + (me.x >> 8) / 12; atSame = at == lastDie ? atSame + 1 : 1; lastDie = at; if (atSame > worst) worst = atSame; if (atSame == 6) printf("  dies again and again: level %d column %d\n", ruLevel, me.x >> 8); }
    if (me.x / U != lastX || ruWin || ruDead) lastX = me.x / U, quiet = 0; else if (++quiet == 400) { stuck++; printf("  stuck: level %d column %d row %d\n", ruLevel, me.x >> 8, me.y >> 8); }
    runnerDraw(ms); int l = 0; for (auto &r : fb) for (auto &c : r) l += c.r + c.g + c.b; if ((unsigned)l > top) top = l;
    if (i < 6000 && i % 240 == 100) out(f, false, 0); }
  printf("Runner, 60 min by itself: %ld levels finished, reached %d, died %ld times, at most %d times in one place, stuck %ld\n", levels, far, died, worst, stuck);
  for (int who = 0; who < 3; who++) { fingerOn[0] = false; scoreB = 0; fireflyNew(); int ends = 0; long sum = 0; uint32_t due = 0; bool armed = false;      // by itself; then a person who reacts 0.1 and 0.2 s late
    for (int i = 0; i < 40 * 60 * 20; i++, ms += TICK) {
      if (who) { const Gate *n = nullptr; for (auto &g : gt) if (g.x + GW > FX - 1 && (!n || g.x < n->x)) n = &g;
        if (!armed && (ffEnd ? ffEnd < 20 : !ffGo || (fy > n->mid + 1.2f && fv > -0.1f))) armed = true, due = ms + 100 * who;
        if (armed && ms >= due) { act(true, ms); act(false, ms); armed = false; } }
      const int e = ffEnd, sc = scoreA; fireflyTick(ms); if (ffEnd && !e) ends++, sum += sc;
      fireflyDraw(ms); int l = 0; for (auto &r : fb) for (auto &c : r) l += c.r + c.g + c.b; if ((unsigned)l > top) top = l;
      if (!who && i < 6000 && i % 600 == 100) out(f, false, 0); }
    printf("Firefly, 20 min, %s: %d flights ended, mean %.0f, best %d\n", who ? who == 1 ? "0.1 s late" : "0.2 s late" : "by itself", ends, ends ? (double)sum / ends : 0, scoreB); }
  { fingerOn[0] = false; scoreB = 0; nightNew(); int ends = 0, best3 = 0, why[4] = {0, 0, 0, 0}, creep = 0, still = 0, longest = 0, last = 0; long sum = 0;
    for (int i = 0; i < 40 * 60 * 30; i++, ms += TICK) { const int e = nsEnd; nightTick(ms); if (nsEnd && !e) { ends++; sum += scoreA; if (3 * nsLane - nsCam < -2) creep++; else why[lane(nsLane).type]++; }
      if (scoreA > best3) best3 = scoreA; if (nsLane != last || nsEnd) last = nsLane, still = 0; else if (++still > longest) longest = still;
      nightDraw(ms); int l = 0; for (auto &r : fb) for (auto &c : r) l += c.r + c.g + c.b; if ((unsigned)l > top) top = l; if (i < 7000 && i % 460 == 300) out(f, false, 0); }
    printf("Night Shift, 30 min by itself: %d games ended, mean %.0f lanes, best %d; ended by drone %d, coolant %d, laser %d, creep %d; longest wait %.1f s\n", ends, ends ? (double)sum / ends : 0, best3, why[1], why[2], why[3], creep, longest * TICK / 1000.0); }
  { battleNew(); int n = 0, t0 = 0, mx = 0, mn = 1 << 30, bad4 = 0, over = 0; long sum = 0, soldiers = 0, faint = 0, touch = 0; unsigned peak = 0;
    for (int i = 0; i < 40 * 60 * 120; i++, ms += TICK) { const int o = baOver; if (o && over != 1) { over = 1; const int d = baT; n++; sum += d; if (d > mx) mx = d; if (d < mn) mn = d; } if (!o) over = 0; battleTick();
      for (int a = 0; a < 2; a++) for (int k = 0; k < MEN; k++) if (men[a][k].hp) { const Man &m = men[a][k]; soldiers++; int see = 0; for (int q = 0; q < 4; q++) see += lit(m.x + q % 2, m.y + q / 2); faint += see < 2; bad4 += !cost(m.x, m.y, false); for (int q = 0; q < k; q++) if (men[a][q].hp) touch += abs(men[a][q].x - m.x) < 3 && abs(men[a][q].y - m.y) < 3; }
      if (i % 4 == 0) { battleDraw(ms); unsigned l = 0; for (auto &r : fb) for (auto &c : r) l += c.r + c.g + c.b; if (l > peak) peak = l; } if (i < 7500 && i % 500 == 499) { battleDraw(ms); out(f, false, 0); } }
    (void)t0; printf("Battle, 120 min: %d battles, %d won by cyan, %d by yellow; %.0f s each, %.0f to %.0f; %ld crushed by tanks, %ld tanks and %ld rock LEDs destroyed; soldiers with under 2 LEDs visible %.1f %%, touching another %.2f %%; light %.2f A; faults %d\n", n, scoreA, scoreB, sum * TICK / 1000.0 / (n ? n : 1), mn * TICK / 1000.0, mx * TICK / 1000.0, crushed, tanksLost, broken, 100.0 * faint / soldiers, 100.0 * touch / soldiers, peak / 255.0 * 0.005, bad4); }
  { const char *ways[] = {"3,15-13,25", "16,26-13,28 7,16-7,16", "10,12-5,17 10,12-15,17", "3,4-8,9 10,25-1,32", "4,5-11,12 14,19-6,27", "10,28-14,24", "2,6-6,10 18,6-14,10 9,17-5,21 11,17-15,21", "3,4-10,11 13,13-7,19 4,21-10,27", "13,7-11,9 13,27-17,32 9,13-6,14", "8,4-15,7 7,6-5,8", "2,8-9,15 18,14-11,21 4,22-10,28"}; int won = 0; unsigned peak = 0;
    for (int l = 0; l < LEVELS; l++) { sandLoad(l); int v[4], n; for (const char *w = ways[l]; sscanf(w, " %d,%d-%d,%d%n", v, v + 1, v + 2, v + 3, &n) == 4; w += n) sandSay(0, (v[1] * W + v[0]) * 714 + v[3] * W + v[2]);
      for (int i = 0; i < 20; i++, ms += TICK) sandTick(); sandDraw(ms); out(f, false, 0); const int ink = sInk; sandSay(2, 1); int k = 0, mid = 0, w = 0;
      for (; k < 3000 && !w; k++, ms += TICK) { sandTick(); sandDraw(ms); unsigned s = 0; for (auto &r : fb) for (auto &c : r) s += c.r + c.g + c.b; if (s > peak) peak = s; if (sPhase > 1) w = sPhase; if (k == 150 || (w && k < 150 && !mid)) out(f, false, 0), mid = 1; }
      sandDraw(ms); out(f, false, 0); won += w == 2; printf("Sand level %d: ink %d of %d, %s after %.1f s\n", l + 1, ink, INK[l], w == 2 ? "solved" : w == 3 ? "NOT solved" : "endless", k * TICK / 1000.0); }
    printf("Sand: %d of %d solved; light %.2f A\n", won, LEVELS - 1, peak / 255.0 * 0.005); }
  fclose(f); printf("games: light %.2f A\n", top / 255.0 * 0.005); top = 0;
  f = fopen((d + "/film.raw").c_str(), "wb"); for (int n = 3; n; n--) { digit(n); out(f, false, 0); }
  auto file = [](std::string n) { std::vector<uint8_t> q; FILE *b = fopen(n.c_str(), "rb"); fseek(b, 0, SEEK_END); q.resize(ftell(b)); rewind(b); if (fread(q.data(), 1, q.size(), b) != q.size()) exit(1); fclose(b); return q; };
  const auto pk = file(a[1]), raw = file(d + "/film4.raw"); const uint32_t F = filmFrames(pk.data()); long wrong = 0;
  for (uint32_t i = 0; i < F; i++) { filmTo(pk.data(), i); wrong += memcmp(filmNow, &raw[i * FILM_BYTES], FILM_BYTES) != 0; out(f, true, filmNow); }
  for (int i = 0; i < 20000; i++) { uint32_t g = rnd(3) ? (filmNext + rnd(4)) % F : rnd(F); filmTo(pk.data(), g); wrong += memcmp(filmNow, &raw[g * FILM_BYTES], FILM_BYTES) != 0; }
  printf("film: %u frames, %zu bytes packed, %zu raw, wrong frames %ld\n", F, pk.size(), raw.size(), wrong); if (wrong || raw.size() != (size_t)F * FILM_BYTES) return 1;
  fclose(f); printf("film: %.2f A\n", top / 255.0 * 0.005);
}
