#include "core.h"
#include <string.h>
#include <math.h>

uint32_t rnd(void){
    static uint32_t state=1;
    state^=state<<13;
    state^=state>>17;
    state^=state<<5;
    return state;
}
double sum(const double *x,int n){
    double total=0;
    for(int i=0;i<n;i++) total+=x[i];
    return total;
}
float rsqrt(float x){
    if(x<=0) return x==0?INFINITY:NAN;
    uint32_t bits;
    float y;
    memcpy(&bits,&x,4);
    bits=0x5f3759dfu-(bits>>1);
    memcpy(&y,&bits,4);
    return y*(1.5f-0.5f*x*y*y);
}
void smooth(double *x,int n,double alpha){
    for(int i=1;i<n;i++) x[i]=alpha*x[i]+(1-alpha)*x[i-1];
}
