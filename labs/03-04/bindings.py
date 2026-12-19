from ctypes import CDLL,c_double,c_float,c_int,c_uint32,POINTER
from pathlib import Path
from timeit import timeit
from math import sqrt,isclose
import sys

lib=CDLL(str(Path(__file__).with_name('calc.dll' if sys.platform=='win32' else 'libcalc.so').resolve()))
def bind(name,args,result):
    f=getattr(lib,name)
    f.argtypes=args
    f.restype=result
    return f

rnd=bind('rnd',[],c_uint32)
rsqrt=bind('rsqrt',[c_float],c_float)
_sum=bind('sum',[POINTER(c_double),c_int],c_double)
_smooth=bind('smooth',[POINTER(c_double),c_int,c_double],None)

def array(values):
    return (c_double*len(values))(*values)

def total(values):
    return _sum(array(values),len(values))

def smooth(values,alpha):
    buf=array(values)
    _smooth(buf,len(buf),alpha)
    return list(buf)

def python_smooth(x,a):
    y=x.copy()
    for i in range(1,len(x)):
        y[i]=a*x[i]+(1-a)*y[i-1]
    return y

if __name__=='__main__':
    assert rnd()==270369 and total([1,2,3])==6
    assert abs(rsqrt(4)-0.5)<0.001
    v=list(map(float,range(1000)))
    assert all(isclose(a,b,rel_tol=1e-12,abs_tol=1e-12)
               for a,b in zip(smooth(v,0.2),python_smooth(v,0.2),strict=True))
    for label,fun,n in [('Python rsqrt',lambda:1/sqrt(7.),100000),
                        ('ctypes rsqrt',lambda:rsqrt(7.),100000),
                        ('Python smooth',lambda:python_smooth(v,.2),1000),
                        ('ctypes smooth',lambda:smooth(v,.2),1000)]:
        print(label, round(timeit(fun,number=n)*1e6/n,3),'us/call')

