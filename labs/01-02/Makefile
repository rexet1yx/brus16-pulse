CFLAGS = -std=c99 -Wall -Wextra -Wpedantic -Werror -g
.PHONY: all check analyze memory
all: data list art packed
packed: data.c
	$(CC) $(CFLAGS) -fpack-struct=1 $< -o $@
art: art.c ui.h
	$(CC) $(CFLAGS) art.c $$(sdl2-config --cflags --libs) -o $@
check: all
	./data
	./packed
	./list -l
	SDL_VIDEODRIVER=dummy ./art test
analyze:
	cppcheck -q --std=c99 --enable=all --inconclusive --suppress=missingIncludeSystem data.c list.c art.c
	clang --analyze -std=c99 $$(sdl2-config --cflags) data.c list.c art.c
memory: memcheck
	valgrind --error-exitcode=42 ./memcheck
	valgrind --error-exitcode=42 ./memcheck bad || test $$? = 42
