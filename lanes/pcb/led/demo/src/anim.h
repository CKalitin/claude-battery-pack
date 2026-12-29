// Pictures for the LED board, no hardware in here: the ESP32 (main.cpp) and the preview on a PC (preview.cpp) use the same code.
// Screen: 21 wide, 34 high, x from the left, y from the top, board upright with its wire end up. Gaps in the board just aren't drawn.
#pragma once
#include <stdint.h>
#include <string.h>
#include <math.h>
#include "led_map.h"
struct C { uint8_t r, g, b; };
static const int W = 21, H = 34;
static C fb[H][W];
static inline void clr() { memset(fb, 0, sizeof fb); }
static inline void dot(int x, int y, C c) { if (x >= 0 && x < W && y >= 0 && y < H) fb[y][x] = c; }
static uint32_t rs = 1;
static inline uint32_t rnd(uint32_t n) { rs ^= rs << 13; rs ^= rs >> 17; rs ^= rs << 5; return rs % n; }

// ---- fire: heat rises from the bottom row, cools and drifts sideways. One step about every 45 ms.
static uint8_t heat[H + 2][W];
static float gust = 0;
static C fireColour(int h) {                           // black, red, orange, yellow, a little white
  float t = h / 255.0f;
  float r = t < 0.45f ? t / 0.45f : 1, g = t < 0.3f ? 0 : (t - 0.3f) / 0.7f, b = t < 0.85f ? 0 : (t - 0.85f) / 0.15f;
  return { (uint8_t)(52 * r * r), (uint8_t)(24 * g * g), (uint8_t)(5 * b) };
}
static void fireStep(uint32_t n) {
  gust = 0.93f * gust + 0.07f * ((int)rnd(201) - 100) / 28.0f;
  for (int x = 0; x < W; x++) {
    float e = 1 - fabsf(x - 10) / 15.0f;               // hotter in the middle
    float s = 0.72f + 0.28f * sinf(n * 0.21f + x * 0.8f) * sinf(n * 0.13f - x * 0.45f);
    int v = (int)(265 * e * s) + (int)rnd(90) - 20;
    for (int y = H; y < H + 2; y++) heat[y][x] = v < 0 ? 0 : v > 255 ? 255 : v;
  }
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
    int d = (int)rnd(3) - 1 + (gust > 0.35f ? -(int)rnd(2) : gust < -0.35f ? (int)rnd(2) : 0), X = x + d;
    X = X < 0 ? 0 : X >= W ? W - 1 : X;
    int l = X ? X - 1 : 0, r = X < W - 1 ? X + 1 : X;
    int v = (heat[y + 1][X] * 5 + heat[y + 1][l] + heat[y + 1][r] + heat[y + 2 < H + 2 ? y + 2 : y + 1][X]) / 8;
    v -= (int)rnd(11);
    heat[y][x] = v < 0 ? 0 : v;
  }
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) fb[y][x] = fireColour(heat[y][x]);
}

// ---- Pac-Man: one long track through three lanes. First the ghosts chase, then the power pellet, then Pac-Man hunts them back.
static const int LANE = 31, LY[3] = {4, 17, 29};
static const int PELLET = 2 * LANE + 5 + 16;
static bool place(int s, int &x, int &y, int &dir) {   // place on the track to screen; lane 2 runs right to left
  if (s < 0 || s >= 3 * LANE) return false;
  int n = s / LANE, u = s % LANE - 5;
  x = n == 1 ? W - 1 - u : u; y = LY[n]; dir = n == 1 ? -1 : 1; return true;
}
static void pac(int cx, int cy, int dir, int phase) {
  static const float open[4] = {0.05f, 0.55f, 1.0f, 0.55f};
  float m = open[phase & 3];
  for (int y = -4; y <= 4; y++) for (int x = -4; x <= 4; x++) {
    if (x * x + y * y > 18) continue;
    if (x * dir >= 0 && fabsf((float)y) < m * x * dir + (m > 0.5f && x * dir > 0 ? 0.3f : 0)) continue;
    dot(cx + x, cy + y, {34, 24, 0});
  }
}
static void ghost(int cx, int cy, int dir, C c, int phase, bool scared) {
  static const int half[9] = {1, 3, 3, 4, 4, 4, 4, 4, 4};
  for (int y = 0; y < 9; y++) for (int x = -4; x <= 4; x++) {
    if (abs(x) > half[y]) continue;
    if (y == 8 && ((x + 4 + (phase & 1)) % 3) == 2) continue;   // feet
    dot(cx + x, cy - 4 + y, c);
  }
  if (scared) {
    const C w = {26, 22, 16};
    dot(cx - 2, cy - 1, w); dot(cx + 2, cy - 1, w);
    for (int x = -3; x <= 3; x++) dot(cx + x, cy + 2 - (x & 1), w);
  } else for (int e = -1; e <= 1; e += 2) {
    int ex = cx + e * 2 + (dir > 0 ? 0 : -1);
    for (int y = -2; y <= 0; y++) for (int x = 0; x < 2; x++) dot(ex + x, cy + y, {24, 24, 24});
    dot(ex + (dir > 0 ? 1 : 0), cy - 1, {0, 0, 40});
  }
}
static const int PAC_STEPS = PELLET + 8 + 72 + 14;     // one round
static void pacFrame(int n) {                          // n = 0 to PAC_STEPS - 1, about 60 ms each
  static const C col[4] = {{36, 0, 0}, {34, 6, 14}, {0, 22, 24}, {34, 11, 0}};
  static const int gap[4] = {14, 25, 36, 47};
  clr();
  const bool hunt = n > PELLET + 8;                    // 8 steps' pause on the pellet
  const int h = hunt ? n - PELLET - 8 : 0, p = hunt ? PELLET - h : n < PELLET ? n : PELLET;
  int x, y, d;
  for (int s = 5; s < PELLET; s += 4) if (!hunt && s > p + 1 && place(s, x, y, d) && x >= 0 && x < W) dot(x, y, {22, 15, 10});
  if (n < PELLET && (n / 3) % 2 == 0 && place(PELLET, x, y, d))
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) dot(x + i, y + j, {30, 22, 14});
  for (int g = 3; g >= 0; g--) {
    int s = PELLET - gap[g] - h / 3;
    if (!hunt) s = p - gap[g];
    else if (p <= s + 3) continue;                     // eaten
    const bool scared = n >= PELLET;
    if (!place(s, x, y, d)) continue;
    const C blue = {0, 0, 44}, white = {24, 24, 30};
    ghost(x, y, hunt ? -d : d, scared ? (h > 45 && (n / 3) % 2 ? white : blue) : col[g], n / 2, scared);
  }
  if (place(p, x, y, d)) pac(x, y, hunt ? -d : d, n);
}

// ---- film: 4-bit grey, one half byte per LED in chain order. The board lies on its side, wire end left.
static const uint8_t GREY[16] = {0, 0, 1, 1, 2, 3, 4, 6, 7, 9, 11, 13, 15, 18, 21, 24};
static const int FILM_BYTES = (N + 1) / 2, FILM_FPS = 30;
static inline C film(const uint8_t *f, int i) { uint8_t v = GREY[i & 1 ? f[i / 2] >> 4 : f[i / 2] & 15]; return {v, v, v}; }
static void digit(int d) {                             // 3, 2, 1 before the film, same way up as the film
  static const uint16_t G[4] = {0, 0b010110010010111, 0b111001111100111, 0b111001111001111};
  clr();
  for (int r = 0; r < 5; r++) for (int c = 0; c < 3; c++) if (G[d] >> (14 - r * 3 - c) & 1)
    for (int a = 0; a < 3; a++) for (int b = 0; b < 3; b++) dot(W - 1 - (3 + r * 3 + a), 13 + c * 3 + b, {20, 20, 20});
}
