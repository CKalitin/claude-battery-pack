#include <stddef.h>
#include <stdint.h>
typedef uint32_t TickType_t; TickType_t xTaskGetTickCount(void);
void vTaskDelay(int t); int xTaskCreatePinnedToCore(void (*f)(void *), const char *name, uint32_t stack, void *arg, int prio, void *h, int cpu);
