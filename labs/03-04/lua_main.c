#include <lua.h>
#include <lualib.h>
#include <lauxlib.h>
#include <stdio.h>
int main(int argc,char **argv){
    lua_State *l=luaL_newstate();
    if(!l) return 1;
    luaL_openlibs(l);
    int status=luaL_dofile(l,argc>1?argv[1]:NULL);
    if(status) fprintf(stderr,"%s\n",lua_tostring(l,-1));
    lua_close(l);
    return status!=0;
}
