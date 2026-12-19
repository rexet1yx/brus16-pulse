from asm import ISA

def layout(m,op):
    name,spec=next((k,v) for k,v in ISA[m].items() if v[0]==op)
    return name,spec[1],[8 if m==3 else 6,*spec[2:]]

def encode(m,row):
    _,size,widths=layout(m,row[0])
    word=0
    for v,w in reversed(list(zip(row,widths))):
        word=(word<<w)|(v&((1<<w)-1))
    return word.to_bytes(size,'little')

def decode(m,mem,pc):
    op=mem[pc] & (255 if m==3 else 63)
    name,size,widths=layout(m,op)
    word=int.from_bytes(bytes(mem[i] for i in range(pc,pc+size)),'little')
    args=[]
    for w in widths:
        args.append(word%2**w)
        word >>= w
    if name=='load' and m!=2 and args[-1]>=2**(w-1):
        args[-1]-=2**w
    return name,args[1:],pc+size
