"""Train sound, synthesized. 132 frames, timed from trn_t.py"""
import numpy as np,wave;from numpy.fft import rfft,irfft;from trn_t import *
SR=48000;Ns=int(N/24*SR);T=np.arange(Ns)/SR;F=T*24;rg=np.random.RandomState(4);M=np.zeros((Ns,2))
def band(x,a,b):
    X=rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X*=1/(1+(a/np.maximum(f,1))**6)/(1+(f/b)**6);return irfft(X,len(x))
tt=lambda d:np.arange(int(d*SR))/SR
def put(x,fr,g=1,pan=0):
    i=int(fr/24*SR);x=x[:max(0,Ns-i)];M[i:i+len(x),0]+=x*g*np.sqrt(1-pan);M[i:i+len(x),1]+=x*g*np.sqrt(1+pan)
unit=lambda x:x/np.abs(x).max()
def boom(a,b,d):t=tt(d);return np.sin(2*np.pi*(b*t+(a-b)*(1-np.exp(-t*14))/14))*np.exp(-t*4/d*1.1)
fi=np.arange(N+1);v=np.array([abs(offs(f)-offs(f+1)) for f in fi]);sp=np.interp(F,fi,v/v[0])
n1,n2=rg.randn(Ns),rg.randn(Ns)
for c,n in((0,n1),(1,n2)):
    lo=band(n,35,190);mid=band(n,220,1300);hi=band(n,1800,7500);M[:,c]+=lo/lo.std()*.20*sp**.5+mid/mid.std()*.13*sp+hi/hi.std()*.05*sp**1.5
# each window that passes his back is a thump and a flick of air
for n in range(0,40):
    for f in range(0,STOP):
        a,b=base(n)+offs(f),base(n)+offs(f+1)
        if a>0>=b:
            fr=f+(a/(a-b));g=.35+.4*sp[int(fr/24*SR)];put(boom(150,62,.16),fr,.42*g);x=band(rg.randn(int(.07*SR)),900,5200);put(unit(x)*np.exp(-tt(.07)*42)[:len(x)],fr,.35*g)
# brakes: two sour partials falling, cut dead at the stop
t=tt((STOP-26)/24);e=(t/t[-1])**1.5*np.minimum(1,(t[-1]-t)/.05)
for f0,g in((2310,.055),(2467,.045),(3725,.022)):put(np.sin(2*np.pi*np.cumsum(f0*(1-.16*(t/t[-1])**2)+9*np.sin(2*np.pi*31*t))/SR)*e,26,g,.2*np.sign(f0-2400))
put(boom(95,30,.9),STOP,.75);x=band(rg.randn(int(.9*SR)),1400,9000);put(unit(x)*np.exp(-tt(.9)*4.2)[:len(x)],STOP+3,.13)
# silence, then four necks
def creak(p,d=.17):
    t=tt(d);k=np.cumsum(1+3.2*np.sin(np.pi*t/d))/SR*62;pu=(np.diff(np.floor(k),prepend=0)>0)*1.;ir=np.exp(-tt(.012)*420)*np.sin(2*np.pi*p*tt(.012));return unit(np.convolve(pu,ir)[:len(t)])
for i,f in enumerate(TURN):pan=(-.7,-.3,.3,.7)[i];put(creak(620+190*i),f,.50,pan);put(boom(70,44,.35),f+4,.42)
# a cluster that tightens while they look
a,b=STOP+8,104;t=tt((b-a)/24);e=(t/t[-1])**2*np.minimum(1,(t[-1]-t)/.03)
for i,q in enumerate((110,116.5,123.5,174.6,185,196)):put(np.sin(2*np.pi*q*t+3*np.sin(2*np.pi*(4+i*.7)*t)*.1)*e,a,.055,(-1)**i*.6)
# lights die
for i,f in enumerate(OFF[:3]):
    x=band(rg.randn(int(.05*SR)),1500,8000);put(unit(x)*np.exp(-tt(.05)*70)[:len(x)],f,.6,(-.7,-.3,.3)[i]);put(boom(130,38,.6),f,.85)
# falling into the code: rising sub, chattering text
t=tt((N-105)/24);u=t/t[-1];put(np.sin(2*np.pi*np.cumsum(38+70*u**2)/SR)*u**1.3,105,.42)
for _ in range(150):
    f=105+(N-105)*rg.rand()**.55;put(np.sin(2*np.pi*rg.choice([1760,2349,3136,3951])*tt(.011))*np.hanning(int(.011*SR)),f,.07,rg.uniform(-.8,.8))
x=band(rg.randn(len(t)),300,3500);put(unit(x)*u**3,105,.30)
ir=np.stack([band(rg.randn(int(1.8*SR)),160,3600)*np.exp(-tt(1.8)*3.2) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));L=Ns+len(ir);M+=.24*np.stack([irfft(rfft(M[:,c],L)*rfft(ir[:,c],L),L)[:Ns] for c in(0,1)],1)
M=np.tanh(M/np.abs(M).max()*1.8);M*=.89/np.abs(M).max();w=wave.open('train.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((M*32767).astype('<i2').tobytes());w.close()
