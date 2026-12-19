CFLAGS = -Wall -Wextra -std=c99 -O2 -I/usr/include/lua5.4
LUA = $(shell $(CC) -print-file-name=liblua5.4.a)
.PHONY: check
check: host utils.so Check.exe interpreter
	./interpreter check.lua
	./host
	lua5.4 check.lua
	SDL_VIDEODRIVER=dummy ./host square.lua test
	SDL_VIDEODRIVER=dummy ./host game.lua test
	python3 bindings.py
	LD_LIBRARY_PATH=. mono Check.exe
host: host.c utils.c core.h libcalc.so
	$(CC) $(CFLAGS) host.c utils.c $(LUA) -lm -ldl -L. -lcalc -Wl,-rpath,'$$ORIGIN' $$(sdl2-config --cflags --libs) -o $@
libcalc.so: core.c core.h
	$(CC) $(CFLAGS) -fPIC -shared core.c -o $@
utils.so: utils.c libcalc.so
	$(CC) $(CFLAGS) -fPIC -shared utils.c -L. -lcalc -Wl,-rpath,'$$ORIGIN' -o $@
Check.exe: Check.cs
	mcs Check.cs

interpreter: lua_main.c
	$(CC) $(CFLAGS) lua_main.c $(LUA) -lm -ldl -Wl,--export-dynamic -o interpreter
