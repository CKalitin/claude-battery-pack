#include <stdint.h>
#include <stddef.h>
typedef struct { int a; } usb_serial_jtag_driver_config_t;
#define USB_SERIAL_JTAG_DRIVER_CONFIG_DEFAULT() {0}
int usb_serial_jtag_driver_install(usb_serial_jtag_driver_config_t *c); int usb_serial_jtag_read_bytes(void *b, uint32_t n, uint32_t t); int usb_serial_jtag_write_bytes(const void *b, size_t n, uint32_t t);
