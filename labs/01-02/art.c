#include <stdlib.h>
#include <time.h>
#include "ui.h"

static void box(SDL_Renderer *r,int x,int y,int w,int h,unsigned rgb){
    SDL_Rect rect={x,y,w,h};
    SDL_SetRenderDrawColor(r,rgb>>16,(rgb>>8)&255,rgb&255,255);
    SDL_RenderFillRect(r,&rect);
}
static void split(SDL_Renderer *r,int x,int y,int w,int h,int depth){
    const unsigned colors[]={0xf4eee2,0xedc924,0xb51b25,0x28369c,0x181818};
    if(!depth||w<80||h<80||(depth<4 && rand()%4==0)){
        box(r,x+3,y+3,w-6,h-6,colors[rand()%5]);return;
    }
    if(w>h){
        int k=w/3+rand()%(w/3);
        split(r,x,y,k,h,depth-1);split(r,x+k,y,w-k,h,depth-1);
    }else{
        int k=h/3+rand()%(h/3);
        split(r,x,y,w,k,depth-1);split(r,x,y+k,w,h-k,depth-1);
    }
}
enum {W=160,H=108};
static unsigned char grid[H][W];
static void snow(SDL_Renderer *r){
    for(int i=0;i<3;i++) grid[0][rand()%W]=1;
    for(int y=H-2;y>=0;y--) for(int x=0;x<W;x++){
        if(grid[y][x]!=1) continue;
        int dx=rand()%2?1:-1;
        int dest=x;
        if(grid[y+1][x]){
            dest=x+dx;
            if(dest<0||dest>=W||grid[y+1][dest]) dest=x-dx;
        }
        if(dest>=0&&dest<W&&!grid[y+1][dest]){
            grid[y+1][dest]=1;grid[y][x]=0;
        }
    }
    for(int y=0;y<H;y++) for(int x=0;x<W;x++)
        if(grid[y][x]) box(r,4*x,4*y,4,4,grid[y][x]==1?0xffffff:0x468d77);
}
int main(int argc,char **argv){
    if(SDL_Init(SDL_INIT_VIDEO)) return 1;
    SDL_Window *w=SDL_CreateWindow("1 Square | 2 Composition | 3 Snow | Esc",40,40,640,480,0);
    SDL_Renderer *r=SDL_CreateRenderer(w,-1,SDL_RENDERER_SOFTWARE);
    if(!w||!r) return 2;
    for(int x=20;x<W;x+=40){
        for(int y=65;y<H;y++){
            int width=y<94?(y-65)/2:2;
            for(int j=-width;j<=width;j++) grid[y][x+j]=2;
        }
    }
    unsigned seed=(unsigned)time(NULL)^SDL_GetPerformanceCounter();
    int mode=0,done=0,frame=0;
    while(!done){
        UI ui={0};
        SDL_GetMouseState(&ui.x,&ui.y);
        SDL_Event e;
        while(SDL_PollEvent(&e)){
            if(e.type==SDL_QUIT) done=1;
            if(e.type==SDL_MOUSEBUTTONDOWN){
                ui.click=1;ui.x=e.button.x;ui.y=e.button.y;
            }
            if(e.type==SDL_KEYDOWN){
                int k=e.key.keysym.sym;
                if(k==SDLK_ESCAPE) done=1;
                if(k>='1'&&k<='3'){mode=k-'1';seed++;}
            }
        }
        if(argc>1) mode=frame/4;
        box(r,0,0,640,480,mode==0?0xffffff:0x101622);
        if(mode==0) box(r,150,46,340,340,0);
        if(mode==1){srand(seed);split(r,0,0,640,432,6);}
        if(mode==2) snow(r);
        for(int i=0;i<3;i++){
            int left=215+i*72;
            if(button(ui,r,(SDL_Rect){left,438,64,36},mode==i)){mode=i;seed++;}
            for(int j=0;j<=i;j++) box(r,left+28-6*i+12*j,450,6,12,0xffffff);
        }
        SDL_RenderPresent(r);
        if(argc>1 && ++frame==12) done=1;
        SDL_Delay(16);
    }
    (void)argv;
    SDL_DestroyRenderer(r);SDL_DestroyWindow(w);SDL_Quit();return 0;
}
