/* A GPIO block for test_safe_off.c: output latch, output enable, matrix select. Addresses as in the S3's soc/gpio_reg.h (offsets only). */
#include <stdbool.h>
#include <stdint.h>
#define IRAM_ATTR
#define ESP_OK 0
#define BIT(n) (1u << (n))
#define ESP_SYSTEM_INIT_FN(f, stage, cores, prio) int f(void); int f(void)
#define SIG_GPIO_OUT_IDX 256
enum { GPIO_OUT_W1TC_REG = 0x0C, GPIO_OUT1_W1TC_REG = 0x18, GPIO_ENABLE_W1TC_REG = 0x28, GPIO_ENABLE1_W1TC_REG = 0x34, GPIO_FUNC0_OUT_SEL_CFG_REG = 0x554 };
void reg_write(uint32_t a, uint32_t v);
#define REG_WRITE(a, v) reg_write((uint32_t)(a), (uint32_t)(v))
