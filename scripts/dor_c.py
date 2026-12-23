from kit_c import *;from dor_t import *
PAPER=np.array([1.,.96,.88],f32)
def sketch():            # the inside of the carriage as far as anyone got: construction lines
    im=np.zeros((H,W),f32);rg=np.random.RandomState(2);v=(W*.50,H*.47)
    def L(a,b,w=1.4,g=.8):
        for k in range(2):j=rg.randn(4)*3.*S;cv2.line(im,(int((a[0]+j[0])*8),int((a[1]+j[1])*8)),(int((b[0]+j[2])*8),int((b[1]+j[3])*8)),float(g*(.6+.4*rg.rand())),max(1,int(2.4*w*S)),cv2.LINE_AA,3)
    q=lambda u,w,d:(v[0]+u*W*.30/d,v[1]+w*H*.44/d)
    for u,w in((-1,1),(1,1),(-1,-1),(1,-1)):L(q(u,w,.7),q(u,w,9))
    for d in(1,1.5,2.4,4):L(q(-1,-1,d),q(1,-1,d));L(q(-1,1,d),q(1,1,d));L(q(-1,-1,d),q(-1,1,d));L(q(1,-1,d),q(1,1,d))
    for sx in(-1,1):
        for d in(1.05,1.45):L(q(sx*.95,.35,d),q(sx*.45,.35,d));L(q(sx*.45,.35,d),q(sx*.45,.75,d));L(q(sx*.95,.35,d),q(sx*.95,-.15,d))
    L((W*.2,v[1]),(W*.8,v[1]),1.,.5);L((v[0],H*.1),(v[0],H*.9),1.,.5);return cv2.GaussianBlur(im,(0,0),.6)
SK=sketch() if __name__!='nope' else None
def frame(f):
    R=ld('do',f//2*2);I=R['id']
    if f<A1:
        void=np.abs(R['p']).sum(-1)<1e-6;col,K,man=look(R,exp=.80,dens=0,glow=.55,mis=5,hatch=False);k=ez(30,60,f)
        pp=PAPER*.62-np.array([.55,.40,.16],f32)*(np.clip(SK*1.5,0,1)*k)[...,None]-(.03*(dots(x,y,9*S,.42)>.86))[...,None];col=np.where(void[...,None],pp,col);g=blur((void*1.).astype(f32),46*S);col=col+PAPER*(g*(~void)*.34)[...,None];return col,.75
    t=f-A1;col,K,man=look(R,exp=.66,dens=.055,glow=.6,mis=5);bgm=~((I>0)&(I<20)&(R['z']<3.4))           # the station streaks past, he stays sharp
    n=int(15*S*2)|1;a=bgm.astype(f32);k=np.ones((1,n),f32)/n;b=cv2.filter2D((col*a[...,None]).astype(f32),-1,k)/(cv2.filter2D(a,-1,k)[...,None]+1e-3);h=blur((~bgm).astype(f32),1.*S)[...,None];col=(b*.8+col*.2)*(1-h)+col*h;return col,.8
if __name__=='__main__':go('do',N,frame)
