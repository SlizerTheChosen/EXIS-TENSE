"""The comic shader. Input: Blender's raw layers. Output: ink, dots, plates."""
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
f32=np.float32
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def blur(a,s):
    if s>6:
        h,w=a.shape[:2];q=cv2.resize(a,(w//4,h//4),interpolation=cv2.INTER_AREA);return cv2.resize(cv2.GaussianBlur(q,(0,0),s/4),(w,h),interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(a,(0,0),s)
def coords(h,w): y,x=np.mgrid[0:h,0:w].astype(f32);return x,y
def dots(x,y,p,ang):
    c,s=np.cos(ang),np.sin(ang);u=(c*x-s*y)/p;v=(s*x+c*y)/p
    return .5+.25*(np.cos(2*np.pi*u)+np.cos(2*np.pi*v))
def hsh(a,b): 
    q=np.sin(a*127.1+b*311.7)*43758.5453;return q-np.floor(q)
def noise(h,w,s,seed=0):
    r=np.random.RandomState(seed).rand(int(h/s)+3,int(w/s)+3).astype(f32);return cv2.resize(r,(w,h),interpolation=cv2.INTER_CUBIC)
def edges(R,zk=1.,nk=1.):
    z=np.minimum(R['z'],200);iz=1/np.maximum(z,.02)
    k=np.array([[0,1,0],[1,-4,1],[0,1,0]],f32);ez=np.abs(cv2.filter2D(iz,-1,k))/iz
    n=R['n'];gx=n-np.roll(n,1,1);gy=n-np.roll(n,1,0);en=np.sqrt((gx**2).sum(-1)+(gy**2).sum(-1))
    i=R['id'];ei=((i!=np.roll(i,1,1))|(i!=np.roll(i,1,0))).astype(f32);ei[0]=0;ei[:,0]=0
    sil=np.maximum(sm(.035,.10,ez*zk),ei); inner=sm(.38,.75,en*nk)
    return sil,inner
def lines(sil,inner,R,w0=2.4,seed=1):
    h,w=sil.shape;nz=noise(h,w,46,seed);z=R['z'];k=np.clip(1.6/np.maximum(z,.3),.42,1.5)
    a=blur(cv2.dilate(sil,np.ones((3,3))),1.7)*(.75+.9*nz)*k**.6; b=blur(inner,1.0)*(.55+.9*nz)*k**.5
    return np.maximum(sm(.20,.42,a*w0/2.4),sm(.22,.48,b)*.95)
def codeimg(h,w,fs=13,src='char.py',off=40,cols=2):
    t=[l.rstrip() for l in open(src,encoding='utf8').read().split('\n') if l.strip()];im=Image.new('L',(w,h));d=ImageDraw.Draw(im)
    ft=ImageFont.truetype('mono.ttf',fs);y=0;i=off
    while y<h:
        s='  '.join(t[(i+j)%len(t)].strip() for j in range(8));d.text((0,y),s,font=ft,fill=255);y+=int(fs*1.12);i+=1
    return np.asarray(im).astype(f32)/255
INK=np.array([.018,.022,.045],f32)
def eyes(R,al,lift=3.2):
    i=R['id']%100;e=((i>=2)&(i<=5));al=np.where((i==2)|(i==3),al*lift,al);return al.astype(f32),cv2.dilate(e.astype(f32),np.ones((3,3)))
def paint(R,exp=1.,pitch=9.,ang=.42,levels=(.055,.20,.46,.86),sat=1.25,dens=.0,fog=(.05,.16,.19),glow=1.,alb=None,mis=None,lw=2.4,hatch=True,seed=1,noedge=None,fogz0=0):
    c=R['rgb']*exp; h,w=c.shape[:2];x,y=coords(h,w)
    if alb is not None:c=c*alb[...,None]
    lum=c@np.array([.30,.55,.15],f32)+1e-5; hue=c/lum[...,None]; g=hue.mean(-1,keepdims=True);hue=np.clip(g+(hue-g)*sat,0,6)
    t=1-np.exp(-lum*1.9); D=dots(x,y,pitch,ang)
    # bands with a dotted hand-over between them
    L=np.array(levels,f32);val=np.array([.0,.13,.34,.66,1.0],f32);v=np.zeros_like(t)
    for i in range(4):
        lo,hi=L[i]*.72,L[i]*1.42; cov=np.clip((t-lo)/(hi-lo),0,1); m=sm(-.10,.10,cov*1.16-.08-(1-D)*1.0) if i<3 else sm(-.05,.05,t-L[i])
        v+=(val[i+1]-val[i])*m
    col=hue*v[...,None]
    if hatch:
        q=np.abs(((x*.8+y*1.15+6*noise(h,w,60,5))/11.)%1-.5)*2; hm=sm(.62,.80,q)*sm(.015,.05,t)*(1-sm(.075,.13,t));col=col+hue*(hm*.10)[...,None]
    col=INK*(1-np.clip(v,0,1))[...,None]*1.0+col
    # fog, printed as a coarser screen
    if dens>0:
        F=1-np.exp(-np.maximum(np.minimum(R['z'],80)-fogz0,0)*dens); D2=dots(x,y,pitch*1.25,ang+.55)
        Fq=np.clip(F+.20*(D2-.5)*np.clip(F*(1-F)*4,0,1),0,1)
        fc=np.array(fog,f32)*(.72+.56*noise(h,w,240,9)[...,None]);col=col*(1-Fq[...,None])+fc*Fq[...,None]
    sil,inn=edges(R)
    if noedge is not None: sil=sil*(1-noedge);inn=inn*(1-noedge)
    K=lines(sil,inn,R,lw,seed)
    if dens>0:K=K*np.exp(-np.maximum(np.minimum(R['z'],80)-fogz0,0)*dens*.85)
    # plates slip out of register away from the focus
    if mis is not None:
        A=x.astype(f32);B=y.astype(f32);r=cv2.remap(col[...,0],A+mis,B+mis*.25,cv2.INTER_LINEAR,borderMode=1);b=cv2.remap(col[...,2],A-mis,B-mis*.25,cv2.INTER_LINEAR,borderMode=1);col=np.stack([r,col[...,1],b],-1)
    col=col*(1-K[...,None])+INK*.35*K[...,None]
    if glow>0:
        br=np.clip(R['rgb']*exp-1.6,0,5);G=blur(br,14)*.35+blur(br,60)*.65+blur(br,170)*.8
        Dg=dots(x,y,pitch*1.6,ang-.3);col=col+G*glow*(.62+.62*Dg)[...,None]
    return col,K,t,sil,inn
def finish(col,path=None,vig=.55,grain=.035,cx=.5,cy=.5):
    h,w=col.shape[:2];x,y=coords(h,w);r=np.hypot((x/w-cx)*1.25,(y/h-cy));col=col*(1-vig*sm(.32,.95,r))[...,None]
    col=np.clip(col,0,None);col=1-np.exp(-col*1.55);col=np.clip(col,0,1)**(1/1.75)
    n=np.random.RandomState(0).randn(h,w).astype(f32);n=cv2.GaussianBlur(n,(0,0),.7);col=np.clip(col+(n*grain*(.35+col.mean(-1)))[...,None],0,1)
    im=(col*255).astype(np.uint8)
    if path:cv2.imwrite(path,im[...,::-1])
    return im
def letter(im,txt,xy,fs=30,box=True,col=(245,236,214),ink=(12,12,20)):
    p=Image.fromarray(im);d=ImageDraw.Draw(p);ft=ImageFont.truetype(FONT,fs);b=d.multiline_textbbox(xy,txt,font=ft,spacing=6)
    if box:
        m=fs*.55;q=[(b[0]-m,b[1]-m*.8),(b[2]+m*1.1,b[1]-m*.9),(b[2]+m,b[3]+m*.85),(b[0]-m*1.15,b[3]+m*.75)];d.polygon([(a+5,c+6) for a,c in q],fill=ink);d.polygon(q,fill=col);d.line(q+[q[0]],fill=ink,width=3)
    d.multiline_text(xy,txt,font=ft,fill=ink if box else col,spacing=6);return np.array(p)
FONT='mono.ttf'
