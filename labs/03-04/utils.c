#include <lua.h>
#include <lauxlib.h>
#include <dirent.h>
#include <string.h>
#include <stdio.h>
#include <inttypes.h>
#include "core.h"

static int random_number(lua_State *L){
    lua_pushinteger(L,rnd());return 1;
}
static int hex(lua_State *L){
    lua_Integer n=luaL_checkinteger(L,1);
    char buf[40];
    snprintf(buf,sizeof buf,"%s0x%" PRIx64,n<0?"-":"",n<0?0-(uint64_t)n:(uint64_t)n);
    lua_pushstring(L,buf);return 1;
}
static int total(lua_State *L){
    luaL_checktype(L,1,LUA_TTABLE);
    int n=(int)luaL_len(L,1);
    double start=luaL_optnumber(L,2,0);
    double *v=lua_newuserdatauv(L,sizeof(double)*n,0);
    for(int i=0;i<n;i++){
        lua_geti(L,1,i+1);v[i]=luaL_checknumber(L,-1);lua_pop(L,1);
    }
    lua_pushnumber(L,start+sum(v,n));return 1;
}
static int inverse(lua_State *L){
    lua_pushnumber(L,rsqrt(luaL_checknumber(L,1)));return 1;
}
static int filtered(lua_State *L){
    int n=luaL_len(L,1);
    double *v=lua_newuserdatauv(L,sizeof(double)*n,0);
    for(int i=0;i<n;i++){
        lua_geti(L,1,i+1);v[i]=luaL_checknumber(L,-1);lua_pop(L,1);
    }
    smooth(v,n,luaL_checknumber(L,2));
    lua_newtable(L);
    for(int i=0;i<n;i++){lua_pushnumber(L,v[i]);lua_seti(L,-2,i+1);}
    return 1;
}
static int close_dir(lua_State *L){
    DIR **d=lua_touserdata(L,1);
    if(*d){closedir(*d);*d=NULL;}
    return 0;
}
static int next_file(lua_State *L){
    DIR **d=lua_touserdata(L,lua_upvalueindex(1));
    struct dirent *e;
    if(!*d) return 0;
    while((e=readdir(*d))){
        if(strcmp(e->d_name,".") && strcmp(e->d_name,"..")){
            lua_pushstring(L,e->d_name);return 1;
        }
    }
    closedir(*d);*d=NULL;return 0;
}
static int files(lua_State *L){
    const char *path=luaL_checkstring(L,1);
    DIR **d=lua_newuserdatauv(L,sizeof(DIR*),0);
    *d=opendir(path);
    if(!*d) return luaL_error(L,"Cannot open %s",path);
    luaL_newmetatable(L,"directory");
    lua_pushcfunction(L,close_dir);lua_setfield(L,-2,"__gc");
    lua_setmetatable(L,-2);
    lua_pushcclosure(L,next_file,1);return 1;
}
int luaopen_utils(lua_State *L){
    const luaL_Reg api[]={{"rnd",random_number},{"hex",hex},{"sum",total},
        {"files",files},{"rsqrt",inverse},{"smooth",filtered},{NULL,NULL}};
    luaL_newlib(L,api);
    return 1;
}
