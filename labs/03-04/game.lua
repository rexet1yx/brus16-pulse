-- Avoid the falling blocks. Each successful dodge adds one light.
local x,y,rock,score=220,0,220,0
function frame(direction)
    x=math.max(0,math.min(440,x+direction*6))
    y=y+3+math.min(score,7)
    if y+24>=420 and y<444 and x<rock+24 and rock<x+40 then
        score,y,rock=0,0,rnd()%457
    elseif y>480 then
        score,y,rock=score+1,0,rnd()%457
    end
    rect(0,0,480,480,0x10162e)
    for i=1,math.min(score,40) do rect(12*i,8,8,8,0xffcb6b) end
    rect(x,420,40,24,0x54f0c2)
    rect(rock,y,24,24,0xff6457)
end
