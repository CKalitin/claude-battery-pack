// Colour film for the LED board, integer only. Use: cfilmTo(bin, f, px) fills px[N] (chain order) with frame f; it returns false if the file is damaged or memory is missing.
// Forward by a few frames costs just those frames; any other jump starts at the last full frame, at most 49 frames before. cfilmEnd() gives the 43 KB of working memory back.
// File, all numbers 32 bit, low byte first: "CFM1", frames, frames a second, frames a block, then the place of each block and the end of the last one, then the blocks.
// A block is one raw deflate stream: per frame all reds, all greens, all blues; the first frame as it is, the others as difference to the one before (mod 256).
#pragma once
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#if defined(ESP_PLATFORM) || defined(CFILM_TINFL)
#include "miniz.h"                                     // on the ESP32-C6 this code is in the ROM
struct CfilmZ { tinfl_decompressor d; };
static inline bool cfilmStart(CfilmZ *z) { tinfl_init(&z->d); return true; }
static inline int cfilmInflate(CfilmZ *z, const uint8_t *in, size_t *n, uint8_t *win, size_t at, size_t *out) { return tinfl_decompress(&z->d, in, n, win, win + at, out, TINFL_FLAG_HAS_MORE_INPUT) < 0 ? -1 : 0; }
static inline void cfilmStop(CfilmZ *) {}
#else
#include <zlib.h>                                      // on a PC
struct CfilmZ { z_stream s; bool on; };
static inline void cfilmStop(CfilmZ *z) { if (z->on) inflateEnd(&z->s); z->on = false; }
static inline bool cfilmStart(CfilmZ *z) { cfilmStop(z); memset(z, 0, sizeof *z); return z->on = inflateInit2(&z->s, -15) == Z_OK; }
static inline int cfilmInflate(CfilmZ *z, const uint8_t *in, size_t *n, uint8_t *win, size_t at, size_t *out) {
  z->s.next_in = (Bytef *)in; z->s.avail_in = *n; z->s.next_out = win + at; z->s.avail_out = *out; const int r = inflate(&z->s, Z_NO_FLUSH);
  *n -= z->s.avail_in; *out -= z->s.avail_out; return r == Z_OK || r == Z_STREAM_END || r == Z_BUF_ERROR ? 0 : -1;
}
#endif
static const int CFILM_FPS = 25;
static const uint32_t CFILM_WIN = 32768, CFILM_CHUNK = 96;   // deflate window; compressed bytes taken at a time, so no call does much more than its frame needs
struct Cfilm { CfilmZ z; uint8_t win[CFILM_WIN], now[N * 3]; const uint8_t *bin, *in, *end; uint32_t next, at, left; };
static Cfilm *cfilm = nullptr;
static inline uint32_t cfilm32(const uint8_t *p) { return p[0] | p[1] << 8 | p[2] << 16 | (uint32_t)p[3] << 24; }
static inline uint32_t cfilmFrames(const uint8_t *bin) { return memcmp(bin, "CFM1", 4) ? 0 : cfilm32(bin + 4); }
static inline void cfilmEnd() { if (cfilm) { cfilmStop(&cfilm->z); free(cfilm); cfilm = nullptr; } }
static bool cfilmTo(const uint8_t *bin, uint32_t f, C *px) {
  const uint32_t frames = cfilmFrames(bin), key = cfilm32(bin + 12); if (f >= frames) return false;
  if (!cfilm) { cfilm = (Cfilm *)calloc(1, sizeof(Cfilm)); if (!cfilm) return false; }
  Cfilm &c = *cfilm;
  if (c.bin != bin || f + 1 < c.next || (f + 1 > c.next && f / key != (c.next ? c.next - 1 : 0) / key) || !c.next) { c.next = f / key * key; c.bin = nullptr; }   // bin is set again below: marks a clean start
  while (c.next <= f || !c.bin) {
    if (c.next % key == 0) {                           // a new block
      const uint8_t *t = bin + 16 + 4 * (c.next / key); c.in = bin + cfilm32(t); c.end = bin + cfilm32(t + 4); c.at = c.left = 0; memset(c.now, 0, sizeof c.now);
      if (!cfilmStart(&c.z)) return false;
    }
    c.bin = bin;
    for (uint32_t i = 0; i < sizeof c.now;) {
      if (!c.left) {
        if (c.at == CFILM_WIN) c.at = 0;
        size_t n = c.end - c.in < (int)CFILM_CHUNK ? c.end - c.in : CFILM_CHUNK, out = CFILM_WIN - c.at;
        if (cfilmInflate(&c.z, c.in, &n, c.win, c.at, &out) < 0 || (!n && !out)) { c.bin = nullptr; c.next = 0; return false; }
        c.in += n; c.at += out; c.left = out; continue;
      }
      uint32_t k = sizeof c.now - i; if (k > c.left) k = c.left;
      const uint8_t *p = c.win + c.at - c.left; c.left -= k; while (k--) c.now[i++] += *p++;
    }
    c.next++;
  }
  for (int i = 0; i < N; i++) px[i] = {c.now[i], c.now[N + i], c.now[2 * N + i]};
  return true;
}
