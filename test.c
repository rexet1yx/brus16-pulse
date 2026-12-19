#include "vm.h"
#include <assert.h>
#include <stdio.h>
int main(void) {
    assert(frame(0,0) && position()==80);
    int dx=4;
    for(int i=0;i<944;i++){
        int next=position()+dx;
        if(next==80 || next==552) dx=-dx;
        assert(frame(0,0) && position()==next);
    }
    assert(position()==80); /* four complete trips */
    assert(frame(1,0) && points()==0);
    for(int k=1;k<=5;k++){
        for(int i=0;i<80 && position()<280;i++) assert(frame(0,0));
        assert(frame(1,0) && points()==k);
        assert(frame(1,0) && points()==k);
        if(k<5) assert(position()==84+k);
    }
    assert(frame(0,1) && points()==0 && position()==80);
    unsigned seed=42;
    for(int i=0;i<100000;i++){
        seed=1664525u*seed+1013904223u;
        assert(frame((seed>>24)<4, (seed>>28)==0));
        assert(position()>=80 && position()<=552);
        assert(points()>=0 && points()<=5);
    }
    printf("Pulse %d-bit OK\n", bits());
}

