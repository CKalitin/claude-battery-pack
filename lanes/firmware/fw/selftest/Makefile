test_host: ../core/pc_temp.c ../core/pc_temp.h selftest.c shunt_proto.c st_log.c st_rate.c st_boot_aux.c st_button.c st_web.c test_host.c selftest.h shunt_proto.h st_log.h st_rate.h st_boot_aux.h st_button.h st_web.h
	gcc -std=c99 -Wall -Wextra -Werror -O1 -fsanitize=address,undefined -I../core -o $@ selftest.c ../core/pc_temp.c shunt_proto.c st_log.c st_rate.c st_boot_aux.c st_button.c st_web.c test_host.c -lm
clean:
	rm -f test_host test_bringup test_ota test_cal
test_bringup: st_bringup.c st_bringup.h test_bringup.c
	gcc -std=c99 -Wall -Wextra -Werror -O1 -fsanitize=address,undefined -o $@ st_bringup.c test_bringup.c
test_ota: st_ota.c st_ota.h test_ota.c
	gcc -std=c99 -Wall -Wextra -Werror -O1 -fsanitize=address,undefined -o $@ st_ota.c test_ota.c
test_cal: st_cal.c st_cal.h test_cal.c
	gcc -std=c99 -Wall -Wextra -Werror -O1 -fsanitize=address,undefined -o $@ st_cal.c test_cal.c
