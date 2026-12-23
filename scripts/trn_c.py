"""Train colouring. Runs alongside the render and waits for each frame's layers. args: width [frames]"""
import sys,os,time,numpy as np,cv2;from comic import *;from trn_t import *
from multiprocessing import Pool
W=int(sys.argv[1]);H=W*9//16;S=W/1920;D='cache/tr%d'%W;LW=2.6 if S>.6 else 1.8;x,y=coords(H,W)
rng=np.random.RandomState(2);ln_=rng.rand(700).astype(f32)
def src(f):return f if f<STOP or f>=94 else f//2*2
def frame(f):
    if len(sys.argv)<3 and os.path.exists('out/tr/%04d.jpg'%f):return f
    fn=D+'/%04d.npz'%src(f);t0=time.time()
    while not os.path.exists(fn):
        time.sleep(1)
        if time.time()-t0>2400:raise SystemExit('no layers for %d'%f)
    Z=np.load(fn);R={k:Z[k].astype(f32) for k in('rgb','z','n','p')};I=R['id']=Z['id'].astype(np.int32);Wi=Z['w'].astype(f32);Wi=Wi if Wi.ndim==2 else np.zeros((H,W),f32);cam=Z['cam'];p=R['p'];sd=f//2
    X=offs(f);v=abs(offs(f)-offs(f+1));r=np.hypot(x/W-.5,(y/H-.45)*H/W);mis=(.8+7*sm(.25,.65,r)+min(9,v*22))*S
    him=(I>0)&(I<20);al,ee=eyes(R,np.ones((H,W),f32),2.6)
    u=(TY-cam[1])/np.minimum(p[...,1]-cam[1],-1e-3);gx=cam[0]+(p[...,0]-cam[0])*u;gz=cam[2]+(p[...,2]-cam[2])*u
    win=np.zeros((H,W),int);LT=np.ones((H,W),f32);inside=(I>=50)
    for q,st,wx in wins(f):
        m=inside&(np.abs(gx-wx)<WW+.05);win[m]=st+1;LT[m]=lit(st,f)
    tr=(I==40)|(I==41);zi=p[...,2]*170;st1=ln_[np.clip(zi.astype(int)%700,0,699)];st2=ln_[(np.floor(zi/5).astype(int)*7)%700];sp=min(1,v*9)
    al=np.where(tr,.10+(2.0*sm(.84,1,st1)+.42*st2)*(.02+.98*sp),al).astype(f32)
    col,K,t,sil,inn=paint(R,exp=1.25,pitch=10*S,alb=al,dens=0,glow=.55,hatch=False,mis=mis,lw=LW,noedge=np.maximum(ee*.85,((win==3)|(win==4))*1.))
    fig=(I>100)&(win>0);DD=dots(x,y,10*S,.42);lum=R['rgb']@np.array([.3,.55,.15],f32);IM=I%100;C=[col]
    def put(m,c):C[0]=np.where(m[...,None],c,C[0])
    b=win==1;put(b&~fig,np.array([.95,.42,.10],f32)*(.22+.9*sm(.45,.62,DD*.55+.45*noise(H,W,160*S,3+sd%3)))[...,None]*(1-K[...,None])*LT[...,None]+np.array([.006,.026,.034],f32)*(1-LT[...,None]))
    b=win==2;cl=np.clip(1-np.exp(-lum*al*3.0/np.where(IM==6,.05,np.where(IM==7,.16,.55))*.55),0,1);put(b&fig,(cl[...,None]**1.15)*np.array([.62,.60,.57],f32)+.015);put(b&~fig,np.ones(3,f32)*.055*(1.2-.5*DD)[...,None]*LT[...,None]+np.array([.006,.026,.034],f32)*(1-LT[...,None]))
    b=win==3;gw=blur(Wi*b,5*S)+blur(Wi*b,22*S)*.9;put(b,np.array([.10,.85,1.],f32)*(np.clip(Wi,0,1)*1.15+gw*.55)[...,None]*LT[...,None]+np.array([.004,.018,.028],f32))
    b=win==4;T=codeimg(H,W,int(round((10.5+2.5*ez(108,130,f))*S*(1.0 if S>.6 else 1.5))),off=30+(f if f<STOP or f>84 else 84)//2)
    q=np.where(fig,np.clip(1-np.exp(-lum*al*1.25/np.where(IM==6,.10,np.where(IM==7,.3,.8))),0,1),0);q=np.maximum(q,blur(np.where(b,sil,0),1.2)*2.0*fig);q=np.where(fig&(IM==2),1.,np.where(fig&((IM==3)|(IM==4)),.03,q));q=np.where(fig&(IM==6),q*.42,q);q=np.floor(q*7)/7
    cc=np.where((IM==7)[...,None],np.array([1.5,.16,.12],f32),np.array([1.0,.80,.52],f32));put(b,cc*((T*(.045+2.1*q**1.4)+q*.05+blur(T*q*b,14*S)*.5)*(1+1.0*(1-ez(108,122,f))))[...,None]+np.array([.012,.012,.02],f32))
    gl=sm(0,.02,((x*.9+y*.55)/(520*S)+X*.8)%1-.80)*(win>0)*(1-fig*.55)*(1-ez(104,114,f));o=C[0]+gl[...,None]*np.array([.05,.09,.10],f32)
    KK=lines(sil*((win==0)|(I<100)),inn*(win==0),R,LW);o=o*(1-KK[...,None])+INK*.35*KK[...,None]
    o=(o+blur(((win>0)[...,None]*o).astype(f32),50*S)*.35).astype(f32)
    # speed: smear the train along its own line, keep him sharp
    ln=int(v*.62*385*S*(1920/1920))
    if ln>2:
        k=np.zeros((ln|1,ln|1),f32);c=(ln|1)//2;cv2.line(k,(0,int(c-c*.07)),(ln|1,int(c+c*.07)),1.,1);k=k[max(0,c-int(c*.07)-1):c+int(c*.07)+2];k/=k.sum()
        hm=blur(him.astype(f32),1.0*S)[...,None];a=(1-him).astype(f32);bw=cv2.filter2D(a,-1,k)[...,None]+1e-3;bl_=cv2.filter2D((o*a[...,None]).astype(f32),-1,k)/bw;bl_=bl_*.86+o*.14;o=bl_*(1-hm)+o*hm
    im=finish(o.astype(f32),None,vig=.7,cx=.5);cv2.imwrite('out/tr/%04d.jpg'%f,im[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,96]);return f
if __name__=='__main__':
    os.makedirs('out/tr',exist_ok=True);cv2.setNumThreads(1);fs=[int(a) for a in sys.argv[2:]] or range(N)
    with Pool(int(os.environ.get('ET_PROCS',12))) as P_:
        for f in P_.imap_unordered(frame,fs,chunksize=1):print('FRAME',f,flush=True)
