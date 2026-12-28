# make            build every variant and run every scenario (JOBS at once)
# make mutants    the mutation run (at most 4 at once): see mutate_glue.py
# Output goes to build/ (ignored by git), or to OUT=... . Needs gcc, make and python3 only; nothing here touches the ESP toolchain.
OUT ?= build
JOBS ?= 4
VARIANTS = on off k1101 neg bu buotp buotp-hwd on-hwd rt rt-k1101 hang hangint hangpre
CFLAGS = -O2 -g -std=gnu17 -Wall -Wextra -Werror -Wno-clobbered -Wno-unused-function -Wno-misleading-indentation -Istub -I. -I../selftest -I../core
all: run
$(OUT)/hosttest: tests.c model.c model.h stub/ht_idf.h ../esp/main/pins.h ../esp/main/otp_table.h ../esp/main/otp_table_hwd.h
	mkdir -p $(OUT)
	gcc $(CFLAGS) -rdynamic tests.c model.c -o $@ -lm -ldl
firmware:
	python3 build.py --out $(OUT) $(VARIANTS)
run: $(OUT)/hosttest firmware
	@s=0; for v in $(VARIANTS); do $(OUT)/hosttest -j$(JOBS) $(OUT)/$$v.so || s=1; done; exit $$s
mutants: $(OUT)/hosttest
	python3 mutate_glue.py
.PHONY: all firmware run mutants
