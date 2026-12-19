#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include "vm.h"
#ifdef _WIN32
#include <windows.h>
static void delay(void) { Sleep(16); }
#include <conio.h>
#else
#include <termios.h>
#include <unistd.h>
#include <time.h>
#include <signal.h>
static volatile sig_atomic_t stopped;
static void stop(int signal_number) { stopped=signal_number; }
static void delay(void) { struct timespec t={0,16666667}; nanosleep(&t,0); }
#endif

static void draw(void) {
    char lane[61];
    for(int i=0;i<60;i++) lane[i]=(i>=25 && i<35)?'=':'-';
    lane[60]=0;
    lane[(position()-80)/8]='|';
    printf("\r[%s] %d/5 %s",lane,points(),points()==5?"WIN! R":"      ");
    fflush(stdout);
}

int main(void) {
    printf("PULSE %d-bit    Z: hit inside ===    R: restart after win    Q: quit\n",bits());
#ifndef _WIN32
    struct termios old, raw;
    if(tcgetattr(0,&old)) return 1;
    raw=old;
    raw.c_lflag &= ~(ICANON|ECHO);
    raw.c_cc[VMIN]=raw.c_cc[VTIME]=0;
    signal(SIGINT,stop);
    signal(SIGTERM,stop);
    if(tcsetattr(0,TCSANOW,&raw)) return 1;
#endif
    int ok=frame(0,0);
    while(ok) {
        draw();
        delay();
#ifdef _WIN32
        int c=_kbhit() ? _getch() : -1;
        if(c==224 || c==0) { c=_getch()==80 ? 'r' : 0; }
        if(c=='q' || c=='Q' || c==27) break;
        int hit=c=='z'||c=='Z', restart=c=='r'||c=='R';
#else
        char c=0;
        if(read(0,&c,1)<0 || stopped || c=='q' || c=='Q') break;
        int hit=c=='z'||c=='Z', restart=c=='r'||c=='R';
#endif
        ok=frame(hit,restart);
    }
#ifndef _WIN32
    tcsetattr(0,TCSANOW,&old);
#endif
    puts("");
    return !ok;
}

