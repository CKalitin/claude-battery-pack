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
  f = fopen((d + "/pac.raw").c_str(), "wb"); for (int n = 0; n < PAC_STEPS; n++) { pacFrame(n); out(f, false, 0); }
  fclose(f); printf("Pac-Man: %.2f A, %d steps\n", top / 255.0 * 0.005, PAC_STEPS); top = 0;
  f = fopen((d + "/film.raw").c_str(), "wb"); for (int n = 3; n; n--) { digit(n); out(f, false, 0); }
  FILE *b = fopen(a[1], "rb"); static uint8_t q[FILM_BYTES]; while (fread(q, 1, sizeof q, b) == sizeof q) out(f, true, q);
  fclose(f); printf("film: %.2f A\n", top / 255.0 * 0.005);
}
