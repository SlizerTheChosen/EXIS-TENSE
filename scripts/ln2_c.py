import sys,os,time,numpy as np,cv2;from comic import *;from ln2_t import *
from multiprocessing import Pool
W=int(sys.argv[1]);H=W*9//16;S=W/1920;D='cache/l2%d'%W;x,y=coords(H,W)
PAPER=np.array([1.,.93,.80],f32);AMB=np.array([1.,.52,.12],f32);CY=np.array([.2,.85,1.],f32)
TXT=' '.join(l.strip() for l in open('char.py',encoding='utf8').read().split('\n')[30:150] if l.strip())
def ld(f):
    fn=D+'/%04d.npz'%f;t0=time.time()
    while not os.path.exists(fn):
        time.sleep(1)
        if time.time()-t0>2400:raise SystemExit('no layers')
    Z=np.load(fn);R={k:Z[k].astype(f32) for k in('rgb','z','n')};R['id']=Z['id'].astype(np.int32);return R
_g={}
def glyph(c,fs):
    k=(c,fs)
    if k not in _g:
        q=fs*2;im=Image.new('L',(q,q));ImageDraw.Draw(im).text((q/2,q/2),c,font=ImageFont.truetype('mono.ttf',fs),fill=255,anchor='mm');_g[k]=np.asarray(im).copy()
    return _g[k]
def put(lay,c,px,py,ang,fs,g):
    G=glyph(c,fs);q=G.shape[0];x0,y0=int(px)-q//2,int(py)-q//2
    if x0<0 or y0<0 or x0+q>=W or y0+q>=H or g<.02:return
    M=cv2.getRotationMatrix2D((q/2,q/2),-np.degrees(ang),1);b=cv2.warpAffine(G,M,(q,q)).astype(f32)*(g/255);v=lay[y0:y0+q,x0:x0+q];np.maximum(v,b,out=v)
def rel(f,I):   # when each place on him comes loose (frames)
    n=noise(H,W,150*S,21)*.75+noise(H,W,52*S,22)*.25
    if f<A1:cx,cy=np.abs(x/W-.5),y/H;return 14+42*n+78*np.hypot(cx*1.5,cy-.72)      # hands first
    if f<C1:return np.where((I>=1)&(I<=6),1e4,(A1 if f<B1 else B1)+(60 if f<B1 else 14)+60*n+110*np.abs(1-y/H)).astype(f32)
    return C1+30+20*n+26*(1-np.clip(np.abs(y/H-.24)*1.6,0,1))
def frame(f):
    if len(sys.argv)<3 and os.path.exists('out/l2/%04d.jpg'%f):return f
    R=ld(src(f));I=R['id'];man=(I>0)&(I<20);p=part(f);T=float(f);Q=rel(f,I);age=T-Q
    sil,inn=edges(R);keep=1-sm(-1.5,.5,age);on=np.maximum(blur(cv2.dilate(sil,np.ones((3,3))),1.3*S+.3),blur(inn,.9)*.9);line=sm(.22,.5,on)*keep;q_=int(8*S)+4;line[:q_]=0;line[-q_:]=0;line[:,:q_]=0;line[:,-q_:]=0
    col=np.zeros((H,W,3),f32)+INK*.30
    # what is left of his light: dots that shrink to nothing, and come back warm when he smiles
    lum=R['rgb']@np.array([.30,.55,.15],f32);tone=1-np.exp(-lum*2.4);DD=dots(x,y,10*S,.42);amt=(1-ez(0,40,f)) if p==0 else .16*(1-.7*ez(A1+52,A1+80,f)) if p==1 else (.05+.85*ez(B1+54,B1+88,f)) if p==2 else .90*(1-ez(C1+8,C1+44,f))
    cov=sm(-.07,.07,tone*amt*1.25-(1-DD)*.96)*man*keep;hue=R['rgb']/(lum[...,None]+1e-4);tint=(PAPER*.85)[None,None] if p==0 else np.clip(.35*PAPER+.65*hue*np.array([1.,.8,.7],f32),0,1.6);col+=tint*(cov*(.9 if p==0 else .62))[...,None]
    col=col*(1-line[...,None])+PAPER*1.5*line[...,None]
    e=((I>=2)&(I<=5)).astype(f32)*keep;ec=np.where((I==2)[...,None],PAPER*.75,np.where((I==3)[...,None],AMB*1.6 if p>1 else CY*1.1,np.where((I==4)[...,None],INK*.3,PAPER*2.2)));e=e*(1. if p else ez(4,20,f));col=col*(1-e[...,None])+ec*e[...,None]
    # his outline, coming off as the text that made it
    G=np.zeros((H,W),f32);TH=np.zeros((H,W),np.uint8);fs=max(8,int(round((17 if p in(0,3) else 19)*S)));step=fs*.62;k0=0
    for ids in((1,),(6,),(7,),(8,),(10,)):
        m=np.isin(I,ids).astype(np.uint8)
        if not m.any():continue
        for C in cv2.findContours(m,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)[0]:
            if len(C)<60*S:continue
            C=C[:,0].astype(f32);C=np.roll(C,-int(np.argmin(C[:,1]*3+C[:,0])),0);C=C[(C[:,0]>2)&(C[:,1]>2)&(C[:,0]<W-3)&(C[:,1]<H-3)]
            if len(C)<40:continue
            a=age[C[:,1].astype(int),C[:,0].astype(int)];a=cv2.GaussianBlur(a.reshape(-1,1),(1,0),1,sigmaY=9*S)[:,0] if len(a)>80 else a
            b=np.maximum(a,0);sd=len(C)*.013;w=np.sin(b*.16+C[:,0]/W*7+sd)*(b*1.7)+np.sin(b*.07+C[:,1]/H*9+sd*2)*b*1.6;P_=np.stack([C[:,0]+w*S*1.0,C[:,1]-(b*2.0+.105*b*b)*S+np.cos(b*.13+C[:,0]/W*11)*b*.8*S],1)
            seg=np.r_[0,np.cumsum(np.hypot(*np.diff(P_,axis=0).T))]
            fre=a>-.5
            cv2.polylines(TH,[np.int32(P_[i:i+2]*8) for i in range(0,len(P_)-1) if fre[i] and a[i]<7],False,255,max(1,int(2*S+.5)),cv2.LINE_AA,3)
            ks=np.searchsorted(seg,np.arange(0,seg[-1],step))
            for j,q in enumerate(ks):
                if q>=len(P_)-3 or not fre[q] or a[q]>44:continue
                d=P_[min(q+3,len(P_)-1)]-P_[max(q-3,0)];an=np.arctan2(d[1],d[0]);an=(an+np.pi/2)%np.pi-np.pi/2
                put(G,TXT[(k0+j)%len(TXT)],P_[q,0],P_[q,1],an,fs,float(min(1,.25+a[q]*.16)*(1-(sm(24,44,a[q]) if p<3 else sm(16,34,a[q])))))
            k0+=len(ks)*7+91
    th=TH.astype(f32)/255*.8;gc=(AMB*1.7 if p>1 else PAPER*.6+AMB*.8);col=np.maximum(col,PAPER*(th*1.1)[...,None]);col=col*(1-G[...,None])+gc*G[...,None]*1.25;col+=(blur(G,9*S)*.8+blur(G,40*S)*.9)[...,None]*AMB*.75+blur(line,18*S)[...,None]*PAPER*.10
    if p in(1,2):       # the lines that are him
        q=params(src(f));t0=A1 if p==1 else B1;u=f-t0
        rows=['def wait(','  platform    = 0,','  train       = "last",','  minutes     = 1,','  umbrella    = "red",','  waiting_for = None):'] if p==1 else ['def head(','  mouth  = %.2f,'%q['mouth'],'  smile  = %.2f,'%q['smile'],'  lid    = %.2f,'%q['lid'],'  browin = %.2f,'%q['browin'],'  browup = %.2f,'%q['browup'],'  gaze   = (%.2f, %.2f)):'%q['gaze']]
        HL=5 if p==1 else 2;s=ez(52,58,u) if p==1 else ez(42,52,u);F1=int(46*S);ft=ImageFont.truetype('mono.ttf',F1);im=Image.new('L',(W,H));hi=Image.new('L',(W,H));d=ImageDraw.Draw(im);dh=ImageDraw.Draw(hi);tot=int((u-4)*(2.6 if p==1 else 3.6))
        ad=d.textlength('M',font=ft);k_=0;FG=np.zeros((H,W),f32);rg=np.random.RandomState(12+p)      # the text is made of what came off him: each letter flies in and finds its place
        for i,r in enumerate(rows):
            for j,ch in enumerate(r):
                q4=rg.rand(4);t1=3+k_*(.30 if p==1 else .22)
                if ch==' ':continue
                k_+=1;a_=(u-t1)/15.
                if a_<=0:continue
                X1=110*S+j*ad;Y1=250*S+i*74*S
                if a_>=1:(dh if i==HL else d).text((X1,Y1),ch,font=ft,fill=255);continue
                e_=1-(1-a_)**3;sx=(.62+.20*(q4[0]-.5))*W if p==1 else (.10+.45*q4[0])*W;sy=(.52+.75*(q4[1]-.5))*H if p==1 else (1.06+.1*q4[1])*H
                bx=(sx+X1)/2+(q4[2]-.5)*520*S;by=min(sy,Y1)-(60+260*q4[3])*S if p==1 else (sy+Y1)/2;px=(1-e_)**2*sx+2*e_*(1-e_)*bx+e_**2*(X1+ad/2);py=(1-e_)**2*sy+2*e_*(1-e_)*by+e_**2*(Y1+F1*.60)
                put(FG,ch,px,py,(1-e_)*(q4[2]-.5)*7,max(8,int(F1*(.42+.58*e_))),min(1,a_*4))
        col=col*(1-FG[...,None])+AMB*1.5*FG[...,None]+(blur(FG,8*S)*.8+blur(FG,34*S)*.8)[...,None]*AMB*.8
        t=np.asarray(im).astype(f32)/255;h_=np.asarray(hi).astype(f32)/255;HC=np.array([.55,.92,1.],f32) if p==1 else AMB;col=np.maximum(col,PAPER*(t*(.62-(.52 if p==1 else .40)*s))[...,None]);col=np.maximum(col,(PAPER*(1-s)*.62+HC*(1.6 if p==1 else 2.6)*s)*h_[...,None]);col+=(blur(h_,10*S)*(.4 if p==1 else 1.1)+blur(h_,46*S)*(.5 if p==1 else 1.6))[...,None]*HC*s
    if p==3:            # one dot
        k=ez(C1+76,C1+82,f);r=np.hypot(x-W/2,y-H/2);rd=9*S*(1+.18*math.sin(max(0,f-C1-82)*.55)*math.exp(-max(0,f-C1-82)*.12))*k;m=sm(rd+1.2*S,rd-1.2*S,r) if k>0 else 0*r;col=col*(1-m[...,None])+AMB*2.4*m[...,None]+AMB*(np.exp(-(r/(46*S))**2)*.45*k)[...,None]
    cv2.imwrite('out/l2/%04d.jpg'%f,finish(col.astype(f32),None,vig=.55)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,95]);return f
if __name__=='__main__':
    os.makedirs('out/l2',exist_ok=True);cv2.setNumThreads(1);fs=[int(a) for a in sys.argv[2:]] or range(N)
    with Pool(int(os.environ.get('ET_PROCS',max(2,(os.cpu_count() or 4)-4)))) as P:
        for f in P.imap_unordered(frame,fs,chunksize=1):print('FRAME',f,flush=True)
