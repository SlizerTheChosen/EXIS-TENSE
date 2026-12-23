"""He is built here. Units: cm, facing -Y, origin between the eyes for the head; feet for the body."""
import numpy as np
from sdf import *
rng=np.random.RandomState(7)
def tube(pts,rad,flat=1.0,n=7,up=(0,0,1)):
    pts=np.array(pts,float);m=len(pts);T=np.gradient(pts,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]
    v=[];f=[]
    for i in range(m):
        a=np.cross(T[i],up);a/=np.linalg.norm(a)+1e-9;b=np.cross(a,T[i])
        for k in range(n):
            t=2*np.pi*k/n; v.append(pts[i]+rad[i]*(np.cos(t)*a+flat*np.sin(t)*b))
    for i in range(m-1):
        for k in range(n):
            p=i*n+k;q=i*n+(k+1)%n;f+=[[p,q,q+n],[p,q+n,p+n]]
    return np.array(v),np.array(f)
def join(L):
    v=[];f=[];o=0
    for a,b in L: v.append(a);f.append(b+o);o+=len(a)
    return np.concatenate(v),np.concatenate(f)
def bez(a,b,c,n=8):
    t=np.linspace(0,1,n)[:,None];a,b,c=map(np.array,(a,b,c));return (1-t)**2*a+2*t*(1-t)*b+t*t*c

def head(mouth=.15,smile=0.,lid=.75,browin=.6,browup=0.,gaze=(0,0),s=.22):
    E=3.15
    def skin(P):
        X=(np.abs(P[0]),P[1],P[2])
        d=ell(P,(0,9.6,5.6),(7.3,9.0,7.4))
        d=su(d,ell(P,(0,3.6,-2.5),(5.7,5.6,8.2)),2.5)
        d=su(d,cap(X,(5.7,8.0,-4.6),(1.5,1.0,-10.6-mouth*1.2),1.5,1.35),1.6)       # jaw
        d=su(d,box(P,(0,.2,-10.9-mouth*1.2),(1.5,1.1,1.1),.8),1.3)              # chin
        d=su(d,ell(X,(4.5,1.8,-2.6),(1.7,2.0,1.1)),1.3)                          # cheekbone
        d=su(d,cap(X,(.6,-.75,1.75),(4.7,1.1,2.1),1.0,.9),1.0)                      # brow ridge
        d=ss(d,ell(X,(E,-1.6,.05),(1.95,1.9,1.15)),.9)                             # sockets
        d=ss(d,ell(X,(4.6,-.6,-6.2),(1.5,2.2,2.4)),1.6)                            # hollow cheeks
        d=su(d,cap(P,(0,-.9,1.0),(0,-3.5,-3.7),.62,.95),.75)                     # nose
        d=su(d,ell(X,(1.05,-2.0,-4.0),(.72,1.0,.68)),.4)
        d=ss(d,ell(X,(.6,-2.6,-4.75),(.35,.6,.3)),.2)
        w=2.35+smile*.7
        mz=-7.0+smile*.10*np.abs(P[0])**1.5-(1-smile)*.03*np.abs(P[0])**1.5
        d=su(d,ell((P[0],P[1],P[2]-mz-.42),(0,-1.25,0),(w,.95,.5)),.45)
        d=su(d,ell((P[0],P[1],P[2]-mz+.55+mouth*1.3),(0,-1.1,0),(w*.82,.95,.6)),.45)
        d=ss(d,ell((P[0],P[1],P[2]-mz+.03+mouth*.6),(0,-2.0,0),(w*.95,2.0,.10+mouth*1.0)),.15)
        d=su(d,ell(X,(5.6,9.6,-2.5),(1.5,3.4,4.0)),1.8); d=su(d,ell(X,(7.0,9.2,-1.6),(.8,1.9,3.0)),.7); d=ss(d,ell(X,(7.8,8.5,-1.3),(.55,1.1,1.9)),.3) # ears
        d=su(d,cap(P,(0,9.0,-7),(0,10.5,-20),4.7,5.4),2.6)
        return d
    parts={}
    parts['skin']=mesh(skin,(-9.5,-6,-19),(9.5,20.5,14),s)
    L=[];S=[];I=[];U=[];K=[]
    for sx in(-1,1):
        c=(sx*E,.95,0.05)
        S.append(mesh(lambda P:sph(P,c,1.62),(c[0]-2,c[1]-2,c[2]-2),(c[0]+2,c[1]+2,c[2]+2),.12))
        up=.25+lid*.85; lo=-.72-.1*lid+smile*.25
        def lids(P):
            sh=np.maximum(sph(P,c,1.86),-sph(P,c,1.60))
            t=sx*(P[0]-c[0])*.12
            return np.maximum(sh,-np.maximum(P[2]-c[2]-up+.13*(P[0]-c[0])**2-t,lo+.10*(P[0]-c[0])**2-(P[2]-c[2])+t*.6))
        L.append(mesh(lids,(c[0]-2.1,c[1]-2.1,c[2]-2.1),(c[0]+2.1,c[1]+2.1,c[2]+2.1),.09))
        g=np.array([gaze[0]*.6,-1,gaze[1]*.6]);g/=np.linalg.norm(g);cc=np.array(c)
        for r,off,out in((.80,1.44,I),(.40,1.50,U)):
            q=cc+g*off; out.append(mesh(lambda P:np.maximum(sph(P,q,r),sph(P,cc,1.62+.03+(.03 if r<.5 else 0))),q-1.1,q+1.1,.06))
        q=cc+np.array([-.32,-1.60,.36]); K.append(mesh(lambda P:sph(P,q,.19),q-.4,q+.4,.05))
        x=np.linspace(-1.55,1.7,12); lash=[(c[0]+sx*a,c[1]-np.sqrt(max(1.9**2-a*a-.4,0.1)),c[2]+up-.13*a*a+a*.12) for a in x]
        U.append(tube(lash,.05+.17*np.clip((x+1.6)/2.6,0,1),n=6))
        x=np.linspace(-1.9,2.7,12);u=(x+1.9)/4.6
        br=[(c[0]+sx*a,-1.05+.13*(a+1)**2,c[2]+2.35+browup+.55*np.sin(u[i]*2.6)-browin*.9*(1-u[i])**2+.25*u[i]) for i,a in enumerate(x)]
        parts.setdefault('brow_',[]).append(tube(br,.18+.52*np.sin(np.pi*np.clip(u*.8+.16,0,1))**.8,flat=.6,n=8,up=(0,1,0)))
    parts['skin']=join([parts['skin']]+L); parts['sclera']=join(S);parts['iris']=join(I);parts['pupil']=join(U);parts['glint']=join(K)
    H=parts.pop('brow_')
    # hair: chunky swept locks
    r=np.random.RandomState(3)
    def scalp(P):
        d=ell(P,(0,10.4,6.3),(7.75,9.2,7.9)); 
        cut=(P[2]-2.0)-np.clip((6-P[1])*.62,0,4.6)+np.clip((P[1]-10)*1.1,0,7.5)
        return np.maximum(d,-cut)
    H.append(mesh(scalp,(-9,-1,-8),(9,21,16),.3))
    for i in range(150):
        a=r.uniform(-1,1)*2.7; e=r.uniform(.05,1.25)
        n=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)])
        p=np.array([0,10.4,6.3])+n*np.array([7.4,8.8,7.5])
        if p[2]<4.4+max(0,(4-p[1])*.55) and p[1]<8: continue
        if p[2]<-1: continue
        fr=max(0,-n[1]); L0=r.uniform(3.2,6.2)
        sweep=np.array([.75+.3*r.randn(),-.15+.25*r.randn(),.15])*(.6+fr)+np.array([0,.9*(1-fr),-.5*(1-fr)])
        end=p+n*L0*.42+sweep*L0*.75-np.array([0,0,.12*L0*(1-e)])
        mid=p+n*L0*.62+sweep*L0*.2
        q=bez(p-n*.6,mid,end,8); rad=r.uniform(.8,1.35)*np.array([.9,1.1,1.1,1,.85,.62,.36,.05])
        H.append(tube(q,rad,flat=.55,n=6,up=n+1e-3))
    for i in range(60):
        a=r.uniform(-1.25,1.25);z0=r.uniform(-3.5,6.5);k=np.sqrt(max(.05,1-((z0-6.3)/9.5)**2));p=np.array([np.sin(a)*7.5*k,10.4+np.cos(a)*8.9*k,z0]);L=r.uniform(2.6,4.4)
        e=p+np.array([np.sin(a)*.5+r.randn()*.5,np.cos(a)*.5,-L]);m=p+np.array([np.sin(a),np.cos(a)*1.1,-L*.3])
        H.append(tube(bez(p+np.array([0,-.6,.8]),m,e,7),r.uniform(.8,1.2)*np.array([.8,1.1,1.1,.95,.7,.4,.05]),flat=.5,n=6,up=(np.sin(a),np.cos(a),0)))
    for i in range(16):
        u=(i/15-.45)*1.9; p=np.array([u*5.6,1.6+1.6*u*u,9.6-.8*u*u]); L=r.uniform(4.2,7.2)*(1-.25*abs(u-.2))
        e=p+np.array([1.2+1.5*u+r.randn()*.7,-2.1+.9*abs(u),-L]); m=p+np.array([.2*u,-2.9,-L*.25])
        H.append(tube(bez(p+np.array([0,1.5,1.2]),m,e,9),r.uniform(.75,1.15)*np.array([.9,1.15,1.2,1.1,.95,.78,.55,.3,.04]),flat=.45,n=6,up=(1,0,0)))
    parts['hair']=join(H)
    return parts

def hand(side=1,curl=(.15,.12,.15,.22),spread=1.,thumb=.3,s=.13):
    """palm faces -Y, fingers up +Z, wrist at origin. side=+1: thumb to +X"""
    def f(P):
        P=(P[0]*side,P[1],P[2])
        d=box(P,(0,0,5.0),(4.0,1.35,4.6),1.25)
        d=su(d,cap(P,(0,0,-6),(0,0,1.5),2.6,2.7),1.6)
        d=su(d,ell(P,(2.6,-1.1,3.4),(1.9,1.3,3.0)),1.0)
        for i,(x,l,r) in enumerate(((3.0,7.4,.92),(1.0,8.3,.95),(-1.0,7.7,.92),(-2.9,6.0,.8))):
            p=np.array([x,0,9.0]);ang=0;c=curl[i];sp=(x-.1)*.055*spread
            for k,fr in enumerate((.46,.31,.25)):
                ang+=c*(1 if k==0 else 1.25)
                q=p+l*fr*np.array([np.sin(sp),-np.sin(ang),np.cos(ang)]);d=su(d,cap(P,p,q,r-.05*k,r-.05*(k+1)),.32);p=q
        p=np.array([3.2,-.5,2.6]);q=p+np.array([2.9,-.9*(1+thumb),2.9]);d=su(d,cap(P,p,q,1.35,1.1),.9)
        d=su(d,cap(P,q,q+np.array([1.0,-1.1*thumb,3.3]),1.08,.85),.3)
        return d
    return mesh(f,(-9,-10,-6),(9,3,19),s)

def rotm(a,b): # rotate a->b
    a=np.array(a,float)/np.linalg.norm(a);b=np.array(b,float)/np.linalg.norm(b);v=np.cross(a,b);c=a@b
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c+1e-9)

def body(ra=None,la=None,s=1.0,legs=None,hem=50,wind=0.):
    """long coat. ra/la = (elbow,wrist) targets in cm for his right(-X)/left(+X) arms."""
    ra=ra or((-25,3,112),(-26,-5,86)); la=la or((25,3,112),(26,-5,86))
    def coat(P):
        x,y,z=P; t=np.clip((z-55)/90,0,1); y=y-wind*np.clip((118-z)/50,0,1.6)**1.5; P=(x,y,z)
        w=24-9.5*np.sin(np.clip(t,0,1)*np.pi*.60)+4.0*t*t*t; dp=15.5-5.0*t
        a=np.arctan2(y,x)
        fold=(1-t)**1.2*(1.9*np.abs(np.sin(a*4.5+z*.02))+.9*np.sin(a*13+1.3))+.35*np.sin(z*.30+x*.35+3*np.sin(x*.1))*np.clip(t*1.6,0,1)
        q=np.sqrt((x/w)**2+(y/dp)**2); d=(q-1)*np.minimum(w,dp)*.8-fold
        d=np.maximum(d,np.maximum(hem-z,z-139)); 
        d=su(d,np.minimum(cap(P,(-3,2.5,146),(-16.5,2,137.5),5.2,5.6),cap(P,(3,2.5,146),(16.5,2,137.5),5.2,5.6)),5)
        d=su(d,cap(P,(0,2.5,140),(0,3.5,150),6.8,6.6),3)
        y=P[1]+wind*np.clip((118-z)/50,0,1.6)**1.5; P=(x,y,z)
        for (e,wr),sx in((ra,-1),(la,1)):
            wob=.5*np.sin(z*.55+x*.3)
            d=su(d,cap(P,(sx*17.5,2,136.5),e,5.6,4.9)-wob*.5,3.0);d=su(d,cap(P,e,wr,4.8,4.4)-wob*.7,1.5)
            u=np.array(wr,float)-np.array(e,float);u/=np.linalg.norm(u);d=su(d,cap(P,np.array(wr)-u*2.5,np.array(wr)+u*.4,5.0),.4)
        d=su(d,ell(P,(0,1.5,136),(14,9.5,9)),4)
        # front opening
        d=ss(d,box(P,(1.5,-16,75),(.7,9,42)),.6)
        return d
    lo=[min(-34,ra[0][0]-8,ra[1][0]-8),min(-22,ra[1][1]-9,la[1][1]-9,ra[0][1]-9,la[0][1]-9),44];hi=[max(34,la[0][0]+8,la[1][0]+8),24+max(0,wind*1.7),max(158,ra[1][2]+8,la[1][2]+8)]
    parts={'coat':mesh(coat,lo,hi,s)}
    def collar(P):
        x,y,z=P; h=(z-145)/12
        r0=7.4+3.2*np.clip(h,0,1.2); q=np.sqrt(x*x+((y-3.2)*.95)**2)
        d=np.abs(q-r0)-.75; top=158.5-np.clip(-(y-1),0,12)*.7+1.2*np.abs(x)*.12
        d=np.maximum(d*.9,np.maximum(139-z,z-top))
        gap=np.maximum(np.abs(x-.4)-1.2-np.clip(z-145,0,20)*.42,y+1)
        return ss(d,gap,.5)
    parts['coat']=join([parts['coat'],mesh(collar,(-14,-12,137),(14,18,160),.35)])
    if legs is not None:
        L_=[];BB=[]
        for (h,k,a,toe) in legs:
            h,k,a,toe=[np.array(v,float) for v in(h,k,a,toe)];pt=np.stack([h,k,a]);lo_=pt.min(0)-10;hi_=pt.max(0)+10
            L_.append(mesh(lambda P:su(cap(P,h,k,7.6,6.0),cap(P,k,a,6.0,4.6),2.5),lo_,hi_,.9))
            pt=np.stack([a,toe]);BB.append(mesh(lambda P:su(cap(P,a+(k-a)*.16,a,5.4,5.0),cap(P,a+(toe-a)*.12,toe,4.6,3.9),2.5),pt.min(0)-13,pt.max(0)+13,.8))
        parts['trouser']=join(L_);parts['boot']=join(BB)
    def legs_(P):
        d=1e3
        for sx in(-1,1): d=np.minimum(d,cap(P,(sx*8.5,1,62),(sx*9.5,1.5,12),7.2,5.2)-.35*np.sin(P[2]*.5+sx))
        return d
    if legs is None:parts['trouser']=mesh(legs_,(-20,-10,8),(20,12,66),.8)
    def boots(P):
        d=1e3
        for sx in(-1,1):
            b=su(cap(P,(sx*9.5,2,16),(sx*9.8,2,6),5.6,5.0),ell(P,(sx*10.8,-7,4.2),(4.9,11.5,4.6)),2.5);d=np.minimum(d,np.maximum(b,-P[2]+.2))
        return d
    if legs is None:parts['boot']=mesh(boots,(-22,-22,-1),(22,10,20),.7)
    B=[mesh(lambda P:ell(P,(5.2,-9.6-(130-z0)*.055,z0),(1.5,1.6,1.5)),(3,-18,z0-2.5),(8,-5,z0+2.5),.25) for z0 in((130,116,102,88) if not wind else (130,116))]
    parts['boot']=join([parts['boot']]+B)
    # undershirt block
    parts['shirt']=mesh(lambda P:cap(P,(0,3,128),(0,3.6,149),8.2,6.6),(-10,-8,118),(10,14,158),.6)
    return parts
def full(headkw={},ra=None,la=None,bodykw={},hands=(True,True),hkw=({},{}),yaw=0,pitch=0,roll=0,palm=(None,None)):
    B=body(ra,la,**bodykw)
    ry,rp,rr=np.radians([yaw,pitch,roll]);Rz=np.array([[np.cos(ry),-np.sin(ry),0],[np.sin(ry),np.cos(ry),0],[0,0,1]])
    Rx=np.array([[1,0,0],[0,np.cos(rp),-np.sin(rp)],[0,np.sin(rp),np.cos(rp)]]);Ry=np.array([[np.cos(rr),0,np.sin(rr)],[0,1,0],[-np.sin(rr),0,np.cos(rr)]])
    R=Rz@Rx@Ry;piv=np.array([0,10.5,-12.])
    for k,(v,f) in head(**headkw).items(): B[k]=((v-piv)*1.12@R.T+piv+np.array([0,-6.5,167.5]),f)
    ra=ra or((-25,3,112),(-26,-5,86)); la=la or((25,3,112),(26,-5,86));HS=[]
    for i,(e,w) in enumerate((ra,la)):
        if not hands[i]:continue
        side=1 if i==0 else -1
        v,f=hand(side=side,**hkw[i])
        u=np.array(w,float)-np.array(e,float);M=rotm((0,0,1),u)
        if palm[i] is not None:
            u/=np.linalg.norm(u);n=np.array(palm[i],float);n-=u*(n@u);n/=np.linalg.norm(n)
            M=np.stack([np.cross(-n,u),-n,u],1) # x, y(back), z
        else:
            M=M@np.array([[0,side,0],[-side,0,0],[0,0,1]])
        v=v@M.T+np.array(w)+np.array(u)/np.linalg.norm(u)*2.5
        HS.append((v,f if np.linalg.det(M)>0 else f[:,::-1]))
    if HS: B['skin']=join([B['skin']]+HS)
    return B
