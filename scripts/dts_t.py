"""Dots shot, 144 frames. A 0-47: his palm sways, its shading does not. B 48-77: his eye. C 78-143: he snatches the hand away and the dots stay."""
import math
N=144;A1=48;B1=78;SN=90;DROP=108
def ez(a,b,t):t=min(1,max(0,(t-a)/(b-a)));return t*t*(3-2*t)
def src(f):return f if SN<=f<SN+8 else f//2*2
def hand(f):   # x,z offset (m), roll, tilt, curl, spread
    if f<A1:
        s=math.sin((f-2)/24*2*math.pi*.62)*ez(2,14,f);return .060*s,.010*abs(s)-.05*(1-ez(-8,6,f)),-.20*s,.05,.10+.10*ez(30,40,f)*(1-ez(41,47,f)),1.5
    k=ez(SN,SN+6,f)**1.3;tr=math.sin(f*2.6)*.0025*(1-k);return tr-.62*k,-.30*k,.9*k,.05,.12+.5*k,1.7
