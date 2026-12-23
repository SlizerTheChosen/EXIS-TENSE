"""Hook compositing: rip -> code -> cursor -> title -> through the I -> platform. args: width"""
import sys,os,subprocess,numpy as np,cv2;from PIL import Image,ImageDraw,ImageFont
from comic import *;import s1
from multiprocessing import Pool
W=int(sys.argv[1]);H=W*9//16;S=W/1920;s1.S=S;N=132;sm1=lambda a,b,t:float(sm(a,b,np.float32(t)))
LW=2.6 if S>.6 else 1.8;x,y=coords(H,W)
def ld(q,f):
    R={k:v.astype(f32) if k!='id' else v.astype(np.int32) for k,v in np.load('cache/hk/%s%04d_%d.npz'%(q,f,W)).items()};return R
NZ=.075*(noise(H,W,190*S,11)-.5)-.13*(y/H-.5)
def rip(f):
    g=min(f//2*2,50);R=ld('A',g);Wi=np.load('cache/hk/W%04d_%d.npy'%(g,W)).astype(f32);I=R['id'];man=(I>0)&(I<20)
    al,ee=eyes(R,s1.tiles(R));R2=dict(R);R2['z']=np.where(man,np.minimum(R['z'],.9),R['z'])
    r=np.hypot(x/W-.62,(y/H-.45)*H/W);t=f/24;sd=g//2
    D=dots(x,y,10*S,.42);m=x/W+NZ+.020*(noise(H,W,26*S,100+sd)-.5)+.008*(noise(H,W,7*S,200+sd)-.5)
    # the front lurches forward in tugs, then lets go
    adv=[0,.004,.01,.05,.055,.06,.13,.14,.15,.27,.29,.30,.46,.50,.52,.72,.80,.86,1.0,1.1,1.2,1.3][min(21,g//2)]
    B=[.12*(1-min(1,adv*1.6)),.30+adv,.415+adv*1.02,.515+adv*1.04,.622+adv*1.07]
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
    z=1+.02*t+.10*sm1(.25,1.6,t);sk=[0,0,0,1,.4,0,1,.4,0,1,.5,0,1,.5,.2,1,.5,.2,.6,0,0,0][min(21,g//2)]*9*S;return out.astype(f32),z,((-1)**sd*sk,sk*.6)
def cam2(im,z,off=(0,0),c=(.56,.42)):
    M=np.array([[z,0,W*c[0]*(1-z)+off[0]],[0,z,H*c[1]*(1-z)+off[1]]],f32);return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC if z<3 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def titlemask(ss=1):
    w,h=W*ss,H*ss;im=Image.new('L',(w,h));d=ImageDraw.Draw(im);ft=ImageFont.truetype('title.ttf',int(h*.36));tx='EXIS-TENSE';tr=h*.018
    ws=[d.textlength(c,font=ft)+tr for c in tx];x0=(w-sum(ws)+tr)/2;pos=[];b=d.textbbox((0,0),'E',font=ft);yy=h/2-(b[1]+b[3])/2;X=x0
    for c,a in zip(tx,ws):d.text((X,yy),c,font=ft,fill=255);pos.append((X/ss,(X+a-tr)/ss));X+=a
    return np.asarray(im).astype(f32)/255,pos,(yy+b[1])/ss,(yy+b[3])/ss
TM,POS,TY0,TY1=titlemask()
def plat(f):
    g=max(76,min(130,f//2*2));R=ld('B',g);al,ee=eyes(R,s1.tiles(R));I=R['id'];man=(I>0)&(I<20);R2=dict(R);R2['z']=np.where(man,np.minimum(R['z'],.6),R['z'])
    r=np.hypot(x/W-.5,(y/H-.5)*H/W);mis=(.8+6*sm(.2,.6,r))*S
    col,*_=paint(R2,exp=.80,pitch=10*S,alb=al,dens=.085,fog=(.008,.060,.078),glow=.8,mis=mis,lw=LW,noedge=ee*.85);return col*(np.abs(R['p']).sum(-1)>0)[...,None]
BG=np.array([.010,.010,.018],f32)
def frame(f):
    vig=.6
    if f<46:                                   # rip, then he is only text
        o,z,k=rip(f);o=cam2(o,z,k)
    elif f<56:                                 # the text collapses to a line, then to a cursor
        o,z,k=rip(45);o=cam2(o,z);a=(f-46)
        if a<5:
            sy=[.72,.36,.12,.03,.006][a];sx=[1.0,1.04,1.08,1.1,1.05][a];mx=(x-W*.5)/sx+W*.5;my=(y-H*.5)/sy+H*.5
            c=cv2.remap(o-BG,mx,my,cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);o=BG+c*[1.2,1.7,3.,5,8][a]
            if a>=2:o=o+np.array([1,.85,.6],f32)*(np.exp(-np.abs(y-H/2)/(3*S))*[0,0,.6,1.8,3][a])[...,None]
        else:
            hw=[.33,.12,.035,.008,.006][a-5]*W;xc=W/2+(POS[0][0]+8*S-W/2)*[0,.45,.85,1,1][a-5];ln_=np.exp(-np.maximum(np.abs(x-xc)-hw,0)/(6*S))*np.exp(-np.maximum(np.abs(y-H/2)-1.2*S,0)/(2*S))
            cur=0. if a<7 else 1.;ch_=(TY1-TY0)*[0,0,0,.5,1.][a-5]/2;bar=np.exp(-np.maximum(np.abs(x-xc)-5*S,0)/S)*np.exp(-np.maximum(np.abs(y-H/2)-ch_,0)/S)
            o=BG+np.array([1,.85,.6],f32)*(ln_*(3 if a<8 else 0)+bar*cur*1.5)[...,None]
        o=np.repeat(o,1,0).astype(f32);o=o+blur(np.clip(o-.4,0,3),40*S)*.8
    elif f<104:                                # the title types itself; its letters are windows onto the platform
        n=int(np.clip((f-57)//2+1,0,10)) if f<77 else 10;o=np.zeros((H,W,3),f32)+BG
        shown=TM*(x<(POS[n-1][1]+1 if n else 0));
        if f<86:
            P=plat(76) if f>=74 else np.zeros((H,W,3),f32)
            D=dots(x,y,9*S,.42);fill=np.array([.93,.90,.82],f32)*(.80+.2*(D>.35))[...,None]
            live=f>=78 and (f not in(81,82))   # the fill flickers from print to window
            o=o*(1-shown[...,None])+(P*1.5+.02 if live else fill)*shown[...,None]
            jit=(6 if f<78 else 2)*S;rd=np.roll(shown,int(jit),1);cy_=np.roll(shown,-int(jit),1);o=o+np.array([1.1,.10,.08],f32)*(np.clip(rd-shown,0,1))[...,None]+np.array([.05,.75,.9],f32)*(np.clip(cy_-shown,0,1))[...,None]
            cxp=W/2 if n==0 else (POS[n][0] if n<10 else POS[9][1]+14*S)
            if f<78 or (f//4)%2:o=o+np.array([1,.85,.6],f32)*((np.abs(x-cxp-8*S)<5*S)&(np.abs(y-H/2)<(TY1-TY0)/2))[...,None]*1.5
            if f<77 and (f-57)%2==0 and n:   # each letter lands with a flash
                a0,a1=POS[n-1];o=o+np.array([1,.8,.5],f32)*((x>a0)&(x<a1)).astype(f32)[...,None]*shown[...,None]*1.2
        else:                                  # through the I
            k=(f-86)/17.;z=float(np.exp(np.log(95)*k**1.7));P=cam2(plat(f),1.10-.10*k,c=(.5,.45));cx_=(POS[2][0]+POS[2][1])/2;cy=H*.5
            mx=((x-W*.5)/z+(cx_*(1-0)+0)*1.0+ (W*.5-cx_)*(1/z if z>1 else 1)).astype(f32);my=((y-H*.5)/z+cy).astype(f32)
            sh=cv2.remap(TM,mx,my,cv2.INTER_LINEAR,borderValue=0);d=int(2+7*k)*S;
            rd=cv2.remap(TM,mx-2*S/z*3,my,cv2.INTER_LINEAR);cy_=cv2.remap(TM,mx+2*S/z*3,my,cv2.INTER_LINEAR)
            o=o*(1-sh[...,None])+P*(1.5-.5*k)*sh[...,None]+np.array([1.1,.10,.08],f32)*np.clip(rd-sh,0,1)[...,None]+np.array([.05,.75,.9],f32)*np.clip(cy_-sh,0,1)[...,None]
    else:
        t=(f-104)/24;o=cam2(plat(f),1+.035*t,c=(.5,.45));vig=.8
    im=finish(o.astype(f32),None,vig=vig,cx=.5);return cv2.imwrite('out/hk/%04d.jpg'%f,im[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,96])
if __name__=='__main__':
    os.makedirs('out/hk',exist_ok=True);cv2.setNumThreads(1);fs=[int(a) for a in sys.argv[2:]] or range(N)
    with Pool(max(2,(os.cpu_count() or 4)-2)) as p:list(p.imap_unordered(frame,fs))
