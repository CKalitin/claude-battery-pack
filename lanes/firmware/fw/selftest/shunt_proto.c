#include "shunt_proto.h"
#include <string.h>
const uint8_t SH_WAKE[11] = {0x7F, 0x7F, 0x21, 0xDE, 0, 0, 0, 0x80, 0, 0x80, 0};
const uint8_t SH_INIT[7][SH_LEN] = {{0x4F,0,0,0,0,0,0,0xBC}, {0x4E,0,0,0,0,0,0,0x63}, {0x4E,0,0,0,0,0,0,0x63}, {0x16,0,0,2,0,0,0,0x33}, {0x14,0,0,0xDC,5,0xC2,1,0x83}, {0x13,0,0,4,1,2,8,0x94}, {0x17,0,0,0,0,0,0,0xC0}};
const uint8_t SH_READ[SH_LEN] = {0x41,0,0,0,0,0,0,0x9A};
uint8_t sh_crc8(const uint8_t *p, size_t n) { uint8_t c = 0; while (n--) { c ^= *p++; for (int i = 0; i < 8; i++) c = (uint8_t)((c & 0x80) ? (c << 1) ^ 7 : c << 1); } return c; }
bool sh_frame_ok(const uint8_t f[SH_LEN]) { return sh_crc8(f, 7) == f[7]; }
bool sh_echo(sh_echo_t *e, const uint8_t rx[SH_LEN], uint32_t now_ms) {
    if (memcmp(rx, SH_READ, SH_LEN)) { e->on = false; return false; }
    if (!e->on) { e->on = true; e->t = now_ms; }
    return now_ms - e->t >= SH_STALE_MS;
}
bool sh_parse(const uint8_t rx[SH_LEN], int32_t *ma) {
    bool all0 = true, allf = true; for (int i = 0; i < SH_LEN; i++) { all0 &= rx[i] == 0; allf &= rx[i] == 0xFF; }
    if (all0 || allf || rx[0] != 0x41 || !sh_frame_ok(rx)) return false;       /* reply echoes the previous command, one frame late */                     /* all zero has a valid CRC: a dead or unplugged shunt must not read as 0 A */
    *ma = (int32_t)((uint32_t)rx[3] | (uint32_t)rx[4] << 8 | (uint32_t)rx[5] << 16 | (uint32_t)rx[6] << 24); return true;
}
