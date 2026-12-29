// Plays starship.bin with src/cfilm.h and compares every frame with what was packed, in order and with random jumps.  check FILE.bin WORK/packed.raw
#include <stdio.h>
#include <vector>
#include <chrono>
#include "../src/led_map.h"
struct C { uint8_t r, g, b; };
#include "../src/cfilm.h"
static std::vector<uint8_t> file(const char *n) { FILE *f = fopen(n, "rb"); if (!f) exit(2); fseek(f, 0, SEEK_END); std::vector<uint8_t> q(ftell(f)); rewind(f); if (fread(q.data(), 1, q.size(), f) != q.size()) exit(2); fclose(f); return q; }
int main(int, char **a) { const auto b = file(a[1]), raw = file(a[2]); const uint32_t n = cfilmFrames(b.data()); C px[N]; long bad = 0, bad2 = 0; if (raw.size() != (size_t)n * N * 3) return printf("sizes differ\n"), 1;
  const auto t0 = std::chrono::steady_clock::now(); for (uint32_t i = 0; i < n; i++) bad += !cfilmTo(b.data(), i, px) || memcmp(px, &raw[(size_t)i * N * 3], N * 3); const double us = std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now() - t0).count() / n;
  srand(5); uint32_t f = 0; for (int k = 0; k < 20000; k++) { f = rand() % 3 ? (f + rand() % 5) % n : rand() % n; if (rand() % 500 == 0) cfilmEnd(); bad2 += !cfilmTo(b.data(), f, px) || memcmp(px, &raw[(size_t)f * N * 3], N * 3); }
  printf("%u frames: wrong in order %ld, wrong in 20000 jumps %ld; %.1f us a frame on this PC; past the end: %s\n", n, bad, bad2, us, cfilmTo(b.data(), n, px) ? "WRONG" : "refused"); cfilmEnd(); return bad || bad2; }
