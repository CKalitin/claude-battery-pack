CFLAGS = -std=c99 -O1 -g -Wall -Wextra -Werror -fsanitize=address,undefined -I../selftest -I../core
SRC = test_sim.c pack_sim.c ../selftest/selftest.c ../selftest/st_boot_aux.c ../core/pc_temp.c
test_sim: $(SRC) pack_sim.h ../selftest/selftest.h
	$(CC) $(CFLAGS) -o $@ $(SRC) -lm
clean:
	rm -f demo_limits test_sim test_core test_temp test_live test_hist test_soc fuzz_core test_bal test_res test_ledger test_idle test_webctl test_ctl test_last test_weldwait test_lock
test_temp: test_temp.c ../core/pc_temp.c ../core/pc_temp.h ../core/pack_core.h
	$(CC) $(CFLAGS) -o $@ test_temp.c ../core/pc_temp.c -lm
CORE = test_core.c pack_sim.c ../core/pack_core.c ../selftest/selftest.c ../selftest/st_boot_aux.c ../selftest/st_cal.c ../core/pc_temp.c
test_core: $(CORE) pack_sim.h ../core/pack_core.h ../selftest/selftest.h ../selftest/st_cal.h
	$(CC) $(CFLAGS) -o $@ $(CORE) -lm
test_live: test_live.c ../core/pc_live.c ../core/pc_live.h ../core/pack_core.c ../core/pack_core.h ../core/pc_soc.c ../core/pc_res.c ../core/pc_res.h ../core/pc_ledger.h
	$(CC) $(CFLAGS) -o $@ test_live.c ../core/pc_live.c ../core/pc_lock.c ../core/pc_soc.c ../core/pc_res.c ../core/pack_core.c ../selftest/selftest.c ../selftest/st_boot_aux.c ../core/pc_temp.c -lm
test_hist: test_hist.c ../core/pc_hist.c ../core/pc_hist.h
	$(CC) $(CFLAGS) -o $@ test_hist.c ../core/pc_hist.c -lm
test_days: test_days.c ../core/pc_days.c ../core/pc_days.h ../core/pc_hist.c ../core/pc_hist.h
	$(CC) $(CFLAGS) -o $@ test_days.c ../core/pc_days.c ../core/pc_hist.c -lm
check: check-days
check-days: test_days
	./test_days
test_soc: test_soc.c ../core/pc_soc.c ../core/pc_soc.h
	$(CC) $(CFLAGS) -o $@ test_soc.c ../core/pc_soc.c
fuzz_core: fuzz_core.c ../core/pack_core.c ../core/pack_core.h ../selftest/selftest.h
	$(CC) $(CFLAGS) -o $@ fuzz_core.c ../core/pack_core.c ../selftest/selftest.c ../selftest/st_boot_aux.c ../core/pc_temp.c -lm
# every host test in one go: make check
check: test_sim test_core test_temp test_live test_hist test_soc fuzz_core test_bal test_res test_ledger test_webctl test_ctl
	./test_sim && ./test_core && ./test_core day && ./test_temp && python3 test_live.py && python3 test_hist.py && ./test_soc && ./fuzz_core 1000 && python3 check_glue.py && ./test_bal && ./test_res && ./test_ledger && ./test_webctl && ./test_ctl
test_led: test_led.c ../core/pc_led.c ../core/pc_led.h ../core/led_map.h
	gcc -std=c99 -Wall -Wextra -Werror -O1 -fsanitize=address,undefined -fno-sanitize-recover=all -o $@ test_led.c ../core/pc_led.c
check: check-led
check-led: test_led
	./test_led && python3 test_led_map.py && python3 ../tools/gen_led_map.py --check
test_bal: test_bal.c ../core/pc_bal.c ../core/pc_bal.h
	$(CC) $(CFLAGS) -o $@ test_bal.c ../core/pc_bal.c
test_res: test_res.c ../core/pc_res.c ../core/pc_res.h
	$(CC) $(CFLAGS) -o $@ test_res.c ../core/pc_res.c
test_ledger: test_ledger.c ../core/pc_ledger.c ../core/pc_ledger.h
	$(CC) $(CFLAGS) -o $@ test_ledger.c ../core/pc_ledger.c
test_idle: test_idle.c ../core/pc_idle.c ../core/pc_idle.h
	$(CC) $(CFLAGS) -o $@ test_idle.c ../core/pc_idle.c
test_last: test_last.c ../core/pc_last.c ../core/pc_last.h ../selftest/st_log.c ../selftest/st_log.h
	$(CC) $(CFLAGS) -o $@ test_last.c ../core/pc_last.c ../selftest/st_log.c ../selftest/st_button.c ../selftest/st_web.c ../selftest/selftest.c ../selftest/st_boot_aux.c ../core/pc_temp.c -lm
check: check-last
check-last: test_last
	./test_last
WEBCTL = ../core/pc_ctl.c ../core/pc_lock.c ../selftest/st_web.c ../core/pc_webctl.c ../core/pack_core.c ../selftest/selftest.c ../selftest/st_boot_aux.c ../core/pc_temp.c
test_webctl: test_webctl.c $(WEBCTL) ../selftest/st_button.c ../core/pc_webctl.h ../core/pc_ctl.h ../core/pack_core.h ../selftest/st_button.h
	$(CC) $(CFLAGS) -o $@ test_webctl.c $(WEBCTL) ../selftest/st_button.c -lm
test_ctl: test_ctl.c $(WEBCTL) ../selftest/st_ota.c ../selftest/st_ota.h ../core/pc_webctl.h ../core/pc_ctl.h ../core/pack_core.h ../selftest/st_button.h
	$(CC) $(CFLAGS) -o $@ test_ctl.c $(WEBCTL) ../selftest/st_ota.c -lm
test_weldwait: test_weldwait.c ../core/pc_idle.c ../core/pc_idle.h ../core/pc_live.c ../core/pc_live.h ../core/pack_core.c ../core/pack_core.h ../selftest/selftest.h
	$(CC) $(CFLAGS) -o $@ test_weldwait.c ../core/pc_idle.c ../core/pc_live.c ../core/pc_lock.c ../core/pc_soc.c ../core/pc_res.c ../core/pack_core.c ../selftest/selftest.c ../selftest/st_boot_aux.c ../core/pc_temp.c -lm
check: check-idle
check-idle: test_idle test_weldwait
	./test_idle && ./test_weldwait
demo: demo_limits.c test_core.c   # not in `check`: open questions for the owner (safety hunt L3, X1)
	gcc -std=c99 -O1 -w -I../selftest -I../core -o demo_limits demo_limits.c $(filter-out test_core.c,$(CORE)) -lm && ./demo_limits
test_lock: test_lock.c ../core/pc_hours.c ../core/pc_hours.h ../core/pc_lock.c ../core/pc_lock.h ../core/pack_core.h
	$(CC) $(CFLAGS) -o $@ test_lock.c ../core/pc_hours.c ../core/pc_lock.c
check: check-lock
check-lock: test_lock
	./test_lock
