"""Finger count and puddle sound, synthesized, timed from cnt_t.py"""
import numpy as np,wave;from numpy.fft import rfft,irfft;from cnt_t import *
SR=48000;Ns=int(N/24*SR);T=np.arange(Ns)/SR;F=T*24;rg=np.random.RandomState(3);M=np.zeros((Ns,2));env=lambda a,b:(lambda t:t*t*(3-2*t))(np.clip((F-a)/(b-a),0,1));tt=lambda d:np.arange(int(d*SR))/SR
def band(x,a,b):
    X=rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X*=1/(1+(a/np.maximum(f,1))**6)/(1+(f/b)**6);return irfft(X,len(x))
def put(x,fr,g=1,pan=0):
    i=int(fr/24*SR);x=x[:max(0,Ns-i)];M[i:i+len(x),0]+=x*g*np.sqrt(1-pan);M[i:i+len(x),1]+=x*g*np.sqrt(1+pan)
unit=lambda x:x/np.abs(x).max()
for i,f in enumerate(UP):                      # each number is stamped onto the page
    t=tt(.5);put(np.sin(2*np.pi*(44*t+70*(1-np.exp(-t*26))/26))*np.exp(-t*9),f,.85);t=tt(.09);put(unit(band(rg.randn(len(t)),500,4500))*np.exp(-t*60),f,.40);t=tt(.6);p=146.8*2**([0,2,3,7,8][i]/12);put((np.sin(2*np.pi*p*t)+.5*np.sin(4*np.pi*p*t))*np.exp(-t*5),f,.13)
for c in(0,1):a=band(rg.randn(Ns),35,200);M[:,c]+=a/a.std()*.035;a=band(rg.randn(Ns),300,1400);M[:,c]+=a/a.std()*.010
M+=(np.sin(2*np.pi*100*T)*.016+np.sin(2*np.pi*200*T)*.010)[:,None]
for f0,g in((A1+3,.25),*((d,1.) for d in DRIP)):       # drips, and the ring that spreads from them
    t=tt(.5);put(np.sin(2*np.pi*(620*t+900*(1-np.exp(-t*10))*t*.5))*np.exp(-t*22)*np.minimum(1,t/.003),f0,.42*g,.1);t=tt(1.5);put(np.sin(2*np.pi*233*t+5*np.sin(2*np.pi*3.1*t)*np.exp(-t*2))*np.exp(-t*3),f0+1,.085*g);x=band(rg.randn(int(.9*SR)),250,1500);put(unit(x)*np.exp(-tt(.9)*4)[:len(x)]*np.sin(2*np.pi*4.2*tt(.9)[:len(x)])**2,f0,.16*g,-.2)
for i,q in enumerate((146.8,220,293.7,370)):M+=(np.sin(2*np.pi*q*T+i)*.05*(env(96,110)*(1-env(132,146))+.6*env(50,58)*(1-env(64,68))))[:,None]*np.array([1-.15*i,.5+.15*i])   # relief
for i,q in enumerate((69.3,73.4,103.8)):M+=(np.sin(2*np.pi*q*T+i)*.09*env(132,150))[:,None]         # so what am I
for f in(4,24,44,72,92,112,132,146):
    for o,k in((0,1),(4.2,.6)):t=tt(.35);put(np.sin(2*np.pi*(40*t+30*(1-np.exp(-t*30))/30))*np.exp(-t*13),f+o,.30*k)
ir=np.stack([band(rg.randn(int(2.2*SR)),180,4000)*np.exp(-tt(2.2)*2.6) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));L=Ns+len(ir);M+=.36*np.stack([irfft(rfft(M[:,c],L)*rfft(ir[:,c],L),L)[:Ns] for c in(0,1)],1)
M=np.tanh(M/np.abs(M).max()*1.6);M*=.82/np.abs(M).max();w=wave.open('count.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((M*32767).astype('<i2').tobytes());w.close()
