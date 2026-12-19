#ifndef UI_H
#define UI_H
#include <SDL.h>
typedef struct {int x,y,click;} UI;
static int button(UI state,SDL_Renderer *r,SDL_Rect area,int selected){
    SDL_Point mouse={state.x,state.y};
    int hot=SDL_PointInRect(&mouse,&area);
    SDL_SetRenderDrawColor(r,hot?250:32,selected?180:82,hot?55:158,255);
    SDL_RenderFillRect(r,&area);
    return hot && state.click;
}
#endif
