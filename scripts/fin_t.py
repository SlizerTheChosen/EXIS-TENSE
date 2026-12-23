"""The choice, 216 frames. The line hangs in the station air. He wipes None away himself, asks who keeps bringing him back, writes the answer, and turns round."""
import math,numpy as np
N=216;SHOW=4;RAISE=34;WIPE=(50,66);PULL=78;W0=100;TURN=166;PLANE=-.50;CH=.088;X0=1.60;Z0=1.47
def ez(a,b,t):t=min(1,max(0,(t-a)/(b-a)));return t*t*(3-2*t)
LINE='waiting_for = ';XV=X0-len(LINE)*CH                      # where the value starts (his right is screen right, minus x)
def _arc(cx,cy,rx,ry,a,b,n=16):return [(cx+rx*math.cos(a+(b-a)*i/(n-1)),cy+ry*math.sin(a+(b-a)*i/(n-1))) for i in range(n)]
G=.150                                                        # letter height, metres
YOU=[(0,[(.02,.62),(.22,.10)]),(0,[(.46,.62),(.10,-.42)]),(1,_arc(.86,.31,.25,.31,math.pi*.55,math.pi*2.6,26)),(2,[(1.30,.62),(1.30,.26)]+_arc(1.51,.22,.21,.22,math.pi,2*math.pi,10)+[(1.72,.62),(1.74,.0)])]
def P3(u,v):return np.array([XV-.02-u*G,PLANE,Z0-.03+v*G])
def _build():
    seq=[];t=W0
    for k,(l,p) in enumerate(YOU):
        p=np.array(p,float);L=np.hypot(*np.diff(p,axis=0).T).sum();d=max(5,L*8.2);seq.append((t,t+d,p));t+=d+3.2
    return seq,t
SEQ,WEND=_build()
def pen(f):
    """fingertip target and how far each stroke is drawn"""
    S=[];pos=None
    for a,b,p in SEQ:
        k=min(1,max(0,(f-a)/(b-a)));s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];q=k*s[-1];at=np.array([np.interp(q,s,p[:,0]),np.interp(q,s,p[:,1])])
        S.append((k,p,s,q))
        if f>=a-3.2 and pos is None or f>=a:pos=at
    return pos if pos is not None else np.array(SEQ[0][2][0]),S
def tip(f):
    """fingertip in metres and how extended the reach is"""
    a=P3(-.35,.35);b=P3(3.0,.30);hold=np.array([XV+.02,-.33,1.26])
    if f<W0-10:
        r=ez(RAISE,RAISE+12,f)*(1-ez(WIPE[1]+2,PULL,f));k=ez(WIPE[0],WIPE[1],f);t=a*(1-k)+b*k;rest=hold*0+np.array([.30,-.10,.92]) if f<RAISE+12 else hold;return rest*(1-r)+t*r
    u,_=pen(f);g=ez(W0-10,W0-2,f);h=ez(WEND+2,WEND+14,f);return (hold*(1-g)+P3(*u)*g)*(1-h)+np.array([.30,-.10,.92])*h
def cam(f):
    k=ez(TURN,N,f);p=f/N;return np.array([.82-.10*p-.28*k,1.62-.10*p-.22*k,1.60+.02*k]),np.array([.42-.30*k,-.55+.40*k,1.485+.12*k]),27+7*k,2.-2*k
def proj(P,f,W,H):
    loc,to,lens,roll=cam(f);z=loc-to;z=z/np.linalg.norm(z);x=np.cross((0,0,1),z);x/=np.linalg.norm(x);y=np.cross(z,x);a=math.radians(roll);x,y=x*math.cos(a)+y*math.sin(a),-x*math.sin(a)+y*math.cos(a)
    q=np.atleast_2d(P)-loc;d=-(q@z);s=W*lens/36;return np.stack([W/2+s*(q@x)/d,H/2-s*(q@y)/d,d],-1)
