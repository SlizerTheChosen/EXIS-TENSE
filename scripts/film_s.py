"""The score and the sound effects. Everything here is synthesized. One melody belongs to her: it stops one note short every time, until the last shot."""
import numpy as np,wave,math;from numpy.fft import rfft,irfft;from film_t import *;import whisp,os
_f=__file__
SR=48000;fr=SR/24;Ns=int(N*fr);M=np.zeros((Ns+SR*4,2));V=np.zeros_like(M);HB=np.zeros_like(M);WB=np.zeros_like(M);BUS=[M];rg=np.random.RandomState(21)
def band(x,a,b):
    X=rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X*=1/(1+(a/np.maximum(f,1))**6)/(1+(f/b)**6);return irfft(X,len(x))
tt=lambda d:np.arange(int(d*SR))/SR;unit=lambda x:x/(np.abs(x).max()+1e-9);std=lambda x:x/x.std()
A=lambda n,f=0:AT[n]+out(n,f)
def put(x,f,g=1.,pan=0.,wet=.25):
    i=int(f*fr)
    if i<0:x=x[-i:];i=0
    if x.ndim==1:x=np.stack([x*math.sqrt(1-pan),x*math.sqrt(1+pan)],1)
    x=x[:len(M)-i]*g;B=BUS[0];B[i:i+len(x)]+=x;V[i:i+len(x)]+=x*wet
def hit(*a,**k):
    b=BUS[0];BUS[0]=HB;put(*a,**k);BUS[0]=b
def env(d,a,r):t=tt(d);return np.clip(t/max(a,1e-4),0,1)**1.5*np.clip((d-t)/max(r,1e-4),0,1)**1.5
def bed(f0,f1,lo,hi,g,a=.3,r=.3,wet=.2,mod=None):
    d=(f1-f0)/24;e=env(d,a,r);e=e*mod(tt(d)) if mod else e;put(np.stack([std(band(rg.randn(len(e)),lo,hi))*e for _ in(0,1)],1),f0,g,0,wet)
def saw(q,n,ph,br):                                     # a bowed string, built from its overtones; br is how hard it is played
    t=np.arange(n)/SR;v=2*np.pi*(q*t+q*.0022/5.1*np.sin(2*np.pi*5.1*t+ph)*np.clip(t/.8,0,1))+ph;o=np.zeros(n)
    for k in range(1,int(min(26,5200/q))+1):o+=np.sin(k*v+k*ph)/k**(1.22-.22*br)
    return o
def chord(f0,f1,fs,g,a=1.,r=1.,wet=.5,det=.0012):
    f0-=5;f1+=16;a=max(a,.3);r=max(r,.8)
    d=(f1-f0)/24;n=int(d*SR);t=np.arange(n)/SR;e=env(d,a,r)[:n];br=min(1,g/.12);o=np.zeros((n,2))
    for i,q in enumerate(fs):
        w=1/(1+.22*i)
        for sgn,p in((1,-.55),(-1,.55)):
            x=saw(q*(1+sgn*.0021),n,rg.uniform(0,6),br)*w;o[:,0]+=x*math.sqrt(1-p);o[:,1]+=x*math.sqrt(1+p)
    root=min(fs)/2 if min(fs)>70 else min(fs);sub=np.sin(2*np.pi*root*t)+.35*np.sin(4*np.pi*root*t)
    o=o*.40+sub[:,None]*.50;sw=1+.10*np.sin(2*np.pi*.21*t+f0);put(o*(e*sw)[:,None],f0,g*1.15,0,wet*.7)
def cello(f,notes,g=.12,pan=-.15):                       # one line, sliding between its notes
    d=sum(b for _,b in notes)/24;n=int(d*SR);p=np.zeros(n);i=0
    for q,b in notes:j=min(n,i+int(b/24*SR));p[i:j]=q;i=j
    k=int(.09*SR);p=np.convolve(np.pad(p,(k,k),'edge'),np.hanning(2*k+1)/np.hanning(2*k+1).sum(),'valid')[:n];t=np.arange(n)/SR;ph=2*np.pi*np.cumsum(p*(1+.0045*np.sin(2*np.pi*5.3*t)*np.clip(t/.6,0,1)))/SR
    o=sum(np.sin(h*ph)/h**1.1 for h in range(1,20));put(band(o,60,5000)*env(d,.25,.7)[:n],f,g*.6,pan,.55)
def drive(f0,f1,notes,g0,g1,step=5.7,kick=True):         # low strings hammering eighths, and a drum on every other one
    n=int((f1-f0)/step)
    for i in range(n):
        u=i/max(1,n-1);g=g0+(g1-g0)*u;q=notes[(i//4)%len(notes)]*(1 if i%4!=3 else 1.5);m=int(.22*SR);x=saw(q,m,i*1.3,.9)*np.exp(-np.arange(m)/SR*13)*(1-np.exp(-np.arange(m)/SR/.004));put(x,f0+i*step,g*(1.25 if i%4==0 else .8),(-.3,.3)[i%2],.12)
        if kick and i%2==0:put(boom(105,42,.38),f0+i*step,g*2.6,0,.15)
def boom(a,b,d):t=tt(d);return np.sin(2*np.pi*(b*t+(a-b)*(1-np.exp(-t*14))/14))*np.exp(-t*4.4/d)
def box(p,d=1.6):d=d*1.2;t=tt(d);p=p/2;return (np.sin(2*np.pi*p*t)+.60*np.sin(2*np.pi*p*2.001*t)*np.exp(-t*3)+.34*np.sin(2*np.pi*p*3.003*t)*np.exp(-t*5)+.20*np.sin(2*np.pi*p*4.01*t)*np.exp(-t*8)+.05*band(rg.randn(len(t)),200,1500)*np.exp(-t*60))*np.exp(-t*1.9)*(1-np.exp(-t/.007))*np.clip((d-t)/.1,0,1)
def heart(f,g=.4):
    for o,k in((0,1),(4.2,.6)):t=tt(.35);put(np.sin(2*np.pi*(40*t+30*(1-np.exp(-t*30))/30))*np.exp(-t*13),f+o,g*k,0,.1)
def tick(f,p=1200,g=.08,pan=0):t=tt(.06);put(np.sin(2*np.pi*p*.5*t)*np.exp(-t*80)*(1-np.exp(-t/.003))+.25*band(rg.randn(len(t)),600,2600)*np.exp(-t*160),f,g,pan,.15)
def key(f,g=.3):t=tt(.09);hit(unit(band(rg.randn(len(t)),900,6000)*np.exp(-t*90))+.7*np.sin(2*np.pi*170*t)*np.exp(-t*60),f,g,-.05,.15)
THEME=[587.33,880.,783.99,659.26,739.99]              # and the note that is missing is 1174.66
def theme(f,n=5,sp=9,g=.16,wet=.6,oct=1.):
    for i in range(n):put(box(THEME[i]*oct),f+i*sp,g,(-.3,.2,-.1,.3,0)[i],wet)
def whisper(*a,**k):return
def _w(f0,f1,g,voices=1,rate=4.6):
    d=(f1-f0)/24
    for v in range(voices):
        n=int(d*SR);x=rg.randn(n);y=np.zeros(n);t=0.;pan=rg.uniform(-.95,.95) if voices>1 else rg.choice([-.8,.8])
        while t<d-.05:
            l=rg.uniform(.07,.20);i,j=int(t*SR),min(n,int((t+l)*SR))
            if j-i>600:
                F1,F2=((730,1090),(270,2290),(300,870),(530,1840),(570,840))[rg.randint(5)];s=rg.randn(j-i);w=np.sin(np.pi*np.arange(j-i)/(j-i))**.8;y[i:j]+=(unit(band(s,F1*.8,F1*1.25))*.6+unit(band(s,F2*.88,F2*1.13))+.35*(rg.rand()<.35)*unit(band(s,4200,8200)))*w*rg.uniform(.5,1)
            t+=l*.92+(rg.uniform(.15,.5) if rg.rand()<.16 else 0)
        put(y*env(d,.25*d if voices>2 else .08,.12),f0,g,pan,.45)
def soft(x,db,f0=1800.):                                # a slope down from f0, db deep two octaves up
    X=rfft(x);f=np.fft.rfftfreq(len(x),1/SR);o=np.clip(np.log2(np.maximum(f,1)/f0),0,None);return irfft(X*10**(np.minimum(o*.5,1.6)*db/20),len(x))
def lay(name,shot,f0=0,f1=None,g=1.):
    w=wave.open(name,'rb');x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.;x=np.stack([soft(x[:,c],-1.5) for c in(0,1)],1);a=int(f0*fr);b=int((f1 or 1e6)*fr);x=x[a:b].copy();k=int(.02*SR);x[:k]*=np.linspace(0,1,k)[:,None];x[-k:]*=np.linspace(1,0,k)[:,None];r=np.sqrt((x**2).mean());i=int(AT[shot]*fr)+0;M[i:i+len(x)]+=x*g*min(1.5,.15/r);n=int(.8*SR);tail=x[-n:][::-1]*(np.linspace(1,0,min(n,len(x)))**2)[:,None]*.35;tail[:k]*=np.linspace(0,1,k)[:,None];M[i+len(x):i+len(x)+len(tail)]+=tail*g*min(1.5,.15/r)
def retime(script,shot,wav):
    m=np.array(MAP[shot]);k=np.arange(len(m)+1);inv=np.r_[[out_inv(shot,i) for i in range(len(m)+1)]]
    src=open(script).read().replace("Ns=int(N/24*SR)","Ns=int(%d/24*SR)"%len(m)).replace("T*24","_inv(T*24)").replace("int(fr/24*SR)","int(max(0,_o(fr))/24*SR)").replace("'%s'"%wav,"'rt_%s'"%wav)
    exec(compile(src,script,'exec'),{'__name__':'__main__','__file__':script,'_inv':lambda v:np.interp(v,k,inv),'_o':lambda f:out(shot,f)})
def out_inv(shot,i):
    m=MAP[shot]
    if i>=len(m):return m[-1]+1
    a=m.index(m[i]);c=m.count(m[i]);return m[i]+(i-a)/c
for sc,sh,wv in(('dts_s.py','dots','dots.wav'),('cnt_s.py','count','count.wav'),('trn_s.py','train','train.wav'),('run_s.py','chase','chase.wav')):retime(sc,sh,wv)
# --- the station
def hum(f0,f1,g=1.):
    d=(f1-f0)/24;t=tt(d);f0-=10;d=(f1+12-f0)/24;t=tt(d);e=env(d,.6,.7);put((np.sin(2*np.pi*100*t)*.020+np.sin(2*np.pi*200*t)*.013+np.sin(2*np.pi*300*t)*.004)*e*(1+.25*(std(band(rg.randn(len(t)),2,9)))*.3),f0,g);bed(f0,f1,40,240,.030*g);bed(f0,f1,500,1800,.006*g)
bed(-20,N+40,45,420,.022,1.,2.);bed(-20,N+40,420,2600,.006,1.,2.)           # the tunnel itself. it is always there
lay('hook.wav','hook')
hum(A('waitA')-6,A('memory')+6);hum(A('waitB'),A('memory'),.4)
for f,g in((20,.12),(120,.10)):t=tt(.4);put(.5*np.sin(2*np.pi*(380*t+250*(1-np.exp(-t*12))*t*.4))*np.exp(-t*30)*(1-np.exp(-t/.004)),A('waitA',f),g,.5,.9)
for i in range(9):hit(boom(95,60,.10),A('waitA',8+i*12),.10,-.2,.5)                # his heel on the slab
whisper(A('waitA',60),A('waitA',102),.030)
chord(A('waitB'),A('memory',4),(73.4,110,146.8,174.6),.085,1.2,.2)
# --- the memory
def rain(f0,f1,g=1.):
    bed(f0-4,f1+14,900,7500,.040*g,.5,.8);bed(f0-4,f1+14,250,900,.022*g,.5,.8)
    for i in range(int((f1-f0)*1.6)):t=tt(.03);put(np.sin(2*np.pi*rg.uniform(1400,4200)*t)*np.exp(-t*190),rg.uniform(f0,f1),.045*g*rg.rand(),rg.uniform(-.9,.9),.3)
rain(A('promise')-14,A('waitA')+5);theme(A('promise',8),5,15,.17);chord(A('promise'),A('promise',104),(146.8,220,277.2,370),.075,.5,1.6);chord(A('promise',92),A('waitA'),(146.8,174.6),.05,1.,.4)
rain(A('memory')-14,A('dots')+5);theme(A('memory',2),3,14,.13);chord(A('memory',24),A('dots'),(155.6,164.8,233,466),.075,1.4,.03)
whisper(A('memory',36),A('dots'),.06,3)
lay('rt_dots.wav','dots');lay('rt_count.wav','count')
# --- the train that is not for him
bed(A('arrive'),A('train')+4,30,160,.12,1.9,.1);bed(A('arrive'),A('train')+2,300,2600,.055,2.2,.05);chord(A('arrive'),A('train'),(146.8,220,293.7,370,440),.075,1.6,.05);theme(A('arrive',6),4,9,.17)
t=tt(1.3);put(sum(np.sin(2*np.pi*q*t) for q in(311,370,466))*env(1.3,.05,.5),A('arrive',20),.05,.3,.9)
lay('rt_train.wav','train',0,None,1.05)
hum(A('doors'),A('loop'),.6);JD=A('doors')
x=band(rg.randn(int(.8*SR)),1200,8000);hit(unit(x)*np.exp(-tt(.8)*5),JD-1,.30,0,.4);bed(JD,JD+13,90,520,.13,.05,.12);hit(boom(120,45,.7),JD+14,.60,0,.6)
for f in(20,36,50,63,74):heart(A('doors',f),.42)
hf=24/(2*2.62)
for i in range(26):
    f=i*hf
    if f<120:x=band(rg.randn(int(.07*SR)),300,4200);hit(.7*unit(x)*np.exp(-tt(.07)*55)+.8*boom(150,55,.07),A('loop',f),.62,(-1)**i*.25,.4)
    if i%2==0 and f<118:x=band(rg.randn(int(.24*SR)),450,3400);put(unit(x)*np.sin(np.pi*tt(.24)/.24)**1.5,A('loop',f+2),.13,0,.2)
chord(A('loop'),A('chase'),(73.4,77.8,110,116.5),.085,3.5,.05);bed(A('loop'),A('chase'),300,2500,.05,4,.05);whisper(A('loop',40),A('chase'),.05,4)
lay('rt_chase.wav','chase');whisper(A('chase'),A('undraw'),.05,6)
# --- it un-draws
for i in range(60):x=band(rg.randn(int(.10*SR)),1400,7500);put(unit(x)*np.sin(np.pi*tt(.10)/.10),A('undraw',66*rg.rand()**.8),.10,rg.uniform(-.9,.9),.3)
bed(A('undraw'),A('found')+18,60,400,.13,1.8,.8);chord(A('undraw'),A('found'),(69.3,73.4,103.8,110,155.6,164.8),.10,2.2,.02);whisper(A('undraw'),A('found'),.085,14)
for i in range(9):heart(A('undraw',4+i*7.6-i*i*.12),.5+.03*i)
# --- text
hb=[(6,.7),(26,.6),(47,.55),(69,.5),(92,.42),(118,.36)]
for f,g in hb:heart(A('found',f),g)
bed(A('found',18),A('found',88),1800,6500,.022,1.,1.);chord(A('found')-10,A('gone',10),(73.4,110),.085,.4,1.)
for i in range(38):key(A('found',88+i*1.5),.085)
hit(boom(70,34,1.6),A('found',140),.55,0,.8)                                      # None. and the heart stops
rain(A('gone')-14,A('smile')+6,.95);chord(A('gone',30),A('smile'),(146.8,174.6,220),.055,1.2,.3)
for i in range(30):key(A('smile',4+i*1.1),.07)
S1=A('smile',50)
for i in range(0,18,3):t=tt(.5);p=293.7*2**([0,2,4,7,9,12,14,16,19][min(8,i//2)]/12);put(np.sin(2*np.pi*p*t)*np.exp(-t*8),S1+i*1.9,.05,-.3+i*.03,.6)
chord(S1-6,A('smile',160),(73.4,146.8,220,277.2,370,554.4),.115,1.6,2.);theme(A('smile',84),5,10,.17,.7)
bed(A('smile',138),A('smile',200),1500,5500,.014,1.,.8);chord(A('return',-10),A('again',10),(73.4,146.8,220),.075,.5,1.);chord(A('smile',112),A('return',6),(146.8,220,277.2,370),.075,1.,1.6);put(box(587.33,1.6),A('smile',189),.20,0,.8)
lay('end.wav','return',0,78)
# --- the same minute again, and then a different one
hum(A('again')-4,A('player',40),.9)
for f in(10,38):heart(A('again',f),.2)
t=tt(1.9);put(sum(np.sin(2*np.pi*q*t+i)*(1+.5*np.sin(2*np.pi*7*t)) for i,q in enumerate((220,330,441)))*env(1.9,.5,.5),A('choice',4),.022,-.2,.4)
for f in(22,40,):heart(A('choice',f),.30)
chord(A('choice',98),A('board',4),(146.8,220,293.7),.07,2.,.4)
for i,(a_,b_) in enumerate(((100,106),(109,117),(121,138),(141,157))):                                                               # finger on glass
    d=(b_-a_)/24;t=tt(d);w=.35*np.sin(2*np.pi*((420+40*i)*t+90*np.sin(np.pi*t/d)/np.pi*d))*(.6+.4*np.sin(2*np.pi*31*t));hit((w*.5+.6*unit(band(rg.randn(len(t)),900,3000)))*env(d,.03,.05),A('choice',a_),.17,-.15,.5)
for f in(4,5.5,7,9):hit(unit(band(rg.randn(2400),1500,9000)),A('board',f),.10)
for i in range(22):t=tt(.03);hit(unit(band(rg.randn(len(t)),900,5000))*np.exp(-t*160),A('board',8+i*.42),.30,.2,.3)                 # the board turns over
put(box(880,1.4),A('board',14),.16,0,.7);put(box(1174.7,1.6),A('board',20),.16,0,.7)
theme(A('turn',2),4,11,.17,.7);chord(A('turn'),A('you',20),(146.8,220,277.2),.07,.8,1.)
put(box(1174.66,3.6),A('you',8),.30,0,.8);put(box(587.33,3.6),A('you',8),.26,0,.8)                                                     # the note she never sang
chord(A('you'),A('player',44),(73.4,146.8,220,277.2,370,440),.045,1.2,1.4)
for f in(4,26,48):heart(A('you',f),.34)
hit(boom(90,48,.5),A('you',56),.65,0,.5);x=band(rg.randn(int(.12*SR)),200,1800);hit(unit(x)*np.exp(-tt(.12)*40),A('you',56),.24,0,.4);t=tt(.35);put(np.sin(2*np.pi*(820*t+300*t*t))*env(.35,.05,.2),A('you',58),.03,.1,.5)
# ===== sound effects =====
chord(A('waitA',10),A('waitB',4),(73.4,110,174.6),.085,1.2,.8);chord(A('again',2),A('choice',10),(73.4,110,174.6),.085,.6,.6)
chord(A('dots',2),A('dots',88),(73.4,110,146.8,233.1),.060,1.2,.2);chord(A('count',50),A('count',146),(146.8,220,293.7,370),.065,1.2,1.2)
drive(A('train',4),A('train',70),(73.4,73.4,69.3,87.3),.05,.09,5.7)
chord(A('train',72),A('doors',6),(69.3,103.8,155.6,207.7),.075,.3,.8);chord(A('doors',6),A('loop'),(73.4,77.8,110),.055,1.,.05)
drive(A('loop'),A('chase'),(73.4,73.4,87.3,77.8),.30,.36,5.7);drive(A('chase'),A('undraw'),(73.4,87.3,98,103.8),.24,.27,5.7);chord(A('chase'),A('undraw'),(146.8,174.6,220,293.7),.13,1.5,.05)
cello(A('gone',2),[(220,22),(207.7,16),(174.6,22),(164.8,16),(146.8,50)],.15)
chord(A('choice',4),A('choice',58),(73.4,110,146.8),.085,1.,.05);chord(A('choice',62),A('board'),(73.4,110,146.8,220),.080,1.5,.4);drive(A('choice',66),A('board'),(73.4,87.3),.03,.06,11.4,False)
chord(A('gone',100),A('smile',62),(73.4,110,146.8,174.6),.07,1.5,1.);cello(A('smile',66),[(293.7,30),(370,26),(440,30),(370,24),(293.7,40)],.09,.2)
chord(A('hook',20),A('promise',10),(73.4,110,146.8),.13,1.2,1.);chord(A('count',120),A('train',10),(73.4,110,146.8,220),.10,1.,.8);bed(A('hook',60),A('promise',10),60,600,.05,.8,.8)
BUS[0]=HB
def swish(f,d,lo,hi,g,p0=0,p1=0,wet=.3):
    n=int(d*SR);t=np.arange(n)/n;x=unit(band(rg.randn(n),lo,hi))*np.sin(np.pi*t)**2;p=p0+(p1-p0)*t;put(np.stack([x*np.sqrt(1-p),x*np.sqrt(1+p)],1),f,g,0,wet)
def rip(f,d,g,pan=0):
    n=int(d*SR);x=band(rg.randn(n),900,8500);c=np.zeros(n);k=rg.randint(0,n,int(d*150));c[k]=rg.rand(len(k));c=np.convolve(c,np.exp(-np.arange(int(.012*SR))/(.003*SR)),'same');put(unit(x*c)*np.sin(np.pi*np.arange(n)/n)**.5,f,g,pan,.3)
def beads(f0,f1,n,g,bounce=True,lo=1900,hi=6200,sp=.7):
    n=n//3;lo=lo*.5;hi=hi*.42;g=g*.8
    for i in range(n):
        f=f0+(f1-f0)*rg.beta(1.6,2.2);p=rg.uniform(lo,hi);pan=rg.uniform(-sp,sp);dt=rg.uniform(3.,5.);a=g*rg.uniform(.4,1)
        for k in range(2 if bounce else 1):
            t=tt(.05);put((np.sin(2*np.pi*p*t)+.4*np.sin(2*np.pi*p*2.3*t))*np.exp(-t*130),f,a*.55**k,pan,.35);f+=dt*.62**k
def scratch(f0,f1,g,rate=9,pan=0):
    d=(f1-f0)/24;t=tt(d);put(unit(band(rg.randn(len(t)),2300,7600))*np.clip(np.sin(2*np.pi*rate*t+2*np.sin(2*np.pi*1.3*t)),0,1)**.6*env(d,.05,.1),f0,g,pan,.2)
def zap(f,g=.12,d=.12):t=tt(d);put(np.sign(np.sin(2*np.pi*100*t))*unit(band(rg.randn(len(t)),1200,7000))*np.exp(-t*18),f,g,.2,.4)
def voice(f0,f1,g,base=118,wet=.9,tel=True):       # a tannoy: the tune of speech without the words
    d=(f1-f0)/24;n=int(d*SR);y=np.zeros(n);t=0.
    while t<d-.12:
        l=rg.uniform(.10,.22);i=int(t*SR);j=min(n,i+int(l*SR));T_=np.arange(j-i)/SR;p=base*(1.12-.22*t/d+rg.uniform(-.05,.07));sw=2*((p*T_)%1)-1+.15*rg.randn(j-i);F1,F2=((660,1720),(300,2200),(520,1190),(440,1020),(400,1900))[rg.randint(5)];w=np.sin(np.pi*np.arange(j-i)/(j-i))**.6;y[i:j]+=(unit(band(sw,F1*.75,F1*1.3))+.7*unit(band(sw,F2*.85,F2*1.15)))*w;t+=l*.95+(rg.uniform(.12,.3) if rg.rand()<.2 else 0)
    if tel:y=np.tanh(2.2*band(y,420,2600))
    put(unit(y),f0,g,.35,wet)
def cloth(f,g=.10,d=.35,pan=0):swish(f,d,500,3800,g,pan,pan,.15)
def shoe(f,g=.3,pan=0):x=band(rg.randn(int(.07*SR)),260,3000);put(unit(x)*np.exp(-tt(.07)*60)+.7*boom(140,60,.07),f,g,pan,.5)
def splash(f,g=.18,pan=0):x=band(rg.randn(int(.22*SR)),700,6000);put(unit(x)*np.exp(-tt(.22)*16),f,g,pan,.2)
# opening
rip(A('hook',2),1.6,.16,-.2);swish(A('hook',88),.7,200,3000,.20,-.3,.4)
# the promise: rain on cloth, her boots walking off to the right
bed(A('promise'),A('promise',92),300,1400,.030,.1,.6);
for i in range(90):t=tt(.05);put(np.sin(2*np.pi*rg.uniform(240,520)*t)*np.exp(-t*90),A('promise',rg.uniform(0,92)),.05*rg.rand(),rg.uniform(-.1,.5),.1)     # drops on the umbrella
cloth(A('promise',74),.14,.5,.2)
for i in range(6):splash(A('promise',84+i*7.7),.34*.84**i,min(.95,.2+.15*i));shoe(A('promise',84+i*7.7),.34*.84**i,min(.95,.2+.15*i))
cloth(A('promise',98),.12,.45,-.1)
# the platform
cloth(A('waitA',42),.05,.4);swish(A('waitA'),2.2,60,320,.10,-.6,.6,.8)
cloth(A('waitB',10),.05);cloth(A('waitB',46),.05)
# dots
swish(A('dots',88),.28,700,5000,.45,.2,-.7);put(boom(160,60,.25),A('dots',90),.40,-.1,.4);rip(A('dots',90),.35,.10);beads(A('dots',108),A('dots',134),70,.055)
# count
for u in(8,18,28,38,48):tick(A('count',u-1),620,.34,-.4);put(box(440*2**(min(4,(8,18,28,38,48).index(u))*2/12),.35),A('count',u-1),.10,-.4,.3);cloth(A('count',u-2),.05,.15,-.4)
swish(A('count',64),.4,300,2400,.12,-.4,.3)
# train
swish(A('train',18),1.9,300,1700,.12,.2,.2,.7)
for i in range(12):put(boom(110,50,.12),A('train',2+i*4.6-i*i*-.05),.22,(-1)**i*.5,.3)
for f in(70,73,76,82):put(boom(170,70,.18),A('train',f),.34,(-.7,-.3,.3,.7)[(70,73,76,82).index(f)],.6);cloth(A('train',f),.12,.12)
for f in(94,98,102):put(boom(80,34,.5),A('train',f),.42,0,.6);zap(A('train',f),.16)
# doors: somebody started to draw it
scratch(A('doors',2),A('doors',16),.075,8,-.3);scratch(A('doors',17),A('doors',30),.065,11,-.1);shoe(A('doors',29),.30);shoe(A('doors',37),.28);cloth(A('doors',27),.10)
# loop: a rush of air past each of him
for f in(44,64,88,112):swish(A('loop',f-6),.55,150,1500,.24,-.8,.8,.5)
# his colour, his shadow
rip(A('chase',8),1.5,.17,.2);rip(A('chase',26),1.0,.15,-.3);swish(A('chase',78),1.1,60,420,.40,0,.6,.7);swish(A('chase',84),.9,1200,6000,.05,0,.8,.8)
# rubbed out
for i in range(9):swish(A('undraw',4+i*6.2),.24,900,4200,.17,(-1)**i*.6,(-1)**i*-.6,.25)
# threads
for i in range(7):swish(A('found',20+i*8.5),.4,2600,8500,.035,rg.uniform(-.6,0),rg.uniform(0,.6),.6)
swish(A('found',84),1.1,1500,7000,.06,.4,-.6,.6);swish(A('smile',2),1.,1500,7000,.05,-.2,-.6,.6)
# she comes apart
swish(A('gone',38),1.5,2500,9000,.07,-.3,.3,.7);beads(A('gone',46),A('gone',82),150,.060,True,1700,7200)
swish(A('gone',73),.8,200,1500,.12,.1,-.1,.3);x=band(rg.randn(int(.22*SR)),120,1400);put(unit(x)*np.exp(-tt(.22)*22),A('gone',110),.36,0,.6);splash(A('gone',110),.24);put(boom(130,60,.2),A('gone',110),.3,0,.4)
for i in range(4):tick(A('gone',111+i*2.4),520-40*i,.12*.6**i)
# back again
beads(A('return',30),A('return',58),60,.030,False,1100,4200)
# the choice
cloth(A('choice',34),.13,.5,-.2);cloth(A('choice',48),.08,.3,-.2);t=tt(.7);put((np.sin(2*np.pi*(1500*t+700*t*t))*.4+unit(band(rg.randn(len(t)),1800,7500)))*env(.7,.08,.25),A('choice',50),.13,-.1,.5);beads(A('choice',52),A('choice',80),130,.060)
put(boom(65,36,.8),A('choice',66),.30,0,.6)
cloth(A('choice',90),.09,.4,-.2);cloth(A('turn',2),.20,.8,.1);shoe(A('turn',6),.30,.1);shoe(A('turn',17),.28,.2);shoe(A('turn',27),.22,.2)
t=tt(.7);put(unit(band(rg.randn(len(t)),500,3200))*np.sin(np.pi*t/.7)**2,A('turn',34),.10,.1,.2)                                         # he breathes in
cloth(A('you',22),.12,.6)
# --- the joins, on the frame they are drawn
for n,(k_,K_) in JOIN.items():
    f=AT[n]
    if k_=='dots':
        swish(f-3,(K_+6)/24,1200,7000,.20,-.7,.7,.3)
        for i in range(12):t=tt(.018);put(unit(band(rg.randn(len(t)),700,3200))*np.exp(-t*300),f+K_*rg.beta(2,2),.07,-.8+1.6*i/34,.15)
    if k_=='ink':swish(f-6,(K_+16)/24,180,1500,.20,-.3,.3,.8)
    if k_=='lamp':
        for q,g in((1,.30),(3,.34),(5,.22),(6,.26)):put(boom(180,90,.05),f+q,g*.5,.1,.5);put(np.sin(2*np.pi*100*tt(.10))*np.exp(-tt(.10)*20)+.4*unit(band(rg.randn(int(.10*SR)),400,2600))*np.exp(-tt(.10)*45),f+q,g*.5,.1,.5)
    if k_=='light':swish(f-9,.8,200,3500,.34,.8,-.8,.5);put(boom(95,34,.9),f,.60,0,.6)
    if k_=='whip':swish(f-3,.45,250,3800,.50,.8,-.8,.3);put(boom(150,50,.3),f+3,.45,0,.4)
# --- his world is a video
P_=lambda f:AT['player']+f
swish(P_(2),1.4,70,700,.40,-.2,.2,.7);put(boom(70,34,1.1),P_(4),.42,0,.8);swish(P_(28),.7,2600,8500,.05,-.2,.3,.6);cloth(P_(34),.10,.4,-.2);key(P_(24),.16)
for i,f in enumerate(range(50,162,12)):t=tt(.05);put((np.sin(2*np.pi*(520 if i%2 else 430)*t)*np.exp(-t*90)+.35*unit(band(rg.randn(len(t)),600,2600))*np.exp(-t*200)),P_(f),.07+.010*i,.35,.35)       # the bar, running out
for f in(60,84,107,129,150):heart(P_(f),.42)
cloth(P_(108),.08,.3);cloth(P_(146),.20,.65,.4);key(P_(161),.42)
# --- and he drags it back. what is heard is this film, backwards, at the speed his hand moves
import pl_t
SRC=(M+HB)[:Ns].copy();G0,G1=pl_t.DRAG;gl=int(.075*SR);wn=np.hanning(gl)[:,None];t_=G0
while t_<G1:
    c=int(pl_t.prog(t_)*N*fr);sp=abs(pl_t.prog(t_+.5)-pl_t.prog(t_-.5))*N;rt=1+min(1.4,sp/22);n_=int(gl*rt);c=min(max(0,c),Ns-n_-1);x=SRC[c:c+n_][::-1];x=np.stack([np.interp(np.linspace(0,n_-1,gl),np.arange(n_),x[:,k]) for k in(0,1)],1)
    q=np.sqrt((x**2).mean())+.02;pan=.55-1.1*(1-(pl_t.prog(t_)-pl_t.P1)/(pl_t.P0-pl_t.P1));x=x*wn*(.13/q)*np.array([math.sqrt(1-pan),math.sqrt(1+pan)])*min(1,sp/3+.15);put(x,P_(t_),.85,0,.12);t_+=.45
put(boom(120,40,.9),P_(G1),.55,-.5,.8);key(P_(G1+3),.30)
cloth(P_(246),.20,.8);shoe(P_(252),.26);shoe(P_(262),.22);swish(P_(266),1.,2500,9000,.08,-.1,.1,.7);beads(P_(268),P_(288),70,.05)
key(P_(282),.40);swish(P_(284),1.0,150,2200,.16,0,0,.6)
BUS[0]=M
rain(P_(G1)-6,AT['last']+184,.95)
theme(P_(G1+6),3,13,.17);chord(P_(196),P_(G1+4),(73.4,110,146.8,155.6),.06,1.2,.1);chord(P_(48),P_(160),(73.4,77.8,146.8),.05,1.5,.3);drive(P_(G0),P_(G1),(73.4,87.3,98,110),.06,.12,5.7);chord(P_(G0+20),P_(G1+2),(146.8,220,293.7,440),.10,1.5,.05);chord(P_(G1),AT['last']+40,(146.8,220,277.2,370),.07,.8,1.6)
# --- every time. and this time the tune is allowed to finish
Q_=AT['last'];theme(Q_+30,5,18,.20,.8);chord(Q_+20,Q_+134,(146.8,196,246.9,370),.055,1.2,1.);put(box(1174.66,4.2),Q_+130,.24,0,1.);put(box(587.33,4.2),Q_+130,.22,0,1.);put(box(293.66,4.),Q_+130,.16,0,1.);chord(Q_+128,N+20,(73.4,146.8,220,277.2,370,440),.060,.8,3.2)
BUS[0]=HB
for f in(196,210):key(Q_+f,.10)
cloth(Q_+84,.06,.4,.2)
# ===== voices around the head =====
BUS[0]=WB
WG=float(os.environ.get('WG','1.6'))
def around(x,f,az0,az1,g,far=0.,wet=.35):
    """az in degrees: 0 front, 90 right, 180 behind. Each ear gets its own time, level and tone."""
    n=len(x)+200;t=np.arange(n);az=np.radians(az0+(az1-az0)*t/n);s_=np.sin(az);bk=np.clip(-np.cos(az),0,1).mean();x=band(np.r_[x,np.zeros(200)],140,9000-4200*bk-2500*far);dull=band(x,140,2300);o=np.zeros((n,2))
    for c,sg in((0,-1),(1,1)):
        lat=sg*s_;d=np.clip(-lat,0,1);idx=t-d*.00066*SR;near=np.interp(idx,t,x);sh=np.interp(idx,t,dull);o[:,c]=(near*(1-d*.85)+sh*d*.75)*(1-.55*d)
    if os.environ.get('NOWH'):return
    put(o*(1-.45*far),f,g*WG,0,wet+far*.6)
HE=['one minute','she is late','you are still here','not real','count again','look closer','do not look','who drew you','she is not coming','how long','wait','stay','nobody','turn around','that is not skin','again','it is only text','they can see you','where is her face','you forgot her']
SHE=['wait for me','the last train','wait for me','I will be there','do you remember me','look at me']
VB={}
def vox(t,fem=False):
    k=(t,fem,rg.randint(3))
    if k not in VB:
        x=whisp.say(t,fem,int(rg.uniform(88,150)),int(rg.uniform(15,65)));x=band(x,320,9000)+2.4*band(x,1900,8000);q=np.sqrt((x**2).mean());x=np.tanh(x/(q*3.2));VB[k]=x/np.abs(x).max()       # more breath, less chest
    return VB[k]
def one(t,shot,f,az0,az1,g=.16,fem=False,far=0.):around(vox(t,fem),A(shot,f),az0,az1,g,far)
def crowd(f0,f1,n,g0,g1,fem=.2):                          # they arrive one by one and close in
    for i in range(n):
        u=((i+rg.rand())/n)**.62;f=f0+(f1-f0)*u;fm=rg.rand()<fem;a=rg.uniform(0,360);x=vox((SHE if fm else HE)[rg.randint(len(SHE) if fm else len(HE))],fm);x=x[:max(2000,int((f1-f)*fr))].copy();k=min(400,len(x));x[-k:]*=np.linspace(1,0,k);around(x,f,a,a+rg.uniform(-120,120),(g0+(g1-g0)*u)*rg.uniform(.7,1.2),(1-u)*.8*rg.rand())
# only where they mean something: the word nobody, and the voices closing in as he is rubbed out to black
one('nobody','doors',45,-60,-75,.17)
crowd(A('undraw',2),A('found')-2,30,.08,.25)      # and then nothing
one('nobody','found',148,70,85,.19)
BUS[0]=M
def follow(X,at,re):
    e=np.abs(X).max(1)[::48];o=np.zeros_like(e);q=0.;a_=1-math.exp(-1/(at*1000));r_=1-math.exp(-1/(re*1000))
    for i,v in enumerate(e):q+=(v-q)*(a_ if v>q else r_);o[i]=q
    return np.interp(np.arange(len(X)),np.arange(len(o))*48,o)
# the run is allowed to be loud, the arrival is not
GN=np.interp(np.arange(len(M))/fr,[AT['arrive']-8,AT['arrive']+12,AT['train']-2,AT['train']+6,AT['loop']-3,AT['loop']+2,AT['found']-1,AT['found']+2],[1,.72,.78,1,1,1.45,1.40,1])
L=2**int(np.ceil(np.log2(len(M)+3*SR)));ir=np.stack([band(rg.randn(int(2.6*SR)),180,4600)*np.exp(-tt(2.6)*2.3) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
RV=np.stack([1.4*irfft(rfft(V[:,c],L)*rfft(ir[:,c],L),L)[:len(M)] for c in(0,1)],1)
def level(X,to,p,lo,hi):
    E_=(X**2).mean(1);C_=np.r_[0,np.cumsum(E_)];w_=SR;i_=np.arange(len(X));g=np.sqrt((C_[np.minimum(len(X),i_+w_//2)]-C_[np.maximum(0,i_-w_//2)])/w_)+1e-4;return X*(np.clip(to/g,lo,hi)**p)[:,None]
M=level(M+.8*RV,.125,.38,.55,2.6);dk=1-.38*np.clip(follow(HB,.006,.14)/.30,0,1);dv=1-.35*np.clip(follow(WB,.02,.20)/.12,0,1)
M=M*GN[:,None]
if os.environ.get('STEMS'):np.savez('stems.npz',M=M[:Ns:8].astype('f4'),H=HB[:Ns:8].astype('f4'),W=WB[:Ns:8].astype('f4'),d=(dk*dv)[:Ns:8].astype('f4'))
M=M*(dk*dv)[:,None]+np.stack([np.tanh(HB[:,c]*1.3)/1.3 for c in(0,1)],1)*1.05+WB*(1-.35*np.clip(follow(HB,.006,.15)/.5,0,1))[:,None]+.25*RV
M=M[:Ns]
for f_,d_,lv in((A('found',140)-8,.26,.50),):
    a_=int(f_*fr);b_=int(a_+d_*SR);k_=int(.10*SR);G_=np.ones(Ns);G_[a_:b_]=lv;G_=np.convolve(G_,np.ones(k_)/k_,'same');G_[:k_]=1;G_[-k_:]=1;M*=G_[:,None]
M=np.stack([soft(M[:,c],1.5,900.) for c in(0,1)],1);M=np.tanh(M*1.25);M*=.86/np.abs(M).max();k=int(.7*SR);M[-k:]*=np.linspace(1,0,k)[:,None]
# ===== the cold open: he grabs the end of the film and winds it back. what is heard is the finished mix, backwards
import op_t as O
FILM=M;On=int(O.N*fr);M=np.zeros((On+SR*3,2));V=np.zeros_like(M);HB=np.zeros_like(M);BUS[0]=HB
bed(0,O.N+30,40,300,.10,.02,1.);xs=sum(np.sin(2*np.pi*q*tt((O.N+20)/24))*a for q,a in((36.7,.6),(73.4,1.),(110,.6),(146.8,.3)));put(xs*env((O.N+20)/24,.05,.8)*np.linspace(.8,1.8,len(xs)),0,.09,0,.2);chord(0,30,(73.4,110,146.8),.05,.05,.5)
for f in(2,14):t=tt(.05);put(np.sin(2*np.pi*(520 if f==2 else 430)*t)*np.exp(-t*90),f,.10,.4,.35)
heart(5,.45);cloth(9,.22,.5,.4);key(21,.36);put(boom(110,42,.5),21,.35,.3,.5)
G0,G1=O.DRAG;gl=int(.075*SR);wn=np.hanning(gl)[:,None];t_=G0
while t_<G1:
    c=int(O.prog(t_)*N*fr);sp=abs(O.prog(t_+.5)-O.prog(t_-.5))*N;rt=1+min(.9,sp/50);n_=int(gl*rt);c=min(max(0,c),Ns-n_-1);x=FILM[c:c+n_][::-1];x=np.stack([np.interp(np.linspace(0,n_-1,gl),np.arange(n_),x[:,k]) for k in(0,1)],1)
    q=np.sqrt((x**2).mean())+.02;pan=.55-1.1*(1-O.prog(t_)/O.P0);put(x*wn*(.12/q)*np.array([math.sqrt(1-pan),math.sqrt(1+pan)])*min(1,sp/4+.15),t_,.8,0,.10);t_+=.45
swish(G0,(G1-G0)/24,120,900,.22,.6,-.6,.3)
put(boom(120,40,.8),G1,.50,-.5,.6);key(G1+2,.22);cloth(G1+3,.14,.5,-.3);key(86,.34);swish(86,.9,120,1500,.24,0,0,.4)
RV=np.stack([1.0*irfft(rfft(V[:,c],L)*rfft(ir[:,c],L),L)[:len(M)] for c in(0,1)],1)
HB=np.stack([soft((HB+.25*RV)[:,c],-9) for c in(0,1)],1);HB=np.tanh(HB);HB*=.66/np.abs(HB).max()
M=np.zeros((On+Ns,2));M[On:]=FILM;M[:len(HB)]+=HB*np.r_[np.ones(On),np.linspace(1,0,len(HB)-On)**2][:,None];FILM_=FILM
w=wave.open(os.environ.get('OUT','film.wav'),'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((M*32767).astype('<i2').tobytes());w.close()
r=np.sqrt((M**2).mean(1));print('len',Ns/SR,'peak',np.abs(M).max());[print('%-9s %5.1fs %6.1f dB'%(n,AT[n]/24,20*np.log10(np.sqrt((FILM_[int(AT[n]*fr):int((AT[n]+b-a)*fr)]**2).mean())+1e-9))) for n,_,a,b in EDIT]
