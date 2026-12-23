from kit_r import *;from dor_t import *;from run_t import gait
B_={}
def setup(p,s):
    if p==0:
        w=bl.mat('train',(.05,.06,.11),.45);y=bl.mat('stripe',(1,.62,.08),1,emit=1.3);d=bl.mat('door',(.09,.10,.17),.4);g=bl.mat('glass',(.02,.05,.06),.2)
        for sx in(-1,1):bl.boxo('wall',(sx*2.95,-1.8,1.3),(2.1,.05,2.6),w,40);bl.boxo('st',(sx*2.95,-1.74,.86),(2.1,.012,.05),y,42);bl.boxo('fr',(sx*.89,-1.755,1.08),(.045,.05,1.22),d,41)
        bl.boxo('top',(0,-1.8,3.1),(.86,.05,.85),w,40);bl.boxo('frt',(0,-1.755,2.28),(.93,.05,.05),d,41);bl.boxo('floor',(0,1.4,-.06),(6,3.1,.06),bl.mat('floor',(.20,.23,.25),.16,spec=.6),21)
        for sx in(-1,1):
            for i in range(2):bl.boxo('win',(sx*(1.75+1.15*i),-1.745,1.62),(.42,.012,.42),g,50)
        c=bpy.data.curves.new('dt','FONT');c.body='LAST TRAIN';c.size=.24;c.align_x='CENTER';c.align_y='CENTER';o=bpy.data.objects.new('dt',c);s.collection.objects.link(o);o.location=(0,-1.735,2.62);o.rotation_euler=(math.pi/2,0,math.pi);c.materials.append(bl.mat('boardt',(1.,.50,.10),1,emit=6));o.pass_index=32
        B_['d']=[(bl.boxo('leaf',(0,-1.83,1.08),(.42,.03,1.17),d,43),bl.boxo('lg',(0,-1.79,1.5),(.24,.01,.46),g,50),sx) for sx in(-1,1)]
        B_['l']=bl.area((0,-2.3,1.5),(0,0,1.3),1.3,(1,.95,.86),1,2.0);bl.area((-1.6,1.8,2.6),(0,0,1.4),.3,(1,.45,.16),26);bl.area((2.4,2.6,2.6),(0,0,1.4),.3,(.2,.85,1),40);return
    s1.station(s);dk=bl.mat('met',(.06,.07,.08),.4)
    for i in range(-1,7):
        y=8.2+STEP*i;bl.boxo('bench2',(-2.55,y,.48),(.30,.95,.045),bl.mat('bn',(.30,.13,.05),.5),28);[bl.boxo('leg2',(-2.55,y+d,.22),(.22,.04,.22),dk,28) for d in(-.7,.7)]
        x=-2.62;z=2.05;bl.boxo('bd2',(x-.02,y,z),(.05,.98,.19),bl.mat('boardb',(.012,.012,.016),.5),31);c=bpy.data.curves.new('bt','FONT');c.body='LAST TRAIN  1 MIN';c.size=.205;c.align_x='CENTER';c.align_y='CENTER';o=bpy.data.objects.new('bt',c);s.collection.objects.link(o);o.location=(x+.045,y,z);o.rotation_euler=(math.pi/2,0,math.pi/2);c.materials.append(bl.mat('boardt',(1.,.50,.10),1,emit=6));o.pass_index=32
        bl.area((-1.2,y,3.6),(-2.4,y,.8),.4,(1,.62,.26),55)
        if i<=3:                                    # from the third pass on, someone is standing there
            for o in bl.man(B_.setdefault('w',char.full(dict(lid=.95,browup=.1,mouth=.10,gaze=(.0,0)),ra=((-24,2,112),(-23,-7,88)),la=((24,2,112),(23,-7,88)),yaw=0,pitch=3)),loc=(-1.75,y-1.55,0),rz=math.pi/2):o.pass_index+=0
    B_['k']=bl.area((0,0,0),(0,1,0),.35,(1,.56,.20),40);B_['r']=bl.area((0,0,0),(0,1,0),.4,(.2,.85,1),50)
def build(f,p):
    if p==0:
        o=ez(OPEN,OPEN+26,f);sh_=.012*math.sin(f*2.2)*math.exp(-abs(f-OPEN)*.25)
        for a,b,sx in B_['d']:a.location.x=b.location.x=sx*(.425+.80*o)+sh_
        B_['l'].data.energy=2+150*ez(OPEN+2,OPEN+22,f);k=ez(58,70,f);h=ez(24,40,f)*(1-ez(56,66,f));w=.4*math.sin(f*.3)
        P=char.full(dict(lid=1.,mouth=.4),ra=(mix((-25,2,112),(-27,-9,119),h),mix((-25,-6,87),(-21,-31,126),h)),la=((25,2,112),(25,-6,87)),yaw=2*math.sin(f*.1),pitch=2+3*h-5*k,roll=w)
        O=bl.man(P)
        for q in O:q.location=(0,-.10-.12*h+.42*k,0)
        return O+[bl.cam((.95-.15*f/A1,2.45-.30*f/A1,1.30),(.0,-1.75,1.36),lens=27,roll=2)]
    t=f-A1;y=33.6-5.6*t/24;Lg,Ar,low=gait(2.62*2*math.pi/24*t);hd=dict(lid=1.12,browin=-.1,browup=.75,mouth=.7+.2*math.sin(t*.6),gaze=(-.55*ez(50,54,t)+.55*ez(66,70,t)-.6*ez(88,92,t),0))
    tr=-46*ez(50,55,t)*(1-ez(66,71,t))-52*ez(88,93,t)
    P=char.full(hd,ra=Ar[0],la=Ar[1],bodykw=dict(legs=Lg,hem=58,wind=16,s=1.25),hands=(True,True),hkw=(dict(curl=(.75,.8,.85,.9),spread=.6,s=.22),)*2,yaw=tr,pitch=4);M=Matrix.Translation((-.55,y,.035*abs(math.sin(2.62*2*math.pi/24*t))-low*.01))@Matrix.Rotation(.2,4,'X');O=bl.man(P)
    for q in O:q.matrix_world=M
    aim(B_['k'],(1.2,y-1.6,2.2),(-.55,y,1.2));aim(B_['r'],(-.6,y+1.6,2.3),(-.55,y,1.2));j=.02*math.sin(t*1.9)
    return O+[bl.cam((2.35,y-.25+.5*ez(0,120,t),1.22+j),(-.8,y-.55,1.20+j*.5),lens=23,roll=2.5*math.sin(t*.21))]
run('do',N,lambda f:0 if f<A1 else 1,setup,build)
