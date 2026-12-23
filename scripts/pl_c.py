from kit_c import *;from pl_t import *;import film_t as F
DIRS=dict(hook='hk',promise='pr',wait='wa',dots='dt',count='ct',train='tr',doors='do',chase='rn',links='ex',outline='l2',ending='en',choice='fi',palm='pa')
AMB=np.array([1.,.62,.20],f32);U8=lambda a:np.clip(a,0,255).astype(np.uint8)
def film(g):
    """the finished picture at any frame of the film, before this shot"""
    for n,src,a,b in F.EDIT:
        if F.AT[n]<=g<F.AT[n]+F.LEN[n] and src in DIRS:
            k=a+F.MAP[n][int(g)-F.AT[n]]
            if src=='promise' and n=='gone':pass
            im=cv2.imread('out/%s/%04d.jpg'%(DIRS[src],k));return cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA)[...,::-1] if im is not None else np.full((H,W,3),60,np.uint8)
    im=cv2.imread('out/pa/%04d.jpg'%139);return cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA)[...,::-1] if im is not None else np.full((H,W,3),20,np.uint8)
def tc(g):s=int(g/24);return '%d:%02d'%(s//60,s%60)
FT=ImageFont.truetype('mono.ttf',int(30*S))
def rr(d,box,r,fill):d.rounded_rectangle(box,r,fill=fill)
def frame(f):
    R=ld('pl',f//2*2);col,K,man=look(R,exp=.64,dens=.10);pic=finish(col.astype(f32),None,vig=.75).astype(f32);gone=ez(*GONE,f);p=prog(f)
    if f<LOWER[1]+90:                                  # the print his palm leaves on the glass
        Z=ld('pl',0);h=blur(((Z['id']==1)&(Z['p'][...,1]<-.24)).astype(f32),3*S);DD=dots(x,y,26*S,.42);a=(1-.80*ez(LOWER[0],LOWER[1]+8,f))*(1-ez(90,130,f));m=(h*(.35+.65*sm(-.06,.06,.45-(1-DD))))[...,None]*a;pic=pic*(1-.85*m)+AMB*225*.85*m+blur(h,40*S)[...,None]*AMB*70*a
    if f>=DRAG[0]:                                     # behind him, the whole film runs backwards
        g=p*F.N;v=abs(prog(f)-prog(f-1))*F.N if f<=DRAG[1] else 0
        bg=film(g) if f<DRAG[1]+1 else cv2.resize(cv2.imread('out/pr/%04d.jpg'%(6+(f-DRAG[1])//2)),(W,H))[...,::-1]
        bg=bg.astype(f32);q=min(1,v/14)
        if q>.02:
            b2=film(max(0,g+v*.5)).astype(f32);sh=int(26*S*q);bg=.62*bg+.38*b2;bg=np.stack([np.roll(bg[...,0],sh,1),bg[...,1],np.roll(bg[...,2],-sh,1)],-1);n_=int(40*S*q)|1;bg=bg*(1-.45*q)+cv2.blur(bg,(n_,1))*.45*q;ln=np.exp(-(((y/H*3+f*.37)%1-.5)/.03)**2)*q;bg=bg+(ln*46)[...,None]
        k=ez(DRAG[0]-1,DRAG[0]+5,f);mk=man.astype(f32)
        if gone>0:DD=dots(x,y,15*S,.42);mk=mk*(1-sm(-.06,.06,gone*1.7-(1-DD)*.62-.55*(1-y/H)))
        ms=blur(mk,1.1*S);rim=blur(mk,6*S)*(1-mk);st=pic*(1-k)+bg*k;pic=st*(1-ms[...,None])+pic*ms[...,None];pic=pic*(1-.55*rim[...,None]*k)
    # the screen, seen from our side of it
    z=1-.27*ez(*PULL,f)+.27*ez(*PUSH,f);ui=ez(20,34,f)*(1-ez(PUSH[0]+4,PUSH[1]-4,f))
    if ui>0:
        ov=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(ov);yb=BY*H;x0,x1=BX0*W,BX1*W;kx=x0+(x1-x0)*p;hot=ez(REACH[1]-3,REACH[1]+3,f)*(1-ez(LET[0],LET[0]+6,f));th=(4+3*hot)*S
        sh=np.clip((y/H-.76)/.24,0,1)**1.5*.62*ui;pic=pic*(1-sh[...,None])
        rr(d,(x0,yb-th,x1,yb+th),th,(255,255,255,80));rr(d,(x0,yb-th,kx,yb+th),th,(235,38,42,255));kr=(13+9*hot+(3*math.sin(f*.9) if f<REACH[1] and f>LOOKDN[1] else 0))*S;d.ellipse((kx-kr,yb-kr,kx+kr,yb+kr),fill=(255,250,240,255) if hot<.5 else (255,190,80,255))
        g=p*F.N;d.text((x0,yb+24*S),tc(g)+'  /  '+tc(F.N),font=FT,fill=(255,250,240,235));cx,cy=x1-14*S,yb+42*S;pl=f>=PUSH[0]-14 or f<DRAG[0]
        if f<DRAG[0]:d.rectangle((cx-14*S,cy-15*S,cx-5*S,cy+15*S),fill=(255,250,240,235));d.rectangle((cx+5*S,cy-15*S,cx+14*S,cy+15*S),fill=(255,250,240,235))
        else:d.polygon([(cx-12*S,cy-16*S),(cx+15*S,cy),(cx-12*S,cy+16*S)],fill=(255,250,240,235))
        a=np.asarray(ov).astype(f32);al=a[...,3:]/255*ui;hand=(man&(R['p'][...,1]<-.22)).astype(f32)*(1-gone);al=al*(1-.0*hand[...,None]);pic=pic*(1-al)+a[...,:3]*al
        if hot>0:pic=pic+(np.exp(-((x-kx)**2+(y-yb)**2)/(70*S)**2)*hot*120)[...,None]*AMB
        c=ez(PUSH[0]-14,PUSH[0]-6,f)*(1-ez(PUSH[0]-2,PUSH[0]+10,f))      # play
        if c>0:
            q=1+.5*ez(PUSH[0]-2,PUSH[0]+10,f);r=np.hypot(x-W/2,y-H/2);pic=pic*(1-.45*c*sm(92*S*q,88*S*q,r)[...,None]);t=Image.new('L',(W,H));ImageDraw.Draw(t).polygon([(W/2-26*S*q,H/2-42*S*q),(W/2+48*S*q,H/2),(W/2-26*S*q,H/2+42*S*q)],fill=255);t=np.asarray(t).astype(f32)[...,None]/255*c;pic=pic*(1-t)+255*t
    if z>.999:return pic
    w,h=int(W*z),int(H*z);sc=cv2.resize(pic,(w,h),interpolation=cv2.INTER_AREA);X,Y=(W-w)//2,int((H-h)*.44);o=np.zeros((H,W,3),f32);m=np.zeros((H,W),f32);im=Image.new('L',(W,H));rr(ImageDraw.Draw(im),(X,Y,X+w-1,Y+h-1),20*S,255);m=np.asarray(im).astype(f32)/255
    o[Y:Y+h,X:X+w]=sc;o*=m[...,None];gl=blur(o,60*S)*.30+blur(cv2.resize(cv2.resize(o,(W//16,H//16),interpolation=cv2.INTER_AREA),(W,H)),90*S)*.26;fy=Y+h+int(14*S);n=min(H-fy,h);rf=np.zeros_like(o)
    if n>0:rf[fy:fy+n]=o[Y+h-n:Y+h][::-1];rf=cv2.GaussianBlur(rf,(0,0),7*S)*(np.clip(1-(y-fy)/(n*1.0),0,1)*.24)[...,None]
    ed=np.clip(blur(m,1.5*S)-m,0,1)*0;base=np.array([7,8,13],f32)*(1-.4*RR)[...,None];o=o*m[...,None]+(base+gl+rf)*(1-m[...,None]);return o
def save(f):
    if len(sys.argv)<3 and os.path.exists('out/pl/%04d.jpg'%f):return f
    cv2.setNumThreads(1);cv2.imwrite('out/pl/%04d.jpg'%f,U8(frame(f))[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,95]);return f
if __name__=='__main__':
    os.makedirs('out/pl',exist_ok=True);fs=[int(a) for a in sys.argv[2:]] or range(N)
    with Pool(int(os.environ.get('ET_PROCS',max(2,(os.cpu_count() or 4)-4)))) as P:
        for f in P.imap_unordered(save,fs,chunksize=1):print('FRAME',f,flush=True)
