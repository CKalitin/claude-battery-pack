CFLAGS = -std=c99 -O1 -g -Wall -Wextra -Werror -fsanitize=address,undefined -I../selftest
SRC = test_sim.c pack_sim.c ../selftest/selftest.c ../selftest/st_boot_aux.c
test_sim: $(SRC) pack_sim.h ../selftest/selftest.h
	$(CC) $(CFLAGS) -o $@ $(SRC) -lm
clean:
	rm -f test_sim
