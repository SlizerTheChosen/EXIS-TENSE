from kit_r import *;from wai_t import *;from sdf import *
bpy_l={}
def umbrella():
    O=her();[bpy.data.objects.remove(o,do_unlink=True) for o in O[:-2]];return O[-2:]
def her(legs=None,wind=0.,la=((22,3,112),(22,-3,87))):
    P=char.body(((-23,-3,114),(-10,-20,121)),la,**(dict(legs=legs,hem=54,wind=wind) if legs else {}));out=[]
    dk=bl.mat('hcoat',(.05,.17,.20),.6);bk=bl.mat('hdark',(.02,.025,.04),.6);sk=bl.mat('hskin',(.80,.66,.56),.9);rd=bl.mat('umb',(.72,.018,.022),.5);bpy.data.materials['umb'].use_backface_culling=False
    for k,(v,f) in P.items():out.append(bl.add('h'+k,v,f,dk if k in('coat',) else bk,dict(coat=7,trouser=8,boot=9,shirt=10)[k]))
    hd=mesh(lambda Q:su(su(ell(Q,(0,9.0,5.0),(7.0,8.6,8.4)),ell(Q,(0,3.6,-3.5),(5.2,5.2,7.6)),2.5),cap(Q,(0,9.0,-7),(0,10.5,-20),3.9,4.8),2.6),(-9,-6,-22),(9,20,15),.4)
    def hair(Q):
        X=np.abs(Q[0]);d=ell(Q,(0,10.6,4.2),(9.0,9.8,10.6));d=su(d,box((X,Q[1],Q[2]),(6.6+.0*X,9.5,-4.6),(2.0,5.6,5.4),1.6)-.10*np.maximum(0,-Q[2]),2.2);d=su(d,box(Q,(0,16.5,-4.5),(6.5,2.4,5.6),1.8),2.)
        c=np.maximum(np.maximum(X-6.1,Q[2]-5.0+.05*(Q[0]-3)**2),Q[1]-7.5);return ss(d,c,.5)
    hr=mesh(hair,(-11,-3,-16),(11,24,17),.4);O=np.array([0,-6.5,164.])
    out.append(bl.add('hhead',hd[0]*1.05+O,hd[1],sk,1));out.append(bl.add('hhair',hr[0]*1.05+O,hr[1],bk,6))
    h=char.hand(side=1,curl=(1.3,1.35,1.4,1.4),spread=.3,s=.25);out.append(bl.add('hhand',h[0]*.85@np.array([[1,0,0],[0,.9,.4],[0,-.4,.9]]).T+np.array([-10,-20,121]),h[1],sk,1))
    n=8;V=[];F=[];r_=62;top=np.array([-6,-6,214.])
    for i in range(n*6+1):
        a=2*np.pi*i/(n*6);sc=1-.055*(1-abs(np.cos(a*n/2)))
        for j in range(9):q=j/8;V.append(top+np.array([r_*q*sc*np.cos(a),r_*q*sc*np.sin(a),-30*q**2.1]))
    for i in range(n*6):
        for j in range(8):p=i*9+j;F+=[[p,p+1,p+10],[p,p+10,p+9]]
    out.append(bl.add('umbrella',V,F,rd,12))
    st=mesh(lambda Q:cap(Q,(-10,-21,118),(-6,-6,216),.75,.65),(-14,-25,114),(-2,-2,220),.4);out.append(bl.add('shaft',*st,bk,13));return out
def setup(p,s):
    if p==2:
        her();bpy_l['k']=bl.area((-1.6,-2.2,2.2),(0,0,1.4),.5,(1,.9,.8),80);bl.area((1.6,.2,2.2),(0,0,1.4),.5,(.3,.8,1),70);return
    s1.station(s);board('LAST TRAIN   1 MIN')
    if p==0:bl.area((-.9,-1.2,3.2),(-.4,0,1.1),.3,(1,.56,.20),70);bl.area((1.4,1.4,2.6),(-.3,0,1.),.4,(.2,.85,1),90)
    if p==1:bl.area((-1.2,-.8,2.2),(-.1,-.1,1.6),.25,(1,.56,.20),28);bl.area((1.1,.5,2.0),(0,0,1.6),.3,(.2,.85,1),50);bl.area((.5,-1.2,1.),(0,-.1,1.5),.5,(.3,.5,.6),3)
    if p==3:bl.area((-1.1,.4,2.1),(0,0,1.6),.3,(.2,.85,1),45);bpy_l['t']=bl.area((1.8,-2.4,1.5),(0,0,1.6),.35,(1,.86,.62),1)
def build(f,p):
    if p==0:
        k=f/107;r=1.2*math.sin(f*.11);g=ez(40,48,f)*(1-ez(74,80,f));P=char.full(dict(lid=.85,browup=.2,mouth=.12,gaze=(0,.1)),ra=((-24,2,112),(-23,-7,88)),la=((24,2,112),(23,-7,88)),yaw=-10+62*g+3*math.sin(f*.07),pitch=4-16*g)
        O=bl.man(P,rz=math.radians(62))
        for o in O:o.rotation_euler=(math.radians(r*.5),0,math.radians(62+r));o.location=(-.25,.55,0)
        return O+[bl.cam((.95-.10*k,-3.75+.55*k,.62+.05*k),(-.45,.6,1.52),lens=21,roll=-3)]
    if p==1:
        t=f-108;a=ez(8,18,t);b=ez(44,52,t);c=ez(72,80,t);j=.7*math.sin(f*.13);bl_=t in(30,31,60,61)
        P=char.full(dict(lid=(.95+.15*a) if not bl_ else .1,browin=-.15*c+.1,browup=.25+.3*a-.1*b+.2*c,mouth=.12+.12*a*(1-b)+.1*c,gaze=(.5*a*(1-b)-.55*b*(1-c)+.1*c,.55*a*(1-b)-.45*c)),yaw=8+18*a*(1-b)-24*b*(1-c)-4*c+j,pitch=6-15*a*(1-b)+10*c,roll=2*c+j*.6)
        return bl.man(P)+[bl.cam((.12,-1.18+.10*t/96,1.36),(-.12,.0,1.69),lens=30,roll=4)]
    if p==2:
        t=(f-204)/119.;k=t*t*(3-2*t);return [bl.cam(mix((.35,-4.6,1.0),(.0,-.92,1.60),k**.8),mix((0,0,1.25),(0,-.1,1.67),k**.6),lens=mix(30,46,k),roll=-4+5*k)]
    t=f-324;a=ez(6,16,t);bpy_l['t'].data.energy=4+330*(t/60)**2.2;bpy_l['t'].location=(2.0-1.2*t/60,-3.0+1.1*t/60,1.5)
    P=char.full(dict(lid=.95+.25*a,browup=.3+.45*a,browin=-.1,mouth=.15+.28*a,smile=.75*ez(22,40,t),gaze=(.45*a,.02)),yaw=-14+32*a,pitch=3-5*a);return bl.man(P)+[bl.cam((.06,-1.0+.12*t/60,1.60),(-.02,0,1.645),lens=48,roll=-3)]
if __name__=='__main__':run('wa',N,part,setup,build)
