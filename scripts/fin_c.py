from kit_c import *;from fin_t import *
PAPER=np.array([1.,.93,.80],f32);AMB=np.array([1.,.52,.12],f32);ICE=np.array([.50,.90,1.],f32);PX=100.;FT=ImageFont.truetype('mono.ttf',200)
def tile(c):
    im=Image.new('L',(200,280));ImageDraw.Draw(im).text((100,140),c,font=FT,fill=255,anchor='mm');return np.asarray(im)
def glyph(lay,c,xm,f,g):          # one letter hanging in the air
    w=CH*1.42;h=w*1.4;xm=xm+(w-CH)/2;P=np.array([[xm,PLANE,Z0+h/2],[xm-w,PLANE,Z0+h/2],[xm-w,PLANE,Z0-h/2],[xm,PLANE,Z0-h/2]]);q=proj(P,f,W,H)[:,:2].astype(f32);M=cv2.getPerspectiveTransform(np.array([[0,0],[200,0],[200,280],[0,280]],f32),q);np.maximum(lay,cv2.warpPerspective(tile(c),M,(W,H),flags=cv2.INTER_AREA).astype(f32)*(g/255),out=lay)
def frame(f):
    R=ld('fi',f//2*2);col,K,man=look(R,exp=.62,dens=.085,glow=.7);front=man&(R['z']<proj(np.array([[.6,PLANE,Z0]]),f,W,H)[0,2]+.02)
    A=np.zeros((H,W),f32);B=A.copy();V=A.copy();n=int((f-SHOW)/1.15)
    for i,c in enumerate(LINE+'None'):
        if c==' ' or i>n:continue
        fl=1. if i<n-3 else (.4+.6*((f+i)%2));x_=X0-i*CH
        if i<len(LINE):glyph(A,c,x_,f,fl)
        else:
            u=(XV-x_)/G;gone=f>=WIPE[0]+(WIPE[1]-WIPE[0])*min(1,(u+.55)/3.3)
            if not gone:glyph(B,c,x_,f,fl)
    # what he wiped off: it was only dots
    rg=np.random.RandomState(9);bits=np.zeros((H,W,3),f32)
    if WIPE[0]<=f<WIPE[1]+50:
        for i in range(420):
            u=rg.rand(6);ux=u[0]*4*CH;t0=WIPE[0]+(WIPE[1]-WIPE[0])*min(1,(ux/G+.55)/3.3)+u[1]*2;a=(f-t0)/24.
            if a<0:continue
            vx=-.55*u[2]-.05;vy=.25*(u[3]-.6);vz=.55*(u[4]-.25);z=Z0+(u[5]-.5)*.10+vz*a-4.9*a*a*.62;xx=XV-ux+vx*a;yy=PLANE+vy*a
            if z<.02:z=.02+abs(math.sin(a*9+i))*.10*max(0,1-a*.7)
            q=proj(np.array([[xx,yy,z]]),f,W,H)[0];r=(1.6+3.2*u[2])*S*max(0,1-max(0,a-.7)*.9)
            if r>.4:cv2.circle(bits,(int(q[0]*16),int(q[1]*16)),int(r*16),tuple(float(v)*(1.4-.5*min(1,a)) for v in ICE),-1,cv2.LINE_AA,4)
    if f>=W0-2:                    # his own handwriting
        _,ST=pen(f)
        for k,p,s,q in ST:
            if k<=0:continue
            u=np.linspace(0,q,max(2,int(q*40)));pts=np.stack([np.interp(u,s,p[:,0]),np.interp(u,s,p[:,1])],1);qx=proj(np.array([P3(*v) for v in pts]),f,W,H)[:,:2];wob=.8*S*np.sin(np.arange(len(qx))*.9+(f//3)*1.7);cv2.polylines(V,[np.int32((qx+wob[:,None])*16)],False,1.,max(2,int(8.5*S)),cv2.LINE_AA,4)
    cur=np.zeros((H,W),f32)
    if PULL-8<f<W0 and (f//7)%2==0:q=proj(np.array([[XV-.01,PLANE,Z0+.05],[XV-.055,PLANE,Z0+.05],[XV-.055,PLANE,Z0-.055],[XV-.01,PLANE,Z0-.055]]),f,W,H)[:,:2];cv2.fillConvexPoly(cur,np.int32(q*16),1.,cv2.LINE_AA,4)
    vis=(~front).astype(f32);vis=blur(vis,.8*S);warm=ez(W0,WEND,f);fade=1-.35*ez(TURN+6,N-10,f);c1=ICE*(1-warm)+PAPER*warm
    for L_,c,g in((A,c1,1.15),(B,ICE,1.9),(cur,PAPER,1.4),(V,AMB*1.15,2.0)):
        if not L_.any():continue
        t=L_*vis*fade;m=np.clip(t,0,1)[...,None];col=col*(1-m)+c*g*m;gl=L_*fade;col=col+c*(blur(gl,9*S)*.55*vis+blur(gl,48*S)*.75)[...,None]*(1.3 if L_ is V or L_ is B else .8)
    col=col+bits*vis[...,None]+blur(bits,10*S)*.6
    return col,.78
if __name__=='__main__':go('fi',N,frame)
