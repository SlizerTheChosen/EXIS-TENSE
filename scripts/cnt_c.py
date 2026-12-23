import sys,os,time,numpy as np,cv2;from comic import *;import s1;from cnt_t import *
from multiprocessing import Pool
W=int(sys.argv[1]);H=W*9//16;S=W/1920;s1.S=S;D='cache/ct%d'%W;x,y=coords(H,W);LW=2.6 if S>.6 else 1.8
def ld(f):
    fn=D+'/%04d.npz'%f;t0=time.time()
    while not os.path.exists(fn):
        time.sleep(1)
        if time.time()-t0>2400:raise SystemExit('no layers')
    Z=np.load(fn);R={k:Z[k].astype(f32) for k in('rgb','z','n','p')};R['id']=Z['id'].astype(np.int32);return R
def num(n,sc,ox):
    im=Image.new('L',(W,H));ft=ImageFont.truetype('title.ttf',int(H*1.02*sc));ImageDraw.Draw(im).text((W*.80+ox,H*.50),str(n),font=ft,fill=255,anchor='mm');return np.asarray(im).astype(f32)/255
def drops(f):          # height field slope of the ripples: rings from two drips
    ux=np.zeros((H,W),f32);uy=ux.copy();ht=ux.copy()
    for t0,(cx,cy) in zip(DRIP,((.55,.60),(.44,.40))):
        a=f-t0
        if a<0:continue
        dx=x-cx*W;dy=y-cy*H;r=np.hypot(dx,dy)+1e-3;R0=a*31*S;w=np.exp(-((r-R0*.72)/((60+a*13)*S))**2)*math.exp(-a*.115)*min(1,a/2+.4);ph=np.sin((r-R0)/(17*S));amp=62*S*w*ph;ux+=amp*dx/r;uy+=amp*dy/r;ht+=w*np.cos((r-R0)/(17*S))
    return ux.astype(f32),uy.astype(f32),ht
def frame(f):
    if len(sys.argv)<3 and os.path.exists('out/ct/%04d.jpg'%f):return f
    R=ld(src(f));al,ee=eyes(R,s1.tiles(R),2.8);I=R['id'];man=(I>0)&(I<20);R2=dict(R);R2['z']=np.where(man,np.minimum(R['z'],.7),R['z']);r=np.hypot(x/W-.5,(y/H-.5)*H/W)
    if f<A1:
        col,*_=paint(R2,exp=.72,pitch=10*S,alb=al,dens=.095,fog=(.008,.055,.072),glow=.7,mis=(.8+6*sm(.2,.6,r))*S*np.where(man,.4,1).astype(f32),lw=LW,noedge=ee*.85);n=count(f)
        if n:
            a=f-UP[n-1];m=num(n,1+.22*math.exp(-a*.9),0);sl=num(n,1+.22*math.exp(-a*.9),9*S);g=.52+.40*math.exp(-a*.5);dd=dots(x,y,15*S,.42);tn=sm(-.06,.06,(.95-.55*(y/H))-(1-dd)*.95)
            back=(~man)*1.;red=np.array([1.,.07,.06],f32);cyn=np.array([.05,.62,.75],f32);w1=(m*tn*back*g)[...,None];col=col*(1-np.clip(sl-m,0,1)[...,None]*back[...,None]*.5)+cyn*(np.clip(sl-m,0,1)*back*.5)[...,None];col=col*(1-w1)+red*1.25*w1
            if a<2:col=col*(1+.35*(1-a*.5))
        out=col
    else:
        out=None;F=ld(9999);ai=s1.tiles(F);fc,*_=paint(F,exp=.62,pitch=10*S,alb=ai,dens=.05,fog=(.008,.050,.066),glow=.4,mis=(1+6*sm(.2,.6,r))*S,lw=LW)
        col,*_=paint(R2,exp=.58,pitch=9*S,alb=al,dens=0,glow=0,mis=None,lw=LW,noedge=ee*.85)
        bg=np.array([.012,.05,.062],f32)*(.6+.8*noise(H,W,300*S,4))[...,None];q=np.exp(-((x-W*.68-(y-H/2)*.12)/(26*S))**2)*sm(.62,.30,y/H);bg=bg+np.array([1.,.55,.18],f32)*(q*1.1)[...,None];hz=np.where(man[...,None],col,bg)[:,::-1].astype(f32)   # a mirror flips him
        ux,uy,ht=drops(f);wx=2.2*S*np.sin(y/(38*S)+f*.22);k=.94+.05*ez(A1,N,f);mx=((x-W/2)/k+W/2+ux+wx).astype(f32);my=((y-H/2)/k+H/2+uy).astype(f32)
        ab=7*S*np.clip(np.abs(ht),0,1);rf=np.stack([cv2.remap(hz[...,0],mx+ab.astype(f32),my,1,borderMode=1),cv2.remap(hz[...,1],mx,my,1,borderMode=1),cv2.remap(hz[...,2],mx-ab.astype(f32),my,1,borderMode=1)],-1)
        rf=rf*.86+np.array([.55,.95,1.],f32)*(sm(.30,.85,ht)*.50)[...,None];rf*=(1-.35*sm(.4,.9,-ht))[...,None]
        e=np.hypot((x/W-.5)/.42,(y/H-.52)/.50)+.26*(noise(H,W,210*S,31)-.5)+.10*(noise(H,W,70*S,32)-.5);pm=sm(1.0,.988,e);rim=np.exp(-((e-.994)/.010)**2);lip=np.exp(-((e-1.03)/.03)**2)
        fc=fc*(1-.45*np.exp(-((e-1.0)/.12)**2)*(e>1))[...,None];out=fc*(1-pm[...,None])+rf*pm[...,None];out=out*(1-rim[...,None]*.9)+INK*rim[...,None]+np.array([.6,.95,1.],f32)*(np.exp(-((e-.970)/.007)**2)*sm(-.2,.8,(x/W-.5)-(y/H-.5))*.55)[...,None]
        for t0,(cx,cy) in zip(DRIP,((.55,.60),(.44,.40))):        # the drop itself
            a=f-t0
            if -5<=a<0:
                yy=cy*H+a*a*a*4.2*S if 0 else cy*H-(a*a)*17*S;d=np.exp(-(((x-cx*W)/(5*S))**2+((y-yy)/((16-2*a)*S))**2));out=out+np.array([.8,1.,1.],f32)*(d*1.4)[...,None]
    cv2.imwrite('out/ct/%04d.jpg'%f,finish(out.astype(f32),None,vig=.65)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,95]);return f
if __name__=='__main__':
    os.makedirs('out/ct',exist_ok=True);cv2.setNumThreads(1);fs=[int(a) for a in sys.argv[2:]] or range(N)
    with Pool(int(os.environ.get('ET_PROCS',2))) as P:
        for f in P.imap_unordered(frame,fs,chunksize=1):print('FRAME',f,flush=True)
