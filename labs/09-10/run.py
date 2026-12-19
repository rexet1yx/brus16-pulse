import argparse,json,csv
from xml.etree import ElementTree as ET
from pathlib import Path
from collections import defaultdict
from codec import decode

def execute(m,code):
    mem=defaultdict(int,enumerate(code))
    r=[0]*128
    stack=[]
    pc=acc=0
    while pc<len(code):
        op,args,pc=decode(m,mem,pc)
        if pc>len(code): raise ValueError('truncated instruction')
        b,c,d=(args+[0]*3)[:3]
        if m==1:
            if op=='load': r[b]=c
            elif op=='read': r[b]=mem[r[c]]
            elif op=='write': mem[r[c]+b]=r[d]
            elif op=='abs': mem[r[b]]=abs(r[c])
        elif m==2:
            if op=='load': stack.append(b)
            elif op=='read': stack.append(mem[b])
            elif op=='write':
                value=stack.pop()
                mem[stack.pop()]=value
            elif op=='pow':
                x=stack.pop()
                exponent=mem[stack.pop()+c]
                mem[stack.pop()+b]=pow(x,exponent)
        else:
            if op=='load': acc=b
            elif op=='read': acc=mem[acc+b]
            elif op=='write': mem[b]=acc
            elif op=='sgn': acc=(mem[b]>0)-(mem[b]<0)
    return mem

def dump(m,mem,path,start,end):
    data={i:mem[i] for i in range(start,end+1)}
    if m==1:
        root=ET.Element('memory')
        for i,v in data.items(): ET.SubElement(root,'cell',address=str(i)).text=str(v)
        ET.ElementTree(root).write(path)
    elif m==2:
        with path.open('w',newline='') as f:
            w=csv.writer(f)
            w.writerow(['address','value'])
            w.writerows(data.items())
    else: path.write_text(json.dumps(data,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k,t in zip('machine binary dump start end'.split(),[int,Path,Path,int,int]):
        p.add_argument(k,type=t)
    a=p.parse_args()
    dump(a.machine,execute(a.machine,a.binary.read_bytes()),a.dump,a.start,a.end)

