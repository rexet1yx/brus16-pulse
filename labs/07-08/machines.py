"""Assembler, accumulator VM and two alternative instruction sets."""
from pathlib import Path
from struct import Struct
from operator import add, sub, mul
import sys

OPS='const get put ld st add sub jpos jz j halt'.split()

def first(source):
    table,code={},[]
    for line in source.splitlines():
        terms=line.partition('#')[0].split()
        if not terms: continue
        if terms[0] not in OPS:
            label=terms.pop(0).rstrip(':')
            if label in table: raise ValueError(label)
            table[label]=len(code)
        op,*args=terms
        if op not in OPS or len(args)!=int(op not in ('get','put','halt')):
            raise ValueError(line)
        arg=args[0] if args else '0'
        code.append((op,int(arg) if arg.lstrip('-').isdigit() else arg))
    return table,code

def second(table,code):
    return [(op,table[x] if isinstance(x,str) else x) for op,x in code]

def encode(code):
    result=[]
    for op,x in code:
        if not 0<=x<1000: raise ValueError(x)
        result.append(OPS.index(op)*1000+x)
    return result

def accumulator(words,read):
    mem=words.copy()
    pc=acc=0
    while True:
        op,arg=divmod(mem[pc],1000)
        pc+=1
        if op==1: acc=read()
        elif op==2: yield acc
        elif op==3: acc=mem[arg]
        elif op==4: mem[arg]=acc
        elif op==5: acc+=mem[arg]
        elif op==6: acc-=mem[arg]
        elif op==7 and acc>0: pc=arg
        elif op==8 and acc==0: pc=arg
        elif op==9: pc=arg
        elif op==10: return
        elif op not in (7,8): raise ValueError(op)

def stack_vm(program,read):
    stack=[]
    pc=0
    while pc<len(program):
        op,*a=program[pc]
        pc+=1
        if op=='push': stack.append(a[0])
        elif op=='get': stack.append(read())
        elif op=='put': yield stack.pop()
        elif op=='j': pc=a[0]
        elif op=='jz':
            if stack[-1]==0: pc=a[0]
        elif op=='pop': stack.pop()
        else:
            y,x=stack.pop(),stack.pop()
            stack.append({'add':add,'sub':sub,'mul':mul}[op](x,y))

def register_vm(program,read):
    regs=[0]*16
    pc=0
    while pc<len(program):
        op,d,*a=program[pc]
        pc+=1
        if op=='move': regs[d]=a[0]
        elif op=='get': regs[d]=read()
        elif op=='put': yield regs[d]
        elif op=='j': pc=d
        elif op=='jz':
            if regs[d]==0: pc=a[0]
        else:
            regs[d]={'add':add,'sub':sub,'mul':mul}[op](regs[a[0]],regs[a[1]])

def discriminant(a,b,c):
    return [('push',b),('push',b),('mul',),('push',4),('push',a),
            ('mul',),('push',c),('mul',),('sub',),('put',)]

stack_sum=[('push',0),('get',),('jz',5),('add',),('j',1),('pop',),('put',)]
reg_sum=[('move',0,0),('get',1),('jz',1,5),('add',0,0,1),('j',1),('put',0)]
reg_d=[('move',0,1),('move',1,5),('move',2,6),('move',3,4),('mul',4,1,1),
       ('mul',5,0,2),('mul',5,5,3),('sub',6,4,5),('put',6)]

# A stack instruction is one opcode and a signed little-endian int32.
record=Struct('<Bi')
names=['push','pop','get','put','add','sub','mul','j','jz']

def save(path,program):
    path.write_bytes(b''.join(record.pack(names.index(op),a[0] if a else 0)
                              for op,*a in program))

def load(path):
    for k,arg in record.iter_unpack(path.read_bytes()):
        op=names[k]
        yield (op,arg) if op in ('push','j','jz') else (op,)

if __name__=='__main__':
    labels,ir=first(Path('sum.asm').read_text())
    resolved=second(labels,ir)
    words=encode(resolved)
    print(labels,ir,resolved,words,sep='\n')
    assert labels==dict(loop=2,done=7,zero=10,sum=11)
    assert words==[3010,4011,1000,8007,5011,4011,9002,3011,2000,10000,0,0]
    save(Path('stack.bin'),stack_sum)
    restored=list(load(Path('stack.bin')))
    assert restored==stack_sum
    for vm,code in [(accumulator,words),(stack_vm,restored),(register_vm,reg_sum)]:
        for values in [[*range(1,10),0],[0],[-3,8,0]]:
            out=list(vm(code,iter(values).__next__))
            assert out==[sum(values)]
        print(vm.__name__,45)
    for vm,code in [(stack_vm,discriminant(1,5,6)),(register_vm,reg_d)]:
        result=list(vm(code,None))
        assert result==[1]
        print('D =',result[0])
    if '--input' in sys.argv:
        for v in accumulator(words,lambda:int(input('<- '))): print('->',v)
