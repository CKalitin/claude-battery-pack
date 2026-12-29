// Runs the same pictures on a PC and writes raw frames (34 x 21 x RGB, 255 where the board has no LED is not marked).
#include <stdio.h>
#include <stdlib.h>
#include <string>
#include "src/anim.h"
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
  for (; !gameOver() && n < 240000 / TICK; n++) { gameTick(); gameDraw(); out(f, false, 0); }
  fclose(f); printf("Pac-Man: %.2f A, first game %d s\n", top / 255.0 * 0.005, n * TICK / 1000); top = 0;
  const char *bad = mazeCheck(); if (bad) { printf("MAZE: %s\n", bad); return 1; }
  long sec = 0, lv = 0, dead = 0, eat = 0; int lo = 1 << 30, hi = 0; const int G = 300;     // many games: how long, how good
  for (int g = 0; g < G; g++) { rs = 1000 + g * 77; gameNew(); int k = 0; while (!gameOver() && k < 600000 / TICK) { gameTick(); k++; }
    k = k * TICK / 1000; sec += k; if (k < lo) lo = k; if (k > hi) hi = k; lv += level; dead += gameOver(); eat += ghostsEaten; }
  printf("%d games: %d to %d s, mean %.0f s; levels cleared %.2f, ghosts eaten %.1f a game, ended by losing all lives %ld\n", G, lo, hi, (double)sec / G, (double)lv / G, (double)eat / G, dead);
  f = fopen((d + "/film.raw").c_str(), "wb"); for (int n = 3; n; n--) { digit(n); out(f, false, 0); }
  FILE *b = fopen(a[1], "rb"); static uint8_t q[FILM_BYTES]; while (fread(q, 1, sizeof q, b) == sizeof q) out(f, true, q);
  fclose(f); printf("film: %.2f A\n", top / 255.0 * 0.005);
}
