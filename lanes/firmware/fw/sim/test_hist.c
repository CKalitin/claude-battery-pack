#include <stdio.h>
#include <string.h>
#include "../core/pc_hist.h"
static char out[200000]; static size_t olen;
static void emit(void *c, const char *s, size_t n) { (void)c; memcpy(out + olen, s, n); olen += n; out[olen] = 0; }
static pc_hist_t h;
int main(void) {
    pc_hist_init(&h);
    for (uint32_t t = 0; t < 30 * 3600; t++) pc_hist_add(&h, t, 13200 + (int)(t % 600), t < 20 ? -12400 : 18000, 3290, 3310, t % 7 ? 241 : PC_HIST_NONE);
    pc_hist_json(&h, 30 * 3600, 600, emit, NULL); puts(out); olen = 0;
    pc_hist_json(&h, 30 * 3600, 86400, emit, NULL); puts(out); olen = 0;
    pc_hist_init(&h); pc_hist_json(&h, 5, 600, emit, NULL); puts(out); olen = 0;
    pc_hist_init(&h); for (uint32_t t = 0; t < 25; t++) pc_hist_add(&h, t, 13000, t < 10 ? -12400 : 0, 3250, 3260, PC_HIST_NONE);
    pc_hist_json(&h, 25, 600, emit, NULL); puts(out);
    return 0;
}
