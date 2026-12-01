/* Tesla shunt frames (protocol: CKalitin/tesla-model-s-2012-shunt-resistor firmware/src/shunt.c; SPI mode 0, MSB first, 500 kHz). */
#ifndef SHUNT_PROTO_H
#define SHUNT_PROTO_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#define SH_LEN 8
extern const uint8_t SH_WAKE[11], SH_INIT[7][SH_LEN], SH_READ[SH_LEN];
uint8_t sh_crc8(const uint8_t *p, size_t n);
bool sh_frame_ok(const uint8_t f[SH_LEN]);                                  /* CRC-8 poly 0x07 init 0 over the first 7 bytes */
bool sh_parse(const uint8_t rx[SH_LEN], int32_t *ma);                       /* false on bad CRC, all-0x00 or all-0xFF. Sign and scale: bench */
#endif
