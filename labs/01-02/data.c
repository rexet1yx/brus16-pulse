#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

static void print_data(const char *name,const void *ptr,size_t size){
    const unsigned char *p=ptr;
    printf("%s:",name);
    for(size_t i=0;i<size;i++) printf(" 0x%02x",(unsigned)p[i]);
    puts("");
}
#define SHOW(x) print_data(#x,&(x),sizeof(x))
#define OFFSET(T,f) printf(#f ": %zu\n",offsetof(T,f))
struct data { char c; short s; double d; };

static int save_to_file(const char *name,const uint32_t *a,size_t n){
    FILE *f=fopen(name,"wb");
    if(!f) return 0;
    for(size_t i=0;i<n;i++)
        for(unsigned b=0;b<32;b+=8)
            if(fputc((a[i]>>b)&255,f)==EOF){fclose(f);return 0;}
    return fclose(f)==0;
}
static int load_from_file(const char *name,uint32_t *a,size_t n){
    FILE *f=fopen(name,"rb");
    if(!f) return 0;
    for(size_t i=0;i<n;i++){
        a[i]=0;
        for(unsigned b=0;b<32;b+=8){
            int byte=fgetc(f);
            if(byte==EOF){fclose(f);return 0;}
            a[i]|=(uint32_t)byte<<b;
        }
    }
    return fclose(f)==0;
}
int main(void){
    short s=127; uint32_t i=0xaabbccddu; long long ll=42; double f=0.5;
    SHOW(s); SHOW(i); SHOW(ll); SHOW(f);
    OFFSET(struct data,c); OFFSET(struct data,s); OFFSET(struct data,d);
    const uint32_t a[]={10,1,2,3,4,5,6,7,0xaabbccddu};
    uint32_t copy[9];
    if(!save_to_file("data.bin",a,9)||!load_from_file("data.bin",copy,9)) return 1;
    for(size_t j=0;j<9;j++) if(copy[j]!=a[j]) return 1;
    return 0;
}
