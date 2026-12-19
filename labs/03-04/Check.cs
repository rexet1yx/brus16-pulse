using System;
using System.Runtime.InteropServices;
class Check {
    const string Lib="libcalc.so";
    [DllImport(Lib)] static extern uint rnd();
    [DllImport(Lib)] static extern float rsqrt(float x);
    [DllImport(Lib)] static extern double sum(double[] v,int n);
    [DllImport(Lib)] static extern void smooth([In,Out] double[] v,int n,double a);
    static void Main(){
        double[] x={2,4,8};
        if(rnd()!=270369 || sum(x,3)!=14 || Math.Abs(rsqrt(4)-.5)>.001)
            throw new Exception();
        smooth(x,3,.5);
        if(x[2]!=5.5) throw new Exception();
        Console.WriteLine("C# OK");
    }
}
