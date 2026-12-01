test_host: selftest.c test_host.c selftest.h
	gcc -std=c99 -Wall -Wextra -Werror -O1 -fsanitize=address,undefined -o $@ selftest.c test_host.c
clean:
	rm -f test_host
