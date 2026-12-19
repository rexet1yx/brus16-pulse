#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>
#include <SDL.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int luaopen_utils(lua_State *);
static SDL_Renderer *renderer;

static int rect(lua_State *L){
    SDL_Rect q={luaL_checkinteger(L,1),luaL_checkinteger(L,2),
                luaL_checkinteger(L,3),luaL_checkinteger(L,4)};
    unsigned color=luaL_checkinteger(L,5);
    SDL_SetRenderDrawColor(renderer,color>>16,(color>>8)&255,color&255,255);
    SDL_RenderFillRect(renderer,&q);return 0;
}
static int discriminant(lua_State *L){
    lua_settop(L,3);
    lua_pushvalue(L,2);lua_pushvalue(L,2);lua_arith(L,LUA_OPMUL);
    lua_pushinteger(L,4);lua_pushvalue(L,1);lua_arith(L,LUA_OPMUL);
    lua_pushvalue(L,3);lua_arith(L,LUA_OPMUL);
    lua_arith(L,LUA_OPSUB);
    return 1;
}
static void check(lua_State *L,int rc){
    if(rc){fprintf(stderr,"%s\n",lua_tostring(L,-1));exit(1);}
}
int main(int argc,char **argv){
    lua_State *L=luaL_newstate();
    luaL_openlibs(L);
    lua_register(L,"D",discriminant);
    luaL_requiref(L,"utils",luaopen_utils,1);
    const char *names[]={"rnd","hex","sum",NULL};
    for(int i=0;names[i];i++){
        lua_getfield(L,-1,names[i]);lua_setglobal(L,names[i]);
    }
    lua_pop(L,1);
    check(L,luaL_dostring(L,"print('Hello from Lua!');assert(D(1,5,6)==1)"));
    check(L,luaL_dofile(L,"check.lua"));
    if(argc>1){
        if(SDL_Init(SDL_INIT_VIDEO)) return 1;
        SDL_Window *w=SDL_CreateWindow("Orbit | arrows | Esc",10,10,480,480,0);
        renderer=SDL_CreateRenderer(w,-1,SDL_RENDERER_SOFTWARE);
        if(!renderer) return 1;
        lua_register(L,"rect",rect);
        check(L,luaL_dofile(L,argv[1]));
        for(int i=0;argc==2||i<12;i++){
            SDL_Event e;
            int done=0;
            while(SDL_PollEvent(&e)) if(e.type==SDL_QUIT) done=1;
            const Uint8 *k=SDL_GetKeyboardState(NULL);
            if(done||k[SDL_SCANCODE_ESCAPE]) break;
            lua_getglobal(L,"frame");
            lua_pushinteger(L,k[SDL_SCANCODE_RIGHT]-k[SDL_SCANCODE_LEFT]);
            check(L,lua_pcall(L,1,0,0));
            SDL_RenderPresent(renderer);SDL_Delay(16);
        }
        SDL_DestroyRenderer(renderer);SDL_DestroyWindow(w);SDL_Quit();
    }
    lua_close(L);return 0;
}
