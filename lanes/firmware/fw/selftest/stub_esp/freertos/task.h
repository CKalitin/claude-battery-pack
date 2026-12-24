#include <stddef.h>
void vTaskDelay(int t); int xTaskCreatePinnedToCore(void (*f)(void *), const char *name, uint32_t stack, void *arg, int prio, void *h, int cpu);
