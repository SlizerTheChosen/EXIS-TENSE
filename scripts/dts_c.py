import sys,os,time,numpy as np,cv2;from comic import *;import s1;from dts_t import *
from multiprocessing import Pool
W=int(sys.argv[1]);H=W*9//16;S=W/1920;s1.S=S;D='cache/dt%d'%W;LW=2.8 if S>.6 else 1.9;x,y=coords(H,W);PT=27*S;AN=.42
co,si=np.cos(AN),np.sin(AN);LU=np.rint((co*x-si*y)/PT);LV=np.rint((si*x+co*y)/PT);CX=((co*LU+si*LV)*PT).astype(f32);CY=((-si*LU+co*LV)*PT).astype(f32);DR=(np.hypot(x-CX,y-CY)/PT).astype(f32)   # one lattice, nailed to the screen
def ld(f):
    fn=D+'/%04d.npz'%f;t0=time.time()
    while not os.path.exists(fn):
        time.sleep(1)
        if time.time()-t0>2400:raise SystemExit('no layers')
    Z=np.load(fn);R={k:Z[k].astype(f32) for k in('rgb','z','n','p')};R['id']=Z['id'].astype(np.int32);return R
def at(a):return cv2.remap(a.astype(f32),np.clip(CX,0,W-1),np.clip(CY,0,H-1),cv2.INTER_LINEAR)
def tones(R,ex):
    c=R['rgb']*ex;l=c@np.array([.30,.55,.15],f32);t=1-np.exp(-blur(l,5*S)*2.0);h=blur(c,16*S);h=h/np.maximum(h@np.array([.30,.55,.15],f32),1e-3)[...,None];g=h.mean(-1,keepdims=True);return t,np.clip(g+(h-g)*1.35,0,4)
def bigdots(R,m,ex,flash=0):
    t,h=tones(R,ex);tc=at(t);rad=.66*np.sqrt(np.clip((tc-.05)/.72,0,1));hc=np.stack([at(h[...,i]) for i in range(3)],-1);d=1-sm(rad-.07,rad+.02,DR);d=np.where(rad<.06,0,d)
    red=(R['id']==7)[...,None];lo=np.where(red,np.array([.10,.008,.014],f32),np.array([.050,.042,.075],f32))+hc*(.10*t[...,None]);hi=hc*np.where(red,.60,.74)*(.55+.55*tc)[...,None];return lo*(1-d[...,None])+hi*d[...,None]*(1+flash),d
def scene(f,R,face):
    I=R['id'];man=(I>0)&(I<20);al,ee=eyes(R,s1.tiles(R),3.0);R2=dict(R);R2['z']=np.where(man,np.minimum(R['z'],.5),R['z']);r=np.hypot(x/W-.5,(y/H-.5)*H/W)
    mis=(1.5+7*sm(.12,.6,r))*S*np.where(man,0,1).astype(f32)
    col,K,*_=paint(R2,exp=.72 if not face else .9,pitch=11*S,alb=al,dens=.085,fog=(.008,.055,.072),glow=.8,mis=mis,lw=LW,noedge=ee*.85)
    sk=(I==1)|(I==7);b,d=bigdots(R,sk,1.05 if not face else .9);sil,inn=edges(R);K2=lines(sil*(1-ee*.85),inn*(1-ee*.85),dict(R,z=np.where(man,.8,R['z'])),LW)*man;col=np.where(sk[...,None],b*(1-K2[...,None])+INK*.35*K2[...,None],col);return col,sk
def frame(f):
    if len(sys.argv)<3 and os.path.exists('out/dt/%04d.jpg'%f):return f
    R=ld(src(f));face=A1<=f<B1;o,sk=scene(f,R,face);z=1+(.05*f/A1 if f<A1 else .16*ez(A1,B1,f)**1.0 if face else .03*(f-B1)/60)
    if f>=SN:                                  # what his hand left behind
        G=ld(SN-2);hm=(G['id']==1);t,h=tones(G,1.05);rg=np.random.RandomState(9);a=f-SN;lay=np.zeros((H,W,3),f32);cov=np.zeros((H,W),f32);u0=int(np.ceil((abs(co)*W+abs(si)*H)/PT))+1;B=[]
        for iu in range(-u0,u0):
            for iv in range(-u0,u0):
                px,py=(co*iu+si*iv)*PT,(-si*iu+co*iv)*PT;q=rg.rand(4)
                if not(0<=px<W and 0<=py<H) or not hm[int(py),int(px)]:continue
                tc=float(t[int(py),int(px)]);rr=.66*np.sqrt(np.clip((tc-.05)/.72,0,1))
                if rr<.12:continue
                B.append((px,py,rr*PT,h[int(py),int(px)]*.74*(.55+.55*tc),q))
        top=min(b[1] for b in B);bot=max(b[1] for b in B)
        for px,py,rr,c,q in sorted(B,key=lambda b:b[4][3]):
            j=max(0,(f-SN-3))/18;px2=px+np.sin(f*1.9+q[0]*9)*1.2*S*j;py2=py+np.cos(f*2.3+q[1]*9)*1.2*S*j;t0=DROP+(bot-py)/(bot-top+1)*9+q[2]*5;b=f-t0
            if b>0:
                if q[3]>.80:                   # a few come at us
                    k=b/20.;g=1/max(.045,1-k*.98);px2=W/2+(px2-W/2)*g;py2=H/2+(py2-H/2)*g*.8;rr=rr*g
                else:py2+=(.55*b+.42*b*b)*S*3.2;px2+=(q[1]-.5)*b*5*S
            if py2-rr>H or px2+rr<0 or px2-rr>W:continue
            sc=min(1.,.62+.6*np.exp(-a*.5)) if a<6 else 1.
            cv2.circle(lay,(int(px2*16),int(py2*16)),max(1,int(rr*16)),tuple(float(v)*(1+1.4*np.exp(-a*.45)) for v in c),-1,cv2.LINE_AA,4);cv2.circle(cov,(int(px2*16),int(py2*16)),max(1,int(rr*16)),1.,-1,cv2.LINE_AA,4)
        o=o*(1-.62*ez(SN,SN+10,f)*(1-0*a));o=o*(1-cov[...,None])+lay*1.+blur(lay,18*S)*.45
        e=ez(134,143,f)
        if e>0:                                # and the print swallows the frame
            rad=1.15*e**1.2*(1+.35*np.hypot(CX/W-.5,CY/H-.5));d=1-sm(rad-.06,rad+.03,DR);o=o*(1-d[...,None])+INK*.3*d[...,None]
    M=np.array([[z,0,W*.5*(1-z)],[0,z,H*.5*(1-z)]],f32)
    if face:M[0,2]=W*.5*(1-z);M[1,2]=H*.5*(1-z)
    if f<SN:o=cv2.warpAffine(o.astype(f32),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE) if face else o
    cv2.imwrite('out/dt/%04d.jpg'%f,finish(o.astype(f32),None,vig=.75)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,95]);return f
if __name__=='__main__':
    os.makedirs('out/dt',exist_ok=True);cv2.setNumThreads(1);fs=[int(a) for a in sys.argv[2:]] or range(N)
    with Pool(int(os.environ.get('ET_PROCS',2))) as P:
        for f in P.imap_unordered(frame,fs,chunksize=1):print('FRAME',f,flush=True)
