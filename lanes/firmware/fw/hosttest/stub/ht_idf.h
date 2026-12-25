/* The ESP-IDF 5.5 calls the firmware uses, declared for the PC. Names, fields and error codes as in the IDF; behaviour in ../model.c.
   One file on purpose: the small headers beside it (driver/gpio.h, ...) only include this one. */
#ifndef HT_IDF_H
#define HT_IDF_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/types.h>
#include <sys/time.h>
#include <time.h>
#ifndef HT_MODEL_C
#include "sdkconfig.h"
#else
#define CONFIG_FREERTOS_HZ 100
#endif
/* esp_attr.h */
#define IRAM_ATTR
#define DRAM_ATTR
#define RTC_NOINIT_ATTR __attribute__((section("ht_noinit")))      /* survives a reset that keeps the power on; model.c saves and restores it */
#define __NOINIT_ATTR   __attribute__((section("ht_noinit")))
#define BIT(n) (1u << (n))
/* esp_err.h */
typedef int esp_err_t;
#define ESP_OK 0
#define ESP_FAIL (-1)
#define ESP_ERR_NO_MEM 0x101
#define ESP_ERR_INVALID_ARG 0x102
#define ESP_ERR_INVALID_STATE 0x103
#define ESP_ERR_INVALID_SIZE 0x104
#define ESP_ERR_NOT_FOUND 0x105
#define ESP_ERR_TIMEOUT 0x107
#define ESP_ERR_NVS_BASE 0x1100
#define ESP_ERR_NVS_NOT_FOUND (ESP_ERR_NVS_BASE + 2)
#define ESP_ERR_NVS_NO_FREE_PAGES (ESP_ERR_NVS_BASE + 13)
#define ESP_ERR_NVS_INVALID_LENGTH (ESP_ERR_NVS_BASE + 12)
#define ESP_ERR_NVS_NEW_VERSION_FOUND (ESP_ERR_NVS_BASE + 16)
#define ESP_ERR_OTA_VALIDATE_FAILED 0x1503
const char *esp_err_to_name(esp_err_t e);
void ht_abort(const char *what) __attribute__((noreturn));
#ifndef HT_MODEL_C
#define abort() ht_abort("abort")
#endif
#define ESP_ERROR_CHECK(x) do { if ((x) != ESP_OK) ht_abort("ESP_ERROR_CHECK " #x); } while (0)
/* FreeRTOS: 100 Hz tick, as sdkconfig.defaults leaves it */
#define configTICK_RATE_HZ CONFIG_FREERTOS_HZ
typedef uint32_t TickType_t; typedef int BaseType_t; typedef unsigned UBaseType_t; typedef void *TaskHandle_t; typedef struct ht_mutex *SemaphoreHandle_t; typedef void (*TaskFunction_t)(void *);
#define pdMS_TO_TICKS(ms) ((TickType_t)(((uint64_t)(ms) * configTICK_RATE_HZ) / 1000u))
#define portMAX_DELAY 0xffffffffu
#define pdTRUE 1
#define pdFALSE 0
#define pdPASS 1
void vTaskDelay(TickType_t t); void vTaskPrioritySet(TaskHandle_t t, UBaseType_t p); TaskHandle_t xTaskGetCurrentTaskHandle(void); TickType_t xTaskGetTickCount(void);
BaseType_t xTaskCreatePinnedToCore(TaskFunction_t f, const char *n, uint32_t stack, void *arg, UBaseType_t prio, TaskHandle_t *h, BaseType_t core);
SemaphoreHandle_t xSemaphoreCreateMutex(void); BaseType_t xSemaphoreTake(SemaphoreHandle_t m, TickType_t t); BaseType_t xSemaphoreGive(SemaphoreHandle_t m);
typedef int portMUX_TYPE;
#define portMUX_INITIALIZER_UNLOCKED 0
void ht_critical(int in);
#define portENTER_CRITICAL(m) ((void)(m), ht_critical(1))
#define portEXIT_CRITICAL(m) ((void)(m), ht_critical(0))
#define XCHAL_NUM_INTLEVELS 6
#define XTOS_SET_INTLEVEL(l) ht_critical(2)
/* timers, clock, reset */
typedef void (*esp_timer_cb_t)(void *); typedef struct ht_timer *esp_timer_handle_t;
typedef struct { esp_timer_cb_t callback; void *arg; int dispatch_method; const char *name; bool skip_unhandled_events; } esp_timer_create_args_t;
int64_t esp_timer_get_time(void); uint64_t esp_rtc_get_time_us(void); esp_err_t esp_timer_create(const esp_timer_create_args_t *a, esp_timer_handle_t *h);
esp_err_t esp_timer_start_once(esp_timer_handle_t h, uint64_t us); esp_err_t esp_timer_start_periodic(esp_timer_handle_t h, uint64_t us); esp_err_t esp_timer_delete(esp_timer_handle_t h); esp_err_t esp_timer_stop(esp_timer_handle_t h); bool esp_timer_is_active(esp_timer_handle_t h);
void esp_rom_delay_us(uint32_t us); uint32_t esp_random(void);
typedef enum { ESP_RST_UNKNOWN, ESP_RST_POWERON, ESP_RST_EXT, ESP_RST_SW, ESP_RST_PANIC, ESP_RST_INT_WDT, ESP_RST_TASK_WDT, ESP_RST_WDT, ESP_RST_DEEPSLEEP, ESP_RST_BROWNOUT, ESP_RST_SDIO, ESP_RST_USB, ESP_RST_JTAG } esp_reset_reason_t;
esp_reset_reason_t esp_reset_reason(void); void esp_restart(void) __attribute__((noreturn));
esp_err_t esp_task_wdt_add(TaskHandle_t t); esp_err_t esp_task_wdt_delete(TaskHandle_t t); esp_err_t esp_task_wdt_reset(void);
#define ESP_SYSTEM_INIT_FN(f, stage, cores, prio) esp_err_t ht_init_##f(void); esp_err_t ht_init_##f(void)   /* the model runs ht_init_* before app_main at every start */
/* registers used by safe_off.c */
#define SIG_GPIO_OUT_IDX 256
enum { GPIO_OUT_W1TC_REG = 0x0C, GPIO_OUT1_W1TC_REG = 0x18, GPIO_ENABLE_W1TC_REG = 0x28, GPIO_ENABLE1_W1TC_REG = 0x34, GPIO_FUNC0_OUT_SEL_CFG_REG = 0x554 };
void ht_reg_write(uint32_t a, uint32_t v);
#define REG_WRITE(a, v) ht_reg_write((uint32_t)(a), (uint32_t)(v))
/* GPIO */
typedef int gpio_num_t; typedef enum { GPIO_MODE_DISABLE = 0, GPIO_MODE_INPUT = 1, GPIO_MODE_OUTPUT = 2, GPIO_MODE_INPUT_OUTPUT = 3 } gpio_mode_t;
typedef enum { GPIO_PULLUP_DISABLE, GPIO_PULLUP_ENABLE } gpio_pullup_t; typedef enum { GPIO_PULLDOWN_DISABLE, GPIO_PULLDOWN_ENABLE } gpio_pulldown_t;
typedef enum { GPIO_INTR_DISABLE, GPIO_INTR_POSEDGE, GPIO_INTR_NEGEDGE, GPIO_INTR_ANYEDGE, GPIO_INTR_LOW_LEVEL, GPIO_INTR_HIGH_LEVEL } gpio_int_type_t;
typedef struct { uint64_t pin_bit_mask; gpio_mode_t mode; gpio_pullup_t pull_up_en; gpio_pulldown_t pull_down_en; gpio_int_type_t intr_type; } gpio_config_t; typedef void (*gpio_isr_t)(void *);
esp_err_t gpio_config(const gpio_config_t *c); esp_err_t gpio_set_level(gpio_num_t p, uint32_t v); int gpio_get_level(gpio_num_t p); esp_err_t gpio_set_direction(gpio_num_t p, gpio_mode_t m); esp_err_t gpio_reset_pin(gpio_num_t p);
esp_err_t gpio_set_intr_type(gpio_num_t p, gpio_int_type_t t); esp_err_t gpio_install_isr_service(int flags); esp_err_t gpio_isr_handler_add(gpio_num_t p, gpio_isr_t f, void *arg); esp_err_t gpio_set_pull_mode(gpio_num_t p, int m);
esp_err_t gpio_pullup_en(gpio_num_t p); esp_err_t gpio_intr_enable(gpio_num_t p); esp_err_t gpio_intr_disable(gpio_num_t p);
/* SPI master */
typedef struct ht_spi *spi_device_handle_t; typedef enum { SPI1_HOST, SPI2_HOST, SPI3_HOST } spi_host_device_t;
#define SPI_DMA_CH_AUTO 3
typedef struct { int mosi_io_num, miso_io_num, sclk_io_num, quadwp_io_num, quadhd_io_num, max_transfer_sz; } spi_bus_config_t;
typedef struct { uint8_t mode; int clock_speed_hz; int spics_io_num; uint32_t flags; int queue_size; uint16_t cs_ena_pretrans; uint8_t cs_ena_posttrans; } spi_device_interface_config_t;
typedef struct { uint32_t flags; size_t length, rxlength; const void *tx_buffer; void *rx_buffer; } spi_transaction_t;
esp_err_t spi_bus_initialize(spi_host_device_t h, const spi_bus_config_t *b, int dma); esp_err_t spi_bus_add_device(spi_host_device_t h, const spi_device_interface_config_t *d, spi_device_handle_t *o); esp_err_t spi_device_polling_transmit(spi_device_handle_t d, spi_transaction_t *t);
/* RMT transmitter */
typedef struct ht_rmt *rmt_channel_handle_t; typedef struct ht_enc *rmt_encoder_handle_t; typedef union { struct { uint16_t duration0 : 15, level0 : 1, duration1 : 15, level1 : 1; }; uint32_t val; } rmt_symbol_word_t;
typedef struct { gpio_num_t gpio_num; int clk_src; uint32_t resolution_hz; size_t mem_block_symbols, trans_queue_depth; int intr_priority; struct { uint32_t invert_out : 1, with_dma : 1, io_loop_back : 1, io_od_mode : 1; } flags; } rmt_tx_channel_config_t;
#define RMT_CLK_SRC_DEFAULT 4
typedef struct { int loop_count; struct { uint32_t eot_level : 1, queue_nonblocking : 1; } flags; } rmt_transmit_config_t; typedef struct { int unused; } rmt_copy_encoder_config_t; typedef struct { rmt_symbol_word_t bit0, bit1; struct { uint32_t msb_first : 1; } flags; } rmt_bytes_encoder_config_t;
esp_err_t rmt_new_tx_channel(const rmt_tx_channel_config_t *c, rmt_channel_handle_t *o); esp_err_t rmt_del_channel(rmt_channel_handle_t h); esp_err_t rmt_enable(rmt_channel_handle_t h); esp_err_t rmt_disable(rmt_channel_handle_t h);
esp_err_t rmt_transmit(rmt_channel_handle_t h, rmt_encoder_handle_t e, const void *p, size_t n, const rmt_transmit_config_t *t); esp_err_t rmt_tx_wait_all_done(rmt_channel_handle_t h, int ms);
esp_err_t rmt_new_copy_encoder(const rmt_copy_encoder_config_t *c, rmt_encoder_handle_t *o); esp_err_t rmt_new_bytes_encoder(const rmt_bytes_encoder_config_t *c, rmt_encoder_handle_t *o); esp_err_t rmt_del_encoder(rmt_encoder_handle_t e);
/* ADC */
typedef struct ht_adc *adc_oneshot_unit_handle_t; typedef struct ht_cali *adc_cali_handle_t; typedef int adc_channel_t; typedef enum { ADC_UNIT_1, ADC_UNIT_2 } adc_unit_t; typedef enum { ADC_ATTEN_DB_0, ADC_ATTEN_DB_2_5, ADC_ATTEN_DB_6, ADC_ATTEN_DB_12 } adc_atten_t; typedef enum { ADC_BITWIDTH_DEFAULT = 0, ADC_BITWIDTH_12 = 12 } adc_bitwidth_t;
typedef struct { adc_unit_t unit_id; int clk_src, ulp_mode; } adc_oneshot_unit_init_cfg_t; typedef struct { adc_atten_t atten; adc_bitwidth_t bitwidth; } adc_oneshot_chan_cfg_t; typedef struct { adc_unit_t unit_id; adc_channel_t chan; adc_atten_t atten; adc_bitwidth_t bitwidth; } adc_cali_curve_fitting_config_t;
esp_err_t adc_oneshot_new_unit(const adc_oneshot_unit_init_cfg_t *c, adc_oneshot_unit_handle_t *o); esp_err_t adc_oneshot_config_channel(adc_oneshot_unit_handle_t u, adc_channel_t ch, const adc_oneshot_chan_cfg_t *c); esp_err_t adc_oneshot_read(adc_oneshot_unit_handle_t u, adc_channel_t ch, int *raw);
esp_err_t adc_cali_create_scheme_curve_fitting(const adc_cali_curve_fitting_config_t *c, adc_cali_handle_t *o); esp_err_t adc_cali_raw_to_voltage(adc_cali_handle_t h, int raw, int *mv);
/* NVS and flash partitions */
typedef uint32_t nvs_handle_t; typedef enum { NVS_READONLY, NVS_READWRITE } nvs_open_mode_t; esp_err_t nvs_flash_init(void); esp_err_t nvs_open(const char *ns, nvs_open_mode_t m, nvs_handle_t *h); void nvs_close(nvs_handle_t h);
esp_err_t nvs_get_blob(nvs_handle_t h, const char *k, void *o, size_t *n); esp_err_t nvs_set_blob(nvs_handle_t h, const char *k, const void *v, size_t n); esp_err_t nvs_commit(nvs_handle_t h);
typedef struct { int type, subtype; uint32_t address, size, erase_size; char label[17]; bool encrypted; } esp_partition_t; typedef uint32_t esp_partition_mmap_handle_t;
#define ESP_PARTITION_TYPE_DATA 1
#define ESP_PARTITION_MMAP_DATA 0
const esp_partition_t *esp_partition_find_first(int type, int sub, const char *label); esp_err_t esp_partition_mmap(const esp_partition_t *p, size_t off, size_t n, int mem, const void **o, esp_partition_mmap_handle_t *h);
esp_err_t esp_partition_erase_range(const esp_partition_t *p, size_t off, size_t n); esp_err_t esp_partition_write(const esp_partition_t *p, size_t off, const void *s, size_t n);
/* OTA */
typedef uint32_t esp_ota_handle_t; typedef enum { ESP_OTA_IMG_NEW = 0, ESP_OTA_IMG_PENDING_VERIFY = 1, ESP_OTA_IMG_VALID = 2, ESP_OTA_IMG_INVALID = 3, ESP_OTA_IMG_ABORTED = 4, ESP_OTA_IMG_UNDEFINED = -1 } esp_ota_img_states_t;
const esp_partition_t *esp_ota_get_running_partition(void); const esp_partition_t *esp_ota_get_next_update_partition(const esp_partition_t *f); esp_err_t esp_ota_get_state_partition(const esp_partition_t *p, esp_ota_img_states_t *s);
esp_err_t esp_ota_begin(const esp_partition_t *p, size_t n, esp_ota_handle_t *h); esp_err_t esp_ota_write(esp_ota_handle_t h, const void *d, size_t n); esp_err_t esp_ota_end(esp_ota_handle_t h); esp_err_t esp_ota_abort(esp_ota_handle_t h);
esp_err_t esp_ota_set_boot_partition(const esp_partition_t *p); esp_err_t esp_ota_mark_app_valid_cancel_rollback(void); esp_err_t esp_ota_mark_app_invalid_rollback_and_reboot(void);
/* Wi-Fi and HTTP server */
esp_err_t esp_netif_init(void); esp_err_t esp_event_loop_create_default(void); void *esp_netif_create_default_wifi_ap(void);
typedef struct { int nvs_enable; } wifi_init_config_t;
#define WIFI_INIT_CONFIG_DEFAULT() {.nvs_enable = 1}
typedef enum { WIFI_AUTH_OPEN = 0, WIFI_AUTH_WPA2_PSK = 3 } wifi_auth_mode_t; enum { WIFI_MODE_AP = 2, WIFI_IF_AP = 1 };
typedef union { struct { uint8_t ssid[32], password[64], ssid_len, channel; wifi_auth_mode_t authmode; uint8_t max_connection; } ap; } wifi_config_t;
esp_err_t esp_wifi_init(const wifi_init_config_t *c); esp_err_t esp_wifi_set_mode(int m); esp_err_t esp_wifi_set_config(int i, wifi_config_t *c); esp_err_t esp_wifi_start(void);
typedef void *httpd_handle_t; typedef enum { HTTP_DELETE = 0, HTTP_GET = 1, HTTP_POST = 3 } httpd_method_t;
typedef struct httpd_req { httpd_handle_t handle; int method; char uri[128]; size_t content_len; void *aux, *user_ctx, *sess_ctx; } httpd_req_t;
typedef struct { const char *uri; httpd_method_t method; esp_err_t (*handler)(httpd_req_t *r); void *user_ctx; } httpd_uri_t; typedef struct { unsigned task_priority; size_t stack_size; int core_id; uint16_t max_uri_handlers; } httpd_config_t;
#define HTTPD_DEFAULT_CONFIG() {.task_priority = 5, .stack_size = 4096, .core_id = 0x7fffffff, .max_uri_handlers = 8}
#define HTTPD_SOCK_ERR_FAIL (-1)
#define HTTPD_SOCK_ERR_TIMEOUT (-3)
esp_err_t httpd_start(httpd_handle_t *h, const httpd_config_t *c); esp_err_t httpd_register_uri_handler(httpd_handle_t h, const httpd_uri_t *u); int httpd_req_to_sockfd(httpd_req_t *q); int httpd_req_recv(httpd_req_t *q, char *b, size_t n);
esp_err_t httpd_resp_set_type(httpd_req_t *q, const char *t); esp_err_t httpd_resp_set_hdr(httpd_req_t *q, const char *k, const char *v); esp_err_t httpd_resp_set_status(httpd_req_t *q, const char *s); esp_err_t httpd_resp_send(httpd_req_t *q, const char *b, ssize_t n);
static inline esp_err_t httpd_resp_sendstr(httpd_req_t *q, const char *s) { return httpd_resp_send(q, s, (ssize_t)strlen(s)); }
esp_err_t httpd_resp_send_chunk(httpd_req_t *q, const char *b, ssize_t n); size_t httpd_req_get_hdr_value_len(httpd_req_t *q, const char *k); esp_err_t httpd_req_get_hdr_value_str(httpd_req_t *q, const char *k, char *v, size_t n);
esp_err_t httpd_req_get_url_query_str(httpd_req_t *q, char *b, size_t n); esp_err_t httpd_query_key_value(const char *qs, const char *k, char *v, size_t n);
#define SOL_SOCKET 0xfff
#define SO_RCVTIMEO 0x1006
int ht_setsockopt(int s, int lvl, int opt, const void *v, unsigned n);
#define setsockopt ht_setsockopt
/* clock: the chip's own, not the PC's */
time_t ht_time(time_t *t); int ht_settimeofday(const struct timeval *tv, const void *tz);
#define time ht_time
#define settimeofday ht_settimeofday
/* console */
typedef struct { uint32_t tx_buffer_size, rx_buffer_size; } usb_serial_jtag_driver_config_t;
#define USB_SERIAL_JTAG_DRIVER_CONFIG_DEFAULT() {256, 256}
esp_err_t usb_serial_jtag_driver_install(usb_serial_jtag_driver_config_t *c); int usb_serial_jtag_read_bytes(void *b, uint32_t n, TickType_t t); int usb_serial_jtag_write_bytes(const void *b, size_t n, TickType_t t);
#endif
