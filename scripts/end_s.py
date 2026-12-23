"""Ending sound, synthesized, timed from end_t.py"""
import numpy as np,wave;from numpy.fft import rfft,irfft;from end_t import *
SR=48000;Ns=int(N/24*SR);T=np.arange(Ns)/SR;F=T*24;rg=np.random.RandomState(8);M=np.zeros((Ns,2));env=lambda a,b:(lambda t:t*t*(3-2*t))(np.clip((F-a)/(b-a),0,1));tt=lambda d:np.arange(int(d*SR))/SR
def band(x,a,b):
    X=rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X*=1/(1+(a/np.maximum(f,1))**6)/(1+(f/b)**6);return irfft(X,len(x))
def put(x,fr,g=1,pan=0):
    i=int(fr/24*SR);x=x[:max(0,Ns-i)];M[i:i+len(x),0]+=x*g*np.sqrt(1-pan);M[i:i+len(x),1]+=x*g*np.sqrt(1+pan)
def bell(p,d=1.):p=p/2;t=tt(d);return (np.sin(2*np.pi*p*t)+.18*np.sin(4*np.pi*p*t)*np.exp(-t*5))*np.exp(-t*3.)*(1-np.exp(-t/.018))
for f,p,g in((14,880,.08),(27,740,.07)):put(bell(p),f,g,rg.uniform(-.4,.4))
S_=[587.3,740,880,1108.7,1174.7,1480,1760,2217.5,2349.3]
for i in range(420):                                             # the print arriving, dot by dot
    f=30+27*rg.beta(2.2,1.8);t=tt(.07);put(np.sin(2*np.pi*rg.choice(S_)*t)*np.exp(-t*75),f,.030,rg.uniform(-.95,.95))
for c in(0,1):a=band(rg.randn(Ns),500,5000);M[:,c]+=a/a.std()*.06*env(30,58)*(1-env(60,72));a=band(rg.randn(Ns),40,260);M[:,c]+=a/a.std()*.040*env(56,72)
for i,q in enumerate((73.4,146.8,220,277.2,370,554.4)):
    v=1/(1+i*.4)*env(26,64)*(1-.75*env(112,143));M[:,0]+=np.sin(2*np.pi*q*T*1.0009+i)*.07*v;M[:,1]+=np.sin(2*np.pi*q*T*.9991+2*i)*.07*v
M+=(np.sin(2*np.pi*100*T)*.02+np.sin(2*np.pi*200*T)*.012)[:,None]*env(58,70)[:,None]   # the strip light, as at the start
for f in(66,90,114,138):
    for o,k in((0,1),(4.2,.6)):t=tt(.35);put(np.sin(2*np.pi*(40*t+30*(1-np.exp(-t*30))/30))*np.exp(-t*13),f+o,.42*k)
ir=np.stack([band(rg.randn(int(2.4*SR)),200,4500)*np.exp(-tt(2.4)*2.3) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));L=Ns+len(ir);M+=.38*np.stack([irfft(rfft(M[:,c],L)*rfft(ir[:,c],L),L)[:Ns] for c in(0,1)],1)
M=np.tanh(M/np.abs(M).max()*1.5);M*=.78/np.abs(M).max();w=wave.open('end.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((M*32767).astype('<i2').tobytes());w.close()
