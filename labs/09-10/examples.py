from asm import parse
from codec import encode
from run import execute,dump
from pathlib import Path
import json

def example(m,name,rows,start,expected):
    ext=['asm','json','csv'][m-1]
    src=json.dumps(rows,indent=1) if m==2 else chr(10).join(
        op+(' ' if m==1 else ',')+','.join(map(str,args)) for op,*args in rows)
    path=Path('examples')/f'{m}-{name}'
    path.parent.mkdir(exist_ok=True)
    path.with_suffix('.'+ext).write_text(src)
    code=b''.join(encode(m,row) for row in parse(m,src))
    assert len(code)<=start
    mem=execute(m,code)
    assert [mem[start+i] for i in range(len(expected))]==expected
    dump(m,mem,path.with_suffix(['.xml','.csv','.json'][m-1]),start,start+len(expected)-1)

a,b,c=[],[],[]
for i,x in enumerate([8,3,7]):
    a.extend([('load',0,200+i),('load',1,x),('write',0,0,1),('read',2,0),('write',3,0,2)])
    b.extend([('load',200+i),('load',x),('write',),('load',203+i),('read',200+i),('write',)])
    c.extend([('load',x),('write',200+i),('load',0),('read',200+i),('write',203+i)])
for i,rows in enumerate([a,b,c],1): example(i,'copy',rows,200,[8,3,7]*2)
example(1,'alu',[('load',0,200),('load',1,-7),('abs',0,1)],200,[7])
example(2,'alu',[('load',200),('load',3),('write',),('load',200),('load',199),('load',2),('pow',1,1)],200,[3,8])
example(3,'alu',[('load',-7),('write',200),('sgn',200),('write',201)],200,[-7,-1])

for case in range(3):
    v=[(i-3)*(case+1) for i in range(8)]
    u=[(i+case)%5 for i in range(8)]
    w=[((i+case)%3-1)*(i+2) for i in range(5)]
    a,b,c=[],[('load',220),('load',153),('write',)],[]
    for i,x in enumerate(v):
        a.extend([('load',0,512+i),('load',1,x),('write',0,0,1),
                  ('read',2,0),('load',3,520+i),('abs',3,2)])
    for i,x in enumerate(u):
        b.extend([('load',200+i),('load',x),('write',),
                  ('load',200),('load',220),('read',200+i),('pow',i,0)])
    for i,x in enumerate(w):
        c.extend([('load',x),('write',200+i),('sgn',200+i),('write',200+i)])
    name='vector'+str(case+1)
    example(1,name,a,512,v+list(map(abs,v)))
    example(2,name,b,200,[x**153 for x in u])
    example(3,name,c,200,[(x>0)-(x<0) for x in w])

