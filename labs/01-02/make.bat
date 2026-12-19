@echo off
gcc -std=c99 -Wall -Wextra -Wpedantic -Werror data.c -o data.exe
if errorlevel 1 exit /b 1
data.exe
