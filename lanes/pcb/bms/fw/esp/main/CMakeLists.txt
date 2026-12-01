idf_component_register(SRCS "main.c" "hal_esp.c" "selftest.c" "shunt_proto.c" INCLUDE_DIRS ".")
target_compile_options(${COMPONENT_LIB} PRIVATE -Wall -Wextra -Werror -Wno-unused-parameter -Wno-missing-field-initializers)
