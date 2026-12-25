idf_component_register(SRCS "main.c" "hal_esp.c" "safe_off.c" "selftest.c" "shunt_proto.c" "st_log.c" "st_rate.c" "st_boot_aux.c" "st_button.c" "st_web.c" "log_nvs.c" "web.c" "pack_core.c" "pc_temp.c" "pc_live.c" "pc_hist.c" "pc_days.c" "hist_esp.c" "pc_soc.c" "bringup.c" "st_bringup.c" "st_bench.c" "st_ota.c" "pc_led.c" "st_cal.c" "cal_nvs.c" "pc_bal.c" "pc_res.c" "pc_ledger.c" "ledger_nvs.c" "keep_nvs.c" "pc_lock.c" "pc_hours.c" "pc_idle.c" "pc_last.c" "pc_webctl.c" "pc_ctl.c" INCLUDE_DIRS "." EMBED_TXTFILES "index.html")
target_compile_options(${COMPONENT_LIB} PRIVATE -Wall -Wextra -Werror -Wno-unused-parameter -Wno-missing-field-initializers)
# safe_off.c: outputs off before the IDF handles a panic, a task-watchdog timeout or esp_restart
foreach(f panicHandler xt_unhandled_exception esp_task_wdt_impl_timeout_triggered esp_restart)
    target_link_options(${COMPONENT_LIB} INTERFACE "-Wl,--wrap=${f}")
endforeach()
