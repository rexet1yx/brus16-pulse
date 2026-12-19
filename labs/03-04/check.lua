local u=require('utils')
assert(u.rnd()==270369)
assert(u.hex(-26)=='-0x1a' and u.hex(0)=='0x0')
assert(u.sum({1,2,3},4)==10)
assert(math.abs(u.rsqrt(4)-0.5)<0.001)
assert(u.smooth({2,4,8},0.5)[3]==5.5)
local found=false
for name in u.files('.') do if name=='host.c' then found=true end end
assert(found)
print('Lua OK')
