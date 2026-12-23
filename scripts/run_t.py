"""Chase, 108 frames. A 0-51: he runs at us and his colour is torn off behind him. B 52-107: overhead, he stops, his shadow does not."""
import math
import numpy as np
N=108;A1=52;HALT=74
def ez(a,b,t):t=min(1,max(0,(t-a)/(b-a)));return t*t*(3-2*t)
src=lambda f:f//2*2
def drain(f):return -.12+1.25*ez(8,46,f)          # how far up his body the colour is gone (0 feet, 1 hair)
def dist(f,shadow=False):                         # metres run
    v=5.2/24
    if f<A1 or shadow:return v*f
    if f<HALT-8:return v*f
    k=min(1,(f-(HALT-8))/12.);return v*(HALT-8)+v*12*(k-k*k/2)
def gait(ph,amp=1.):
    """leg and arm targets in cm for a running phase"""
    L=[];A=[]
    for i,sx in enumerate((-1,1)):
        q=ph+math.pi*i;th=amp*.72*math.sin(q)+.10*amp;kn=amp*(.35+.95*max(0,math.sin(q-1.9+math.pi))**1.2)+.04
        h=np.array([sx*8.,1.,90.]);k=h+44*np.array([sx*.03,-math.sin(th),-math.cos(th)]);s=th-kn;a=k+42*np.array([0,-math.sin(s),-math.cos(s)]);ft=s+.12*amp;toe=a+17*np.array([sx*.10,-math.cos(ft),math.sin(ft)*.9-.05]);L.append((h,k,a,toe))
        w=-amp*.85*math.sin(q);S=np.array([sx*17.5,2.,136.5]);e=S+26*np.array([sx*.32,-math.sin(w)*.95,-math.cos(w)]);b=w+amp*1.45;wr=e+25*np.array([-sx*.22*amp,-math.sin(b),-math.cos(b)]);A.append((tuple(e),tuple(wr)))
    low=min(min(l[2][2]-5,l[3][2]-4) for l in L);return L,A,low
