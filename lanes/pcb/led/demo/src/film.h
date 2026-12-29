// Film packing: each frame is XORed with the one before, then runs of zero bytes are shortened. A full frame every KEY frames allows jumps.
// File: frame count, then the place of each full frame (both 32 bit), then the frames.
// Code byte c: below 128 = c + 1 bytes follow as they are; from 128 = c - 127 zero bytes.
#pragma once
static const uint32_t KEY = 150;
static uint8_t filmNow[FILM_BYTES];
static const uint8_t *filmPos; static uint32_t filmNext = 0xFFFFFFFF;
static uint32_t u32(const uint8_t *p) { uint32_t v; memcpy(&v, p, 4); return v; }
static uint32_t filmFrames(const uint8_t *film) { return u32(film); }
static void filmTo(const uint8_t *film, uint32_t f) {  // leaves frame f in filmNow
  if (filmNext != 0xFFFFFFFF && f + 1 == filmNext) return;
  if (filmNext > f || f / KEY > filmNext / KEY) { filmNext = f / KEY * KEY; filmPos = film + u32(film + 4 + 4 * (f / KEY)); }
  for (; filmNext <= f; filmNext++) {
    if (filmNext % KEY == 0) memset(filmNow, 0, sizeof filmNow);
    for (int i = 0; i < FILM_BYTES;) {
      const uint8_t c = *filmPos++;
      if (c < 128) { for (int n = c + 1; n && i < FILM_BYTES; n--) filmNow[i++] ^= *filmPos++; }
      else i += c - 127;
    }
  }
}
