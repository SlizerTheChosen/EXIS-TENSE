"""Dots shot sound, synthesized, timed from dts_t.py"""
import numpy as np,wave;from numpy.fft import rfft,irfft;from dts_t import *
SR=48000;Ns=int(N/24*SR);T=np.arange(Ns)/SR;rg=np.random.RandomState(8);M=np.zeros((Ns,2));DRY=np.zeros((Ns,2))
def band(x,a,b):
    X=rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X*=1/(1+(a/np.maximum(f,1))**6)/(1+(f/b)**6);return irfft(X,len(x))
tt=lambda d:np.arange(int(d*SR))/SR;unit=lambda x:x/np.abs(x).max()
def put(x,fr,g=1,pan=0,D=None):
    D=M if D is None else D;i=int(fr/24*SR);x=x[:max(0,Ns-i)];D[i:i+len(x),0]+=x*g*np.sqrt(1-pan);D[i:i+len(x),1]+=x*g*np.sqrt(1+pan)
def boom(a,b,d):t=tt(d);return np.sin(2*np.pi*(b*t+(a-b)*(1-np.exp(-t*14))/14))*np.exp(-t*4.2/d)
for c in(0,1):
    a=band(rg.randn(Ns),40,240);M[:,c]+=a/a.std()*.030*np.where(T*24<SN,1,.35)
bz=band(sum(np.sign(np.sin(2*np.pi*50*h*T+h))/h for h in(2,4,6)),180,5200);M+=(bz*.014*np.where(T*24<SN,1,.2))[:,None]
# cloth and skin as the palm sways; under it the dots tick, perfectly still, off his rhythm
sw=np.abs(np.cos((T*24-2)/24*2*np.pi*.62))*(T*24<A1);r=band(rg.randn(Ns),900,4200);M+=(r/r.std()*.022*sw**2)[:,None]
for k in range(int(6*8)):
    f=k*3.
    if f<SN:put(np.sin(2*np.pi*2450*tt(.006))*np.hanning(int(.006*SR)),f,.05+.10*ez(20,SN,f),.35*(-1)**k,DRY)
for f in(0,22,A1,A1+13,A1+23,B1,B1+7):put(boom(62,40,.30),f,.42);put(boom(56,38,.26),f+4,.26)      # heart
put(boom(95,34,.9),A1,.55)
t=tt((B1-A1)/24);e=(t/t[-1])**1.8*np.minimum(1,(t[-1]-t)/.02)
for i,q in enumerate((233,246.5,349,370)):put(np.sin(2*np.pi*q*t*(1+.02*t))*e,A1,.075,(-1)**i*.6)
x=band(rg.randn(int(.42*SR)),500,3200);put(unit(x)*np.sin(np.pi*tt(.42)/.42)[:len(x)]**2*tt(.42)[:len(x)]/.42,A1+15,.22)  # a sharp breath in
x=band(rg.randn(int(.24*SR)),500,7000);put(unit(x)*np.exp(-tt(.24)*13)[:len(x)],SN,.7,-.4);put(boom(120,30,1.),SN+1,.95)
# the print left hanging: a glass chord, one voice per finger
t=tt((DROP-SN+14)/24);e=np.minimum(1,t/.02)*np.exp(-t*.9)
for i,q in enumerate((523.3,554.4,784,830.6,1174.7)):put((np.sin(2*np.pi*q*t)+.35*np.sin(2*np.pi*q*2.76*t)*np.exp(-t*4))*e*(1+.4*np.sin(2*np.pi*(5+i)*t)),SN+1,.060,(i-2)*.35)
for i in range(420):                       # then every dot lands somewhere
    f=DROP+30*rg.rand()**.8;p=rg.choice([1046,1108,1568,1661,2349,3136])*rg.uniform(.985,1.015);d=.05+.05*rg.rand();put(np.sin(2*np.pi*p*tt(d))*np.exp(-tt(d)*70),f,.075*rg.uniform(.3,1),rg.uniform(-.9,.9))
t=tt((N-126)/24);u=t/t[-1];x=band(rg.randn(len(t)),120,2600);put(unit(x)*u**3*np.minimum(1,(t[-1]-t)/.012),126,.8);put(np.sin(2*np.pi*np.cumsum(120-85*u)/SR)*u**2*np.minimum(1,(t[-1]-t)/.012),126,.6)
ir=np.stack([band(rg.randn(int(2.*SR)),170,4200)*np.exp(-tt(2.)*2.9) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));L=Ns+len(ir);M+=.26*np.stack([irfft(rfft(M[:,c],L)*rfft(ir[:,c],L),L)[:Ns] for c in(0,1)],1)+DRY
M=np.tanh(M/np.abs(M).max()*1.7);M*=.89/np.abs(M).max();w=wave.open('dots.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((M*32767).astype('<i2').tobytes());w.close()
