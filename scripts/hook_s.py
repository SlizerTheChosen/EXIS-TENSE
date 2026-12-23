"""Hook sound. All synthesized. Frame numbers match hook_c.py"""
import numpy as np,wave
from numpy.fft import rfft,irfft
SR=48000;N=int(132/24*SR);rg=np.random.RandomState(1);T=np.arange(N)/SR;M=np.zeros((N,2))
def band(x,a,b):
    F=rfft(x);f=np.fft.rfftfreq(len(x),1/SR);F*=1/(1+(a/np.maximum(f,1))**6)/(1+(f/b)**6);return irfft(F,len(x))
def nz(d):return rg.randn(int(d*SR))
def tt(d):return np.arange(int(d*SR))/SR
def put(x,fr,g=1,pan=0):
    i=int(fr/24*SR);x=x[:max(0,N-i)];M[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.41;M[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.41
def rip_(d,p0,p1):  # paper: dense random crackle in a moving band
    t=tt(d);n=len(t);c=(rg.rand(n)<.02+.05*rg.rand(n))*rg.randn(n);x=band(c+.25*rg.randn(n),p0,p1);return x/np.abs(x).max()*np.minimum(1,t*60)*np.exp(-t/d*1.6)
def boom(f0=70,f1=32,d=1.2):t=tt(d);return np.sin(2*np.pi*(f1*t+(f0-f1)*(1-np.exp(-t*14))/14))*np.exp(-t*3.4)
# the tugs land where the tear lurches (hook_c adv table)
for f,d,g,p in((0,.35,.35,-.3),(6,.22,.45,-.2),(12,.25,.6,-.1),(18,.28,.75,0),(24,.30,.95,.2),(30,.55,1.1,.45)):
    put(rip_(d,700,7500),f,.42*g,p);put(rip_(d,1800,12000),f,.25*g,p);put(boom(90,40,.5),f,.35*g)
put(boom(60,28,1.6),0,.75)
# a held breath under it, rising
t=tt(1.95);br=band(nz(1.95),350,2300)*(t/1.95)**2;put(br/np.abs(br).max(),0,.30)
for k,fq in enumerate((55,58.3,82.5,116.5)):x=np.sin(2*np.pi*fq*t*(1+.012*t)+k)*(t/1.95)**1.4;put(x,0,.085,(-1)**k*.5)
# text chatter once he is only code
for i in range(70):
    f=30+16*rg.rand();d=.012;x=np.sin(2*np.pi*rg.choice([1760,2349,3136,3951])*tt(d))*np.hanning(int(d*SR));put(x,f,.05,rg.uniform(-.8,.8))
# collapse: everything falls into one point, then nothing
t=tt(.36);x=np.sin(2*np.pi*np.cumsum(2600*np.exp(-t*11)+45)/SR)*np.exp(-t*3);put(x,46,.34);put(boom(120,30,.7),51,.8);x=band(nz(.05),2000,9000);put(x/np.abs(x).max()*np.hanning(len(x)),51,.4)
def key(p):
    d=.09;t=tt(d);x=band(nz(d),900,6500);x/=np.abs(x).max();return x*np.exp(-t*85)+.8*np.sin(2*np.pi*p*t)*np.exp(-t*48)
for i in range(10):put(key(130+rg.rand()*30),57+2*i,.62 if i<9 else .9,(i-4.5)*.1);put(boom(95,50,.18),57+2*i,.30 if i<9 else .7)
# window opens, then through the letter
for f in(78,83):x=band(nz(.07),2500,9000);put(x/np.abs(x).max()*np.exp(-tt(.07)*40),f,.22)
d=.80;t=tt(d);w=np.zeros(len(t));n=nz(d)
for a,b,lo,hi in((0,.35,150,900),(.25,.6,400,2600),(.5,.8,900,7000)):
    e=np.clip(1-np.abs((t-(a+b)/2)/((b-a)/2+.12)),0,1);w+=band(n,lo,hi)/np.std(band(n,lo,hi))*e
put(w*(t/d)**1.8,84,.17);put(np.sin(2*np.pi*np.cumsum(50+190*(t/d)**3)/SR)*(t/d)**2,84,.3);put(boom(85,30,1.3),103,.95)
# the platform: tunnel air, failing tube
i0=int(78/24*SR);t=T[i0:]-T[i0];e=np.clip(t/.9,.06,1);air=band(rg.randn(len(t)),40,260);M[i0:]+=(air/np.std(air)*.030*e)[:,None]
bz=sum(np.sign(np.sin(2*np.pi*50*h*t+h))/h for h in(2,4,6));bz=band(bz,180,5200);on=np.ones(len(t))
for a,b in((76,78),(80,84),(92,94),(118,120)):on[max(0,int((a-78)/24*SR)):max(0,int((b-78)/24*SR))]=.06
M[i0:]+=(bz*.022*e*on)[:,None]*np.array([.8,1.1])
dr=tt(.5);put(np.sin(2*np.pi*(880+500*np.exp(-dr*60))*dr)*np.exp(-dr*16),112,.10,.6)
# tunnel reverb
ir=np.stack([band(nz(1.9),180,3800)*np.exp(-tt(1.9)*3.1) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));L=N+len(ir)
wet=np.stack([irfft(rfft(M[:,c],L)*rfft(ir[:,c],L),L)[:N] for c in(0,1)],1);wg=np.where((T>51.6/24)&(T<57/24),.10,.26)[:,None];M=M+wet*wg
M*=np.minimum(1,(N-np.arange(N))/(.05*SR))[:,None];M=np.tanh(M/np.abs(M).max()*1.7);M*=.89/np.abs(M).max()
w=wave.open('hook.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((M*32767).astype('<i2').tobytes());w.close()
