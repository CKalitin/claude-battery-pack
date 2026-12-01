test_host: selftest.c shunt_proto.c test_host.c selftest.h shunt_proto.h
	gcc -std=c99 -Wall -Wextra -Werror -O1 -fsanitize=address,undefined -o $@ selftest.c shunt_proto.c test_host.c
clean:
	rm -f test_host
