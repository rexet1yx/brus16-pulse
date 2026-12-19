__attribute__((import_module("env"))) extern int prompt(void);
__attribute__((import_module("env"))) extern void alert(int);
int S(int n){return (int)((long long)n*(n+1LL)/2);}
void run(void){
    int total=0,x;
    while((x=prompt())!=0) total+=x;
    alert(total);
}
