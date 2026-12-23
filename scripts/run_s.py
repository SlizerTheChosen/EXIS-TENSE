"""Chase sound, synthesized, timed from run_t.py"""
import numpy as np,wave;from numpy.fft import rfft,irfft;from run_t import *
SR=48000;Ns=int(N/24*SR);T=np.arange(Ns)/SR;F=T*24;rg=np.random.RandomState(12);M=np.zeros((Ns,2))
def band(x,a,b):
    X=rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X*=1/(1+(a/np.maximum(f,1))**6)/(1+(f/b)**6);return irfft(X,len(x))
tt=lambda d:np.arange(int(d*SR))/SR;unit=lambda x:x/np.abs(x).max()
def put(x,fr,g=1,pan=0):
    i=int(fr/24*SR);x=x[:max(0,Ns-i)];M[i:i+len(x),0]+=x*g*np.sqrt(1-pan);M[i:i+len(x),1]+=x*g*np.sqrt(1+pan)
def boom(a,b,d):t=tt(d);return np.sin(2*np.pi*(b*t+(a-b)*(1-np.exp(-t*14))/14))*np.exp(-t*4.4/d)
def step(p,g):x=band(rg.randn(int(.07*SR)),300,4200);return g*(unit(x)*np.exp(-tt(.07)*55)[:len(x)]+.9*boom(p,55,.07)[:len(x)])
hf=24/(2*2.62)                               # a foot lands every half cycle
own=[k*hf for k in range(40) if k*hf<HALT];sh=[k*hf for k in range(40) if HALT<=k*hf<N]
for i,f in enumerate(own):put(step(150,.8),f,.85,(-1)**i*.25)
for i,f in enumerate(sh):put(band(np.pad(step(120,.8),(0,2000)),80,900),f,.75*(1-(f-HALT)/(N-HALT))**.8,(-1)**i*.5)   # the steps go on without him
for i in range(9):                            # breath, on his stride
    f=i*hf*2
    if f<HALT:x=band(rg.randn(int(.24*SR)),450,3400);put(unit(x)*np.sin(np.pi*tt(.24)/.24)[:len(x)]**1.5,f+2,.20)
e=np.clip(F/A1,0,1)**1.4*(F<A1)
for c in(0,1):
    a=band(rg.randn(Ns),260,3800);M[:,c]+=a/a.std()*.15*e*(1+.5*np.sin(2*np.pi*2.62*T));a=band(rg.randn(Ns),35,220);M[:,c]+=a/a.std()*.05
for i,q in enumerate((73.4,77.8,110,116.5,155.6)):ph=2*np.pi*np.cumsum(q*(1+.35*np.clip(F/A1,0,1)**2))/SR;M+=(np.sin(ph+i)*.07*np.clip(F/A1,0,1)**1.3*(F<A1))[:,None]*np.array([1-.15*i,.4+.15*i])
for i in range(34):x=band(rg.randn(int(.09*SR)),1200,8500);put(unit(x)*np.exp(-tt(.09)*30)[:len(x)],8+40*rg.rand()**.8,.17,rg.uniform(-.9,.9))   # colour tearing
put(boom(110,30,1.3),A1,.9);x=band(rg.randn(int(.30*SR)),700,5200);put(unit(x)*np.exp(-tt(.30)*9)[:len(x)],HALT-6,.5)      # he skids
t=tt((N-HALT)/24);u=t/t[-1]
for i,q in enumerate((1244.5,1318.5,1864.7)):put(np.sin(2*np.pi*q*t+2*np.sin(2*np.pi*5.2*t)*.2)*np.minimum(1,t/.5)*(1-u)**.5,HALT+3,.028,(i-1)*.6)
for f in(HALT+14,HALT+24):put(boom(60,38,.4),f,.55);put(boom(54,36,.3),f+4,.35)
ir=np.stack([band(rg.randn(int(2.2*SR)),150,3400)*np.exp(-tt(2.2)*2.7) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));L=Ns+len(ir);M+=.30*np.stack([irfft(rfft(M[:,c],L)*rfft(ir[:,c],L),L)[:Ns] for c in(0,1)],1)
M=np.tanh(M/np.abs(M).max()*1.8);M*=.89/np.abs(M).max();w=wave.open('chase.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((M*32767).astype('<i2').tobytes());w.close()
