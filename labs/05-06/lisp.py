"""A small Lisp with lexical closures, arrays, loops and a Tk canvas."""
import json
import operator as op
import re
import sys
from pathlib import Path
from collections import ChainMap

class Symbol(str):
    pass

def parse(text):
    tokens=re.findall(r'"(?:\\.|[^"\\])*"|;[^\n]*|[()]|[^\s();"]+',text)
    stack=[[]]
    for t in tokens:
        if t.startswith(';'): continue
        if t=='(': stack.append([])
        elif t==')':
            if len(stack)==1: raise SyntaxError('unexpected )')
            item=stack.pop()
            stack[-1].append(item)
        elif t.startswith('"'): stack[-1].append(json.loads(t))
        else:
            try: x=int(t)
            except ValueError:
                try: x=float(t)
                except ValueError: x=Symbol(t)
            stack[-1].append(x)
    if len(stack)!=1: raise SyntaxError('missing )')
    return stack[0]

def block(forms,env):
    result=None
    for expr in forms: result=evaluate(expr,env)
    return result

def evaluate(expr,env):
    if isinstance(expr,Symbol): return env[expr]
    if not isinstance(expr,list): return expr
    name,*args=expr
    if name=='if':
        cond,yes,no=args
        return evaluate(yes if evaluate(cond,env) else no,env)
    if name=='begin': return block(args,env)
    if name in ('define','set!'):
        key,value=args
        result=evaluate(value,env)
        if name=='define': env[key]=result
        else:
            if key not in env: raise NameError(key)
            next(m for m in env.maps if key in m)[key]=result
        return result
    if name=='lambda':
        params,*body=args
        def call(*values):
            local=env.new_child(dict(zip(params,values,strict=True)))
            return block(body,local)
        return call
    if name=='for':
        (var,start,end),*body=args
        scope=env.new_child()
        for i in range(evaluate(start,env),evaluate(end,env)):
            scope[var]=i
            block(body,scope)
        return None
    return evaluate(name,env)(*(evaluate(x,env) for x in args))

def base():
    return ChainMap({
        '+':op.add,'-':op.sub,'*':op.mul,'/':op.truediv,'=':op.eq,
        '<':op.lt,'>':op.gt,'<=':op.le,'%':op.mod,'xor':op.xor,
        '<<':op.lshift,'>>':op.rshift,'and-bits':op.and_,
        'array':lambda *xs:list(xs),'get':op.getitem,'put':op.setitem,
        'map':lambda f,x:list(map(f,x)),'filter':lambda f,x:list(filter(f,x)),
        'print':print,'ascii':lambda n:print(chr(n),end=''),
        'check':lambda x: None if x else fail(),
        'section':lambda name,*entries:{name:dict(entries)}
    })

def fail():
    raise AssertionError('check failed')

def run(text,env):
    return block(parse(text),env)

def main():
    env=base()
    if len(sys.argv)==1:
        while True:
            try:
                value=run(input('lisp> '),env)
                if value is not None: print(value)
            except EOFError: break
            except Exception as err: print(type(err).__name__,err)
        return
    root=None
    if '--tk' in sys.argv:
        import tkinter as tk
        root=tk.Tk()
        canvas=tk.Canvas(root,width=640,height=400,bg='#081327')
        canvas.pack()
        env['star']=lambda x,y,r:canvas.create_oval(x,y,x+r,y+r,fill='white',outline='')
    run(Path(sys.argv[1]).read_text(encoding='utf8'),env)
    if root:
        if '--test' in sys.argv:
            assert len(canvas.find_all())==400
            root.after(100,root.destroy)
        root.mainloop()

if __name__=='__main__': main()
