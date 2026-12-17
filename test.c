#include <assert.h>
#include <stdio.h>
#include "brus16_cpu.h"
static struct CPU cpu;
#define rect(i,f) cpu.data[RECT_MEM + (i)*RECT_SIZE + (f)]
#define bar rect(2,RECT_W)

void frame(int key) {
    for(int i=0;i<KEY_NUM;i++) cpu.data[KEY_MEM+i]=(i==key);
    cpu.wait=0;
    for(int i=0;i<10000 && !cpu.wait;i++) step(&cpu);
    assert(cpu.wait);
    assert(bar<=480 && bar%96==0);
    assert(rect(5,RECT_X)+rect(5,RECT_W)<=640);
}

int main(void) {
    FILE *f=fopen("game.bin","rb");
    unsigned short sizes[2];
    assert(f && fread(sizes,2,2,f)==2);
    assert(sizes[0]<=CODE_SIZE && sizes[1]<=DATA_SIZE);
    assert(fread(cpu.code,2,sizes[0],f)==sizes[0]);
    assert(fread(cpu.data,2,sizes[1],f)==sizes[1]);
    fclose(f);
    frame(-1);
    for(int i=0;i<1500 && bar<480;i++){
        int x=rect(5,RECT_X);
        if(i==0) frame(KEY_A);
        else frame(x>=280 && x<=352 ? KEY_A : -1);
        if(i==0) assert(bar==0);
    }
    assert(bar==480);
    frame(KEY_DOWN);
    assert(bar==0);
    puts("OK");
}
