import sys,os,time,numpy as np,cv2;from comic import *;import s1;from run_t import *
from multiprocessing import Pool
W=int(sys.argv[1]);H=W*9//16;S=W/1920;s1.S=S;D='cache/rn%d'%W;LW=2.7 if S>.6 else 1.9;x,y=coords(H,W)
def ld(f):
    fn=D+'/%04d.npz'%f;t0=time.time()
    while not os.path.exists(fn):
        time.sleep(1)
        if time.time()-t0>2400:raise SystemExit('no layers')
    Z=np.load(fn);R={k:Z[k].astype(f32) for k in('rgb','z','n','p')};R['id']=Z['id'].astype(np.int32);R['y']=float(Z['y']);return R
def frame(f):
    if len(sys.argv)<3 and os.path.exists('out/rn/%04d.jpg'%f):return f
    R=ld(src(f));I=R['id'];man=(I>0)&(I<20);top=f>=A1;al,ee=eyes(R,s1.tiles(R),2.8);shd=I==35
    R2=dict(R);R2['z']=np.where(man,np.minimum(R['z'],.75),R['z']);r=np.hypot(x/W-.5,(y/H-.5)*H/W);mis=((3+13*sm(.12,.6,r)) if not top else (1.5+5*sm(.2,.6,r)))*S*np.where(man,.35,1).astype(f32)
    col,K,t,sil,inn=paint(R2,exp=.62 if not top else .58,pitch=10*S,alb=np.where(shd,.0,al).astype(f32),dens=.085 if not top else .02,fog=(.008,.050,.066),glow=.75,mis=mis,lw=LW,noedge=np.maximum(ee*.85,shd*1.))
    if top:col=np.where(shd[...,None],INK*.55+.05*np.array([.1,.4,.5],f32)*(dots(x,y,10*S,.42)>.8)[...,None],col)
    # his colour is stripped from the feet up; what is left is paper and ink
    lum=R['rgb']@np.array([.30,.55,.15],f32)*al;tone=np.clip(1-np.exp(-lum*np.where(I==7,11.,np.where((I==6)|(I==8)|(I==9),13.,2.3))),0,1);DD=dots(x,y,9*S,.42);g=.05+.95*sm(-.08,.08,tone*1.12-(1-DD)*.92);bw=np.array([.93,.90,.82],f32)*(g*(1-K))[...,None]+INK*.4
    hg=R['p'][...,2]/1.78+.07*(noise(H,W,60*S,40+f//2)-.5)+.05*(noise(H,W,16*S,90+f//2)-.5);dr=drain(f) if not top else 2.;gone=man&(hg<dr);col=np.where(gone[...,None],bw,col)
    if not top:
        e=np.exp(-np.abs(hg-dr)*38)*man*(0<dr)*(dr<1.1);col=col+np.array([1.,.16,.10],f32)*e[...,None]*1.1
        v=(W*.52,H*.50);lay=np.zeros((H,W,3),f32);rg=np.random.RandomState(3);ys,xs=np.nonzero(man)   # torn colour streams back into the tunnel
        if len(ys):
            bx0,bx1,by0,by1=xs.min(),xs.max(),ys.min(),ys.max()
            for i in range(1100):
                b=8+40*rg.rand();a=f-b;q=rg.rand(4)
                if a<0 or a>15:continue
                py=by1-(by1-by0)*np.clip(drain(b)+.1*(q[0]-.5),0,1);px=bx0+(bx1-bx0)*(.18+.64*q[1]);k=1-np.exp(-a*.16);out=1+.9*np.exp(-a*.5)*0
                sx=px+(v[0]-px)*k+np.sin(a*.6+q[2]*6)*26*S*(1-k)+(q[2]-.5)*620*S*np.sin(np.pi*min(1,k));sy=py+(v[1]-py)*k-np.sin(np.pi*min(1,k))*(230*q[3])*S;ln=(44*(1-k)+4)*S*(.6+q[3]);an=np.arctan2(v[1]-sy,v[0]-sx);wd=max(1,int(16*(8.5*(1-k)+.9)*S*(.5+q[0])))
                c=((1,.06,.06),(1,.10,.07),(1,.50,.12),(.2,.8,.85))[int(q[3]*3.99) if q[1]>.35 else 0];d_=np.array([np.cos(an),np.sin(an)]);nn=np.array([-d_[1],d_[0]])*wd/16.;P=np.array([[sx,sy]-d_*ln*.5,[sx,sy]+nn,[sx,sy]+d_*ln,[sx,sy]-nn])
                cv2.fillConvexPoly(lay,np.int32(P*16),tuple(float(u)*(1.25-.7*k) for u in c),cv2.LINE_AA,4)
        m=lay.max(-1,keepdims=True);far=(~man)[...,None]|(rg.rand()<0);col=np.where((m>.02)&far,lay,col)+blur(lay*far,16*S)*.6
        # radial smear: the world is rushing
        o=col.astype(f32);acc=o.copy();w=(.0025+.05*sm(.10,.55,r))[...,None]
        for i in range(1,7):
            z=1-.028*i;M=np.array([[z,0,v[0]*(1-z)],[0,z,v[1]*(1-z)]],f32);acc+=cv2.warpAffine(o,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
        k=np.clip(sm(.16,.60,r)*(1-blur(man.astype(f32),2*S)),0,.85)[...,None];col=o*(1-k)+acc/7*k
    cv2.imwrite('out/rn/%04d.jpg'%f,finish(col.astype(f32),None,vig=.75)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,95]);return f
if __name__=='__main__':
    os.makedirs('out/rn',exist_ok=True);cv2.setNumThreads(1);fs=[int(a) for a in sys.argv[2:]] or range(N)
    with Pool(int(os.environ.get('ET_PROCS',2))) as P:
        for f in P.imap_unordered(frame,fs,chunksize=1):print('FRAME',f,flush=True)
