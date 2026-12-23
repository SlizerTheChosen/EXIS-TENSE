"""The poster: art, title, and a name if you want one. args: width height tag"""
import sys,os,numpy as np,cv2;from PIL import Image,ImageDraw,ImageFont
from comic import *;import s1
W,H=int(sys.argv[1]),int(sys.argv[2]);TG=sys.argv[3];S=min(W,H)/1080;s1.S=S;LW=2.6 if S>.6 else 1.8;x,y=coords(H,W)
NZ=(.075*(noise(H,W,190*S,11)-.5)*(.75 if TG=='tall' else 1)+((.10*(x/W-.5)) if TG=='tall' else -.13*(y/H-.5))).astype(f32)
def art():
    f=0;g=0;R={k:v.astype(f32) if k!='id' else v.astype(np.int32) for k,v in np.load('cache/hk/P%s.npz'%TG).items()};Wi=np.load('cache/hk/PW%s.npy'%TG).astype(f32);I=R['id'];man=(I>0)&(I<20)
    al,ee=eyes(R,s1.tiles(R));R2=dict(R);R2['z']=np.where(man,np.minimum(R['z'],.9),R['z'])
    r=np.hypot((x-W*.5)/max(W,H),(y-H*(.28 if TG=='tall' else .45))/max(W,H));t=f/24;sd=g//2
    D=dots(x,y,10*S,.42);m=(1-y/H if TG=='tall' else x/W)+NZ+.020*(noise(H,W,26*S,100+sd)-.5)+.008*(noise(H,W,7*S,200+sd)-.5)
    # the front lurches forward in tugs, then lets go
    adv=0;B=[.10,.27,.375,.475,.575] if TG=='tall' else [.12,.30,.415,.515,.622]
    out=None
    lum=R['rgb']@np.array([.3,.55,.15],f32)*al
    K=None
    if B[4]<1.15:
        mis=(.8+7*sm(.22,.6,r)+5*np.exp(-np.abs(m-B[4])*18))*S
        col,K,t_,sil,inn=paint(R2,exp=1.05,pitch=10*S,alb=al,dens=.060,fog=(.012,.085,.105),glow=.6,mis=mis,lw=LW,noedge=ee*.85,fogz0=1)
    else:
        sil,inn=edges(R);sil*=1-ee*.85;inn*=1-ee*.85;K=lines(sil,inn,R,LW);col=None
    tone=np.clip(1-np.exp(-lum*np.where(man,np.where(I==7,9.,np.where((I==6),16.,2.6)),2.2)),0,1)
    paper=np.array([.93,.90,.82],f32)
    fs=int(round((13 if f<20 else 11)*S*(1 if S>.6 else 1.4)));T=codeimg(H,W,fs,off=60+(f//2 if f>=18 else 0))
    q=np.where(man,np.maximum(tone,blur(np.where(man,sil,0),1.3)*1.5),0);q=np.floor(q*6)/6
    q=np.where((I==2),1.,np.where((I==4)|(I==3),.05,q)) if True else q
    cc=np.where((I==7)[...,None],np.array([1.6,.18,.13],f32),np.array([1.0,.80,.52],f32))
    L1=cc*(T*(.035+1.9*q**1.25)+blur(T*q,14*S)*.5+q*.05)[...,None]+np.array([.010,.010,.018],f32)
    ch=hsh(np.floor(x/(9*S)),np.floor(y/(15*S))+sd*3);L0=cc*(T*(ch>.80)*(.05+1.6*q))[...,None]+np.array([.006,.006,.012],f32)
    out=np.where((m>B[0])[...,None],L1,L0) if f<30 else L1
    if B[1]<1.15:
        gw=blur(Wi,5*S)+blur(Wi,22*S)*.9;bgw=lines(sil,inn*0,R,1.8)*(~man)*.22
        out=np.where((m>B[1])[...,None],np.array([.10,.85,1.],f32)*(np.clip(Wi,0,1)*1.1+gw*.5+bgw)[...,None]+np.array([.004,.016,.026],f32),out)
        out=np.where((m>B[2])[...,None],paper*(K*np.where(man,1.,.33))[...,None]+INK*.45,out)
        g_=.04+.96*sm(-.08,.08,np.clip(tone*1.15,0,1)-(1-D)*.92);out=np.where((m>B[3])[...,None],paper*(g_*(1-K)*np.where(man,.80,.26*np.exp(-R['z']*.05)))[...,None]+INK*.4,out)
        if col is not None:out=np.where((m>B[4])[...,None],col,out)
        for i,b in enumerate(B):
            if i==0 and f>=14:continue
            e=1-sm(0,.0022,np.abs(m-b));gl=np.exp(-np.abs(m-b)*90);c=np.array([[1,.75,.4],[.2,.9,1],[1,.95,.85],[1,.95,.85],[1,.20,.14]][i],f32);out=out+c*(e*.9*(.35+.65*man)+gl*(.12+.25*(adv>.1))*(.4+.6*man))[...,None]
    # flecks torn loose
    rg=np.random.RandomState(5);fl=np.zeros((H,W,3),f32)
    for i in range(260):
        t0=rg.rand()*1.0;a=t-t0
        if a<0 or a>.7:continue
        px=(.30+t0*.75+rg.randn()*.05+a*(-.35-.5*rg.rand()));py=rg.rand()+a*a*.5-a*.25*rg.rand();s_=(2+7*rg.rand()**2)*S;an=a*9*rg.rand();c=[(.2,.9,1),(1,.95,.85),(1,.2,.14),(1,.7,.3)][i%4]
        pts=np.array([[-1,-.6],[1,-.35],[.7,.7],[-.8,.5]])*s_;Rm=np.array([[np.cos(an),-np.sin(an)],[np.sin(an),np.cos(an)]]);cv2.fillConvexPoly(fl,np.int32((pts@Rm+[px*W,py*H])*16),tuple(float(v)*(1-a/.7) for v in c),cv2.LINE_AA,4)
    out=out+fl
    return out.astype(f32)

if __name__=='__main__':
    im=finish(art(),None,vig=.55,cx=.5);os.makedirs('out/poster',exist_ok=True);cv2.imwrite('out/poster/%s_art.jpg'%TG,np.asarray(im)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,97])
