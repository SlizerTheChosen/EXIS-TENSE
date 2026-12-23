import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,bpy,math,char,bl,s1;from cnt_t import *
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
W=int(A[0]);H=W*9//16;sh,ns=(int(A[1]),int(A[2])) if len(A)>2 else (0,1);only=[int(v) for v in A[3:]];D='cache/ct%d'%W;os.makedirs(D,exist_ok=True)
L=only or [9999]+sorted({src(f) for f in range(N)});cur=None;obj=[]
for n,f in enumerate(L):
    if n%ns!=sh or (not only and os.path.exists(D+'/%04d.npz'%f)):continue
    p=2 if f==9999 else 0 if f<A1 else 1
    if p!=cur:
        s=bl.reset(W,H,20 if W>1000 else 10);s.render.use_persistent_data=True;cur=p;obj=[]
        if p==0:
            s1.station(s);bl.area((-1.1,-.9,2.1),(-.1,-.1,1.55),.25,(1,.56,.20),30);bl.area((1.1,.4,2.0),(0,0,1.6),.3,(.2,.85,1),55);bl.area((.3,-1.2,1.),(0,-.1,1.5),.5,(.3,.5,.6),3);bl.cam((.02,-1.12,1.55),(-.055,0,1.565),lens=37,roll=2)
        elif p==1:
            bl.area((-.8,-.8,1.95),(0,-.1,1.6),.25,(1,.56,.20),24);bl.area((.9,.1,1.9),(0,0,1.6),.25,(.2,.85,1),34);bl.cam((0,-.95,1.60),(0,0,1.595),lens=44)
        else:
            s1.station(s);bl.area((-1.6,-1.2,1.2),(-.4,.2,0),.4,(1,.56,.20),16);bl.area((.9,1.3,1.6),(-.3,.2,0),.4,(.2,.85,1),26);bl.cam((-.35,-.25,1.45),(-.35,.18,0),lens=26,roll=4)
    for o in obj:bpy.data.objects.remove(o,do_unlink=True)
    obj=[]
    if p==0:
        o_=[1-ez(u-3,u+1,f) for u in UP];cu=tuple(.08+1.45*o_[i+1] for i in range(4));k=ez(52,60,f);u=.4*math.sin(f*1.7)
        hd=dict(lid=1.1-.2*k,browin=.25*(1-k),browup=.5-.1*k,mouth=.30-.12*k,smile=.55*k,gaze=(-.62,-.10+.05*math.sin(f*.8)))
        obj=bl.man(char.full(hd,ra=((-33,-10,120),(-20+u*.3,-31,140+u)),yaw=-13,pitch=6,roll=2*k,palm=((.30,.95,.05),None),hkw=(dict(curl=cu,spread=.5+1.5*ez(20,52,f),thumb=1.7*o_[0]+.05,s=.13),{})))
    elif p==1:
        k=ez(92,106,f);q=ez(134,146,f);hd=dict(lid=(1.15-.3*k+.15*q) if f not in(108,) else .1,browin=-.05,browup=.75-.4*k+.35*q,mouth=.35-.2*k+.1*q,smile=.75*k*(1-q),gaze=(.05*math.sin(f*.5),0))
        obj=bl.man(char.full(hd,yaw=5*math.sin(f*.06)+6*ez(104,112,f)-9*ez(122,130,f),pitch=2,roll=5*math.sin(f*.05)))
    e=D+'/t%d.exr'%sh;bl.render(e);R=bl.load(e);t=D+'/p%04d_%d.npz'%(f,sh);np.savez(t,rgb=R['rgb'].astype(np.float16),z=R['z'].astype(np.float16),id=R['id'].astype(np.int16),n=R['n'].astype(np.float16),p=R['p'].astype(np.float32));os.replace(t,D+'/%04d.npz'%f);print('POSE',f,flush=True)
