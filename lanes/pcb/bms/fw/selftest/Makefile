test_host: selftest.c shunt_proto.c st_log.c test_host.c selftest.h shunt_proto.h st_log.h
	gcc -std=c99 -Wall -Wextra -Werror -O1 -fsanitize=address,undefined -o $@ selftest.c shunt_proto.c st_log.c test_host.c
clean:
	rm -f test_host
