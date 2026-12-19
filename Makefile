CC ?= cc
CFLAGS ?= -std=c11 -O2 -Wall -Wextra
ZIG ?= zig
CORE = vm.c vm.h game.inc
.PHONY: all test web test-web clean
all: pulse
pulse: $(CORE) terminal.c
	$(CC) $(CFLAGS) terminal.c vm.c -o pulse
test: $(CORE) test.c
	$(CC) $(CFLAGS) vm.c test.c -o vm-test
	./vm-test
web: $(CORE) web.html pack.cjs
	mkdir -p build
	$(ZIG) cc -target wasm32-freestanding -Oz -nostdlib vm.c -Wl,--no-entry -Wl,--export=frame -Wl,--export=points -Wl,--export=position -Wl,--export=bits -o build/vm.wasm
	node pack.cjs
test-web:
	node test-web.cjs
clean:
	$(RM) pulse pulse.exe vm-test vm-test.exe build/vm.wasm
