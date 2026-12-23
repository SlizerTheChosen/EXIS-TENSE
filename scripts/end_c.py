import sys,os,time,numpy as np,cv2;from comic import *;import s1;from end_t import *
from multiprocessing import Pool
W=int(sys.argv[1]);H=W*9//16;S=W/1920;s1.S=S;D='cache/en%d'%W;x,y=coords(H,W);AMB=np.array([1.,.52,.12],f32);LW=2.6 if S>.6 else 1.8
def ld(f):
    fn=D+'/%04d.npz'%f;t0=time.time()
    while not os.path.exists(fn):
        time.sleep(1)
        if time.time()-t0>2400:raise SystemExit('no layers')
    Z=np.load(fn);R={k:Z[k].astype(f32) for k in('rgb','z','n','p')};R['id']=Z['id'].astype(np.int32);return R
PT=26*S;A_=.42;ca,sa=math.cos(A_),math.sin(A_)
def lattice():
    m=int(W/PT)+4;i,j=np.meshgrid(np.arange(-m,m+1),np.arange(-m,m+1));u,v=i.ravel()*PT,j.ravel()*PT;px=ca*u+sa*v+W/2;py=-sa*u+ca*v+H/2;k=(px>-PT)&(px<W+PT)&(py>-PT)&(py<H+PT);return px[k],py[k]
LX,LY=lattice()
def frame(f):
    if len(sys.argv)<3 and os.path.exists('out/en/%04d.jpg'%f):return f
    R=ld(src(f));al,ee=eyes(R,s1.tiles(R),2.6);I=R['id'];man=(I>0)&(I<20);R2=dict(R);R2['z']=np.where(man,np.minimum(R['z'],.6),R['z']);r=np.hypot(x/W-.5,(y/H-.5)*H/W)
    col,*_=paint(R2,exp=.64,pitch=10*S,alb=al,dens=.10,fog=(.008,.060,.078),glow=.8,mis=(.8+6*sm(.2,.6,r))*S,lw=LW,noedge=ee*.85);col=col*(np.abs(R['p']).sum(-1)>0)[...,None]
    if f<74:                                 # one dot, a second, then a print of dots spreading, then the dots close up into the picture
        d=np.hypot(LX-W/2,LY-H/2)/(W*.58);an=np.arctan2(LY-H/2,LX-W/2);q=hsh(np.round(LX/S).astype(f32),np.round(LY/S).astype(f32));born=30+22*np.clip(d,0,1.1)**.72+5*q
        i0=int(np.argmin(d));born[i0]=-99;o2=np.argsort(np.hypot(LX-W/2,LY-H/2));born[o2[1]]=14;born[o2[2:5]]=(20,24,27)
        sml=cv2.blur(col,(max(3,int(PT*.8))|1,)*2);cx=np.clip(LX,0,W-1).astype(int);cy=np.clip(LY,0,H-1).astype(int);C=sml[cy,cx];l=C.max(1)
        o=np.zeros((H,W,3),f32)+INK*.30;pc=ez(26,40,f)
        for i in range(len(LX)):
            a=f-born[i]
            if a<=0:continue
            pop=1-math.exp(-a*.55)*math.cos(min(a,14)*.75);tr=PT*.20+PT*.36*min(1,l[i]*1.5)
            if i in o2[:5]:base=(11 if i==i0 else 7)*S;w=ez(28,44,f);tr=base*(1-w)+tr*w;c=AMB*2.2*(1-w)+C[i]*1.25*w
            else:h=math.exp(-a*.28);c=C[i]*1.25*(1-h)+AMB*1.7*h
            cv2.circle(o,(int(LX[i]*16),int(LY[i]*16)),int(max(0,tr*pop)*16),tuple(float(v) for v in c),-1,cv2.LINE_AA,4)
        o+=blur(np.clip(o-.25,0,3),12*S)*.5
        if f<30:g=np.exp(-(np.hypot(x-W/2,y-H/2)/(46*S))**2)*.45*(1-ez(22,30,f));o+=AMB*g[...,None]
        DD=dots(x,y,PT,A_);fr=ez(56,73,f);wv=np.clip(fr*2.1-np.hypot(x/W-.5,(y/H-.5)*H/W)*1.7,0,1);m=sm(-.06,.06,wv*1.12-(1-(1-DD)))if 0 else sm(-.06,.06,wv*1.14-.04-DD*.98);col=o*(1-m[...,None])+col*m[...,None]
    v=.55+.25*ez(40,80,f);cv2.imwrite('out/en/%04d.jpg'%f,finish(col.astype(f32),None,vig=v)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,95]);return f
if __name__=='__main__':
    os.makedirs('out/en',exist_ok=True);cv2.setNumThreads(1);fs=[int(a) for a in sys.argv[2:]] or range(N)
    with Pool(int(os.environ.get('ET_PROCS',2))) as P:
        for f in P.imap_unordered(frame,fs,chunksize=1):print('FRAME',f,flush=True)
