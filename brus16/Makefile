.PHONY: all test
all:
	python game.py
test: all
	$(CC) -IBrus-16/src test.c Brus-16/src/brus16_cpu.c -o test
	./test
