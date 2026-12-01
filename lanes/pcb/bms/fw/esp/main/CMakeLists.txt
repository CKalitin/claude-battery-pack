idf_component_register(SRCS "main.c" "hal_esp.c" "selftest.c" "shunt_proto.c" "st_log.c" "st_rate.c" "st_boot_aux.c" "log_nvs.c" INCLUDE_DIRS ".")
target_compile_options(${COMPONENT_LIB} PRIVATE -Wall -Wextra -Werror -Wno-unused-parameter -Wno-missing-field-initializers)
