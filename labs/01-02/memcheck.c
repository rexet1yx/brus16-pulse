/* Intentionally faulty only when invoked with an extra argument. */
#include <stdio.h>
#include <stdlib.h>
int main(int argc,char **argv){
    (void)argv;
    unsigned char *buf=calloc(8,1);
    if(!buf) return 1;
    size_t index=argc>1?8:7;
    printf("%u\n",(unsigned)buf[index]);
    free(buf);
    return 0;
}
