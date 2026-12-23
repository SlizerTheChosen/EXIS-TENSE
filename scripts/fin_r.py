from kit_r import *;from fin_t import *
G={}
def setup(p,s):
    s1.station(s,y0=-40,y1=9);G['l']=bl.area((.75,PLANE-.10,1.50),(.1,.1,1.5),.25,(.5,.9,1.),10,1.6);G['l'].data.shape='RECTANGLE';G['l'].data.size=1.3;G['l'].data.size_y=.12;G['l'].visible_camera=False;G['l'].visible_glossy=False
    bl.area((-1.2,1.0,2.5),(0,0,1.45),.3,(1,.55,.20),26);bl.area((1.7,.9,2.4),(0,0,1.4),.3,(.2,.85,1),22);G['k']=bl.area((.75,1.5,1.9),(0,0,1.62),.3,(1,.70,.38),1)
C1=(.04,1.35,1.4,1.45)
def hand_tip():                # index fingertip in the hand's own space, cm
    c=C1[0];p=np.array([3.0,0,9.0]);a=0;sp=2.9*.055*.4
    for k,fr in enumerate((.46,.31,.25)):a+=c*(1 if k==0 else 1.25);p=p+7.4*fr*np.array([np.sin(sp),-np.sin(a),np.cos(a)])
    p=p+np.array([0,-.3,.8]);p[0]*=-1;return p
def solve(T):
    """elbow and wrist (cm) that put the left index fingertip on T (cm)"""
    S=np.array([17.5,0.,136.5]);w=T+np.array([0,14,-9.]);n0=np.array([0,-.55,-.85])
    for _ in range(30):
        m=S+(w-S)*.5;dist=np.linalg.norm(w-S);bend=math.sqrt(max(0,26.**2-min(dist*.5,25.9)**2));e=m+np.array([.45,.10,-.88])*bend;u=(w-e);u/=np.linalg.norm(u);n=n0-u*(n0@u);n/=np.linalg.norm(n);M=np.stack([np.cross(-n,u),-n,u],1);w=w+.7*(T-(M@hand_tip()+w+u*2.5))
    return tuple(e),tuple(w),tuple(n0)
def build(f,p):
    T=tip(f)*100;idle=ez(RAISE,RAISE+10,f)*(1-ez(WEND+4,WEND+14,f));e,w,n=solve(T);rE,rW=(25,2,112),(24,-7,88);la=(mix(rE,e,idle),mix(rW,w,idle)) if idle>0 else (rE,rW)
    k=ez(TURN,TURN+30,f);hl=ez(TURN-4,TURN+18,f);b_=f in(24,25,86,87,TURN+20,TURN+21);j=.6*math.sin(f*.10)
    look=16*(1-ez(TURN-6,TURN,f));hd=dict(lid=(.95+.22*ez(TURN+18,TURN+30,f)) if not b_ else .1,browin=-.05,browup=.35+.45*ez(TURN+20,TURN+32,f),mouth=.10+.16*ez(TURN+20,TURN+32,f),gaze=(.35*(1-k),.03*k))
    P=char.full(hd,ra=((-25,2,112),(-24,-7,88)),la=la,palm=(None,tuple(mix((-.9,-.3,0),n,idle))),hkw=({},dict(curl=tuple(mix((.35,.4,.45,.5),C1,idle)),spread=.4+.4*(1-idle),thumb=.9*idle+.1,s=.15)),yaw=look*.9+j+52*(hl-k),pitch=2+3*ez(74,84,f)*(1-ez(94,102,f)),roll=j*.5)
    col=(.5,.9,1.) if f<W0 else (1.,.62,.24);G['l'].data.color=col;G['l'].data.energy=[10*ez(SHOW,SHOW+18,f)*(1-.55*ez(WIPE[0],WIPE[1],f)),5+9*ez(W0,WEND,f)][f>=W0];G['k'].data.energy=.5+17*ez(TURN+8,N-14,f)
    O=bl.man(P)
    for o in O:o.location=(0,.02*math.sin(f*.1),0);o.rotation_euler=(0,0,2.76*k)
    l,to,lens,roll=cam(f);return O+[bl.cam(tuple(l),tuple(to),lens=lens,roll=roll)]
run('fi',N,lambda f:0,setup,build)
