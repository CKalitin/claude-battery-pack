// Pictures for the LED board, no hardware in here: the ESP32 (main.cpp) and the preview on a PC (preview.cpp) use the same code.
// Screen: 21 wide, 34 high, x from the left, y from the top, board upright with its wire end up. Gaps in the board just aren't drawn.
#pragma once
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <stdio.h>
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

#include "pacman.h"
#include "games.h"
#include "alien.h"
#include "runner.h"
#include "firefly.h"
#include "nightshift.h"
#include "battle.h"
#include "sand.h"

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
