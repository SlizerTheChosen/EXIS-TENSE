"""Shared colouring loop and the standard look."""
import sys,os,time,math,numpy as np,cv2;from comic import *;import s1
from multiprocessing import Pool
W=int(sys.argv[1]);H=W*9//16;S=W/1920;s1.S=S;x,y=coords(H,W);LW=2.6 if S>.6 else 1.8;RR=np.hypot(x/W-.5,(y/H-.5)*H/W)
def ez(a,b,t):t=min(1,max(0,(t-a)/(b-a)));return t*t*(3-2*t)
def ld(name,f):
    fn='cache/%s%d/%04d.npz'%(name,W,f);t0=time.time()
    while not os.path.exists(fn):
        time.sleep(1)
        if time.time()-t0>3000:raise SystemExit('no layers')
    Z=np.load(fn);R={k:Z[k].astype(f32) for k in('rgb','z','n','p')};R['id']=Z['id'].astype(np.int32);return R
def look(R,exp=.68,dens=.10,fog=(.008,.052,.068),glow=.75,mis=6.,lift=2.7,pitch=10,alb=None,lw=None,hatch=True):
    al,ee=eyes(R,s1.tiles(R),lift);al=al if alb is None else (al*alb).astype(f32);I=R['id'];man=(I>0)&(I<20);R2=dict(R);R2['z']=np.where(man,np.minimum(R['z'],np.maximum(.7,R['z']*.55)),R['z']).astype(f32)
    col,K,t,sil,inn=paint(R2,exp=exp,pitch=pitch*S,alb=al,dens=dens,fog=fog,glow=glow,mis=((.8+mis*sm(.2,.6,RR))*S*np.where(man,.45,1)).astype(f32),lw=lw or LW,noedge=ee*.85,hatch=hatch);v=(np.abs(R['p']).sum(-1)>0)[...,None];return np.where(v,col,np.array(fog,f32)*.95),K,man
def go(name,N,frame,vig=.7):
    def job(f):return f
    os.makedirs('out/'+name,exist_ok=True);cv2.setNumThreads(1);fs=[int(a) for a in sys.argv[2:]] or range(N)
    global _F;_F=(frame,name,vig,len(sys.argv)<3)
    with Pool(int(os.environ.get('ET_PROCS',max(2,(os.cpu_count() or 4)-4))),_ini,(name,vig,len(sys.argv)<3)) as P:
        for f in P.imap_unordered(_one,fs,chunksize=1):print('FRAME',f,flush=True)
def _ini(*a):global _A;_A=a;cv2.setNumThreads(1)
def _one(f):
    import __main__;name,vig,skip=_A;fn='out/%s/%04d.jpg'%(name,f)
    if skip and os.path.exists(fn):return f
    r=__main__.frame(f);r,v=r if isinstance(r,tuple) else (r,vig)
    cv2.imwrite(fn,finish(r.astype(f32),None,vig=v)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,95]);return f
