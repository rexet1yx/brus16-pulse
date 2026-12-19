"""Мини-1С: разбор блоков и исполнение выражений по дереву."""
import ast
import operator as op
import re
import sys
from datetime import date
from pathlib import Path
from collections import ChainMap

class ReturnValue(Exception):
    pass

def normalize(line):
    parts=re.split(r'("(?:[^"]|"")*")',line)
    for i in range(0,len(parts),2):
        if '//' in parts[i]:
            parts=parts[:i]+[parts[i].split('//')[0].casefold()]
            break
        parts[i]=parts[i].casefold()
    return ''.join(parts).strip().rstrip(';')

def tree(lines):
    stream=iter(lines)
    def suite():
        body=[]
        for s in stream:
            if not s: continue
            if s.startswith(('иначе','конец')):
                return body,s
            if s.startswith('если '):
                choices=[]
                while s.startswith(('если ','иначеесли ')):
                    test=s.split(' ',1)[1].removesuffix(' тогда')
                    branch,s=suite()
                    choices.append((test,branch))
                if s=='иначе':
                    branch,s=suite()
                    choices.append(('1',branch))
                if s!='конецесли': raise SyntaxError(s)
                body.append(('if',choices))
            elif s.startswith(('функция ','для ','пока ')):
                kind,header=s.split(' ',1)
                nested,end=suite()
                if end!=('конецфункции' if kind=='функция' else 'конеццикла'):
                    raise SyntaxError(end)
                body.append((kind,header.removesuffix(' цикл'),nested))
            else: body.append(('line',s))
        return body,None
    result,extra=suite()
    if extra: raise SyntaxError(extra)
    return result

OPS={ast.Add:op.add,ast.Sub:op.sub,ast.Mult:op.mul,ast.Div:op.truediv,
     ast.Eq:op.eq,ast.NotEq:op.ne,ast.Lt:op.lt,ast.Gt:op.gt,ast.LtE:op.le,ast.GtE:op.ge}

def expr(text,env):
    def visit(t):
        if isinstance(t,ast.Name): return env[t.id]
        if isinstance(t,ast.Constant): return t.value
        if isinstance(t,ast.UnaryOp) and isinstance(t.op,ast.USub): return -visit(t.operand)
        if isinstance(t,ast.Subscript): return visit(t.value)[visit(t.slice)]
        if isinstance(t,ast.BinOp): return OPS[type(t.op)](visit(t.left),visit(t.right))
        if isinstance(t,ast.Compare) and len(t.ops)==1:
            return OPS[type(t.ops[0])](visit(t.left),visit(t.comparators[0]))
        if isinstance(t,ast.Call) and isinstance(t.func,ast.Name):
            return env[t.func.id](*(visit(v) for v in t.args))
        raise SyntaxError(text)
    parts=re.split(r'("[^"]*")',text)
    for i in range(0,len(parts),2):
        part=parts[i].replace('<>','!=').replace('новый массив','массив')
        parts[i]=re.sub(r'(?<![=<>!])=(?!=)','==',part)
    return visit(ast.parse(''.join(parts).strip(),mode='eval').body)

def function(params,body,scope):
    def call(*values):
        try: execute(body,scope.new_child(dict(zip(params,values,strict=True))))
        except ReturnValue as result: return result.args[0]
    return call

def execute(body,env):
    for kind,*args in body:
        s=args[0]
        if kind=='if':
            for test,branch in s:
                if expr(test,env):
                    execute(branch,env)
                    break
        elif kind=='функция':
            name,params=s[:-1].split('(')
            env[name.strip()]=function([x.strip() for x in params.split(',') if x],args[1],env)
        elif kind=='для':
            var,start,end=re.fullmatch(r'(\w+)\s*=\s*(.+?) по (.+)',s).groups()
            for value in range(expr(start,env),expr(end,env)+1):
                env[var]=value
                execute(args[1],env)
        elif kind=='пока':
            while expr(s,env): execute(args[1],env)
        elif s.startswith('возврат '): raise ReturnValue(expr(s[8:],env))
        elif (m:=re.fullmatch(r'(\w+)(?:\[(.+?)\])?\s*=\s*(.+)',s)):
            name,index,value=m.groups()
            if index is None: env[name]=expr(value,env)
            else: env[name][expr(index,env)]=expr(value,env)
        else: expr(s,env)

def run(source,clock=date.today,output=print):
    env=ChainMap({'сообщить':output,'текущаядата':clock,
                  'деньнедели':lambda d:d.isoweekday(),'массив':lambda n:[None]*n})
    execute(tree(map(normalize,source.splitlines())),env)
    return env

if __name__=='__main__': run(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
