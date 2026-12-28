test_host: ../core/pc_temp.c ../core/pc_temp.h selftest.c shunt_proto.c st_log.c st_rate.c st_boot_aux.c st_button.c st_web.c test_host.c selftest.h shunt_proto.h st_log.h st_rate.h st_boot_aux.h st_button.h st_web.h
	gcc -std=c99 -Wall -Wextra -Werror -O1 -fsanitize=address,undefined -I../core -o $@ selftest.c ../core/pc_temp.c shunt_proto.c st_log.c st_rate.c st_boot_aux.c st_button.c st_web.c test_host.c -lm
clean:
	rm -f test_host test_bringup test_ota test_cal test_safe_off test_bringup_glue test_bench test_status
test_bringup: st_bringup.c st_bringup.h test_bringup.c
	gcc -std=c99 -Wall -Wextra -Werror -O1 -fsanitize=address,undefined -o $@ st_bringup.c test_bringup.c
test_bench: st_bench.c st_bench.h shunt_proto.c shunt_proto.h test_bench.c
	gcc -std=c99 -Wall -Wextra -Werror -O1 -fsanitize=address,undefined -o $@ st_bench.c shunt_proto.c test_bench.c
test_ota: st_ota.c st_ota.h test_ota.c
	gcc -std=c99 -Wall -Wextra -Werror -O1 -fsanitize=address,undefined -o $@ st_ota.c test_ota.c
test_cal: st_cal.c st_cal.h test_cal.c
	gcc -std=c99 -Wall -Wextra -Werror -O1 -fsanitize=address,undefined -o $@ st_cal.c test_cal.c
test_safe_off: test_safe_off.c safe_off_host.h ../esp/main/safe_off.c ../esp/main/pins.h
	gcc -std=c99 -Wall -Wextra -Werror -O1 -fsanitize=address,undefined -DSAFE_OFF_HOST -I. -I../esp/main -o $@ test_safe_off.c
test_bringup_glue: test_bringup_glue.c st_bringup.c st_bringup.h st_bench.c st_bench.h st_boot_aux.c st_boot_aux.h shunt_proto.c st_cal.c st_cal.h ../core/pc_temp.c ../core/pack_core.h ../esp/main/bringup.c $(wildcard stub_esp/*.h stub_esp/*/*.h)
	gcc -std=gnu11 -Wall -Wextra -Werror -Wno-missing-field-initializers -Wno-unused-parameter -O1 -fsanitize=address,undefined -Istub_esp -I. -I../core -I../esp/main -o $@ test_bringup_glue.c st_bringup.c st_bench.c st_boot_aux.c shunt_proto.c st_cal.c ../core/pc_temp.c -lm
test_status: test_status.c st_web.c st_web.h selftest.c selftest.h
	gcc -std=c99 -Wall -Wextra -Werror -O1 -fsanitize=address,undefined -I../core -o $@ test_status.c st_web.c selftest.c st_boot_aux.c ../core/pc_temp.c -lm
# every host test in one go: make check
check: test_host test_bringup test_ota test_cal test_safe_off test_bringup_glue test_bench test_status
	./test_host && ./test_bringup && ./test_ota && ./test_cal && ./test_safe_off && ./test_bringup_glue && ./test_bench && ./test_status
