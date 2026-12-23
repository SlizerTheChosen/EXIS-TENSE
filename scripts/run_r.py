import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,bpy,math,char,bl,s1;from mathutils import Matrix;from run_t import *
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
W=int(A[0]);H=W*9//16;sh,ns=(int(A[1]),int(A[2])) if len(A)>2 else (0,1);only=[int(v) for v in A[3:]];D='cache/rn%d'%W;os.makedirs(D,exist_ok=True)
L=only or sorted({src(f) for f in range(N)});Y0=24.;PH=2.62*2*math.pi/24
s=bl.reset(W,H,18 if W>1000 else 10);s.render.use_persistent_data=True;s1.station(s,y0=-9,y1=40)
key=bl.area((0,0,0),(0,1,0),.35,(1,.56,.20),40);rim=bl.area((0,0,0),(0,1,0),.5,(.2,.85,1),70);key.visible_glossy=False;rim.visible_glossy=False;bk=bl.mat('shade',(.002,.002,.004),1.);obj=[]
from mathutils import Vector
def aim(o,p,t):o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def person(f,amp,head,y,lean,tilt=0.):
    Lg,Ar,low=gait(PH*f,amp);P=char.full(head,ra=Ar[0],la=Ar[1],bodykw=dict(legs=Lg,hem=58,wind=15*amp,s=1.25),hands=(True,True),hkw=(dict(curl=(.75,.8,.85,.9),spread=.6,s=.22),)*2,yaw=head and 6*math.sin(PH*f)*amp,pitch=9*amp+tilt)
    up=.035*abs(math.sin(PH*f))*amp-low*.01-.0;M=Matrix.Translation((-.35,y,up))@Matrix.Rotation(lean*amp,4,'X');return P,M
for n,f in enumerate(L):
    if n%ns!=sh or (not only and os.path.exists(D+'/%04d.npz'%f)):continue
    for o in obj:bpy.data.objects.remove(o,do_unlink=True)
    obj=[];top=f>=A1;y=Y0-dist(f);amp=1. if f<HALT-8 else 1-.93*ez(HALT-8,HALT+3,f)
    hd=dict(lid=1.18,browin=-.1,browup=.75,mouth=.75+.3*math.sin(PH*f*1.),gaze=(.25*math.sin(f*.21),-.05)) if not top else dict(lid=1.2,browup=.8,mouth=.6,gaze=(0,-.6+.6*ez(HALT+12,HALT+24,f)))
    P,M=person(f if f<HALT+3 else HALT+3,amp,hd,y,.20,-55*ez(HALT+12,HALT+24,f))
    obj+=bl.man(P)
    for o in obj:o.matrix_world=M
    if top:                                  # the shadow is its own body, pressed flat onto the floor
        k=f if f>=HALT-8 else f;ys=Y0-dist(f,True);Q,_=person(f,1.,hd,ys,.2)
        fl=Matrix(((1,0,.42,-.35),(0,1,.62,ys),(0,0,.0004,.006),(0,0,0,1)));S=bl.man(Q,mats=bk,base=0)
        for o in S:o.matrix_world=fl;o.pass_index=35
        obj+=S;cy=y-.75-.15*ez(HALT,HALT+14,f)+.98*ez(HALT+12,N,f);aim(key,(-1.7,y-.6,3.2),(-.35,y,.9));aim(rim,(1.6,y+1.2,2.9),(-.35,y,1.));key.data.energy=95;rim.data.energy=130
        c=bl.cam((-.45,cy,4.25-1.75*ez(HALT+12,N,f)),(-.45,cy+.02,0),lens=19.5,roll=-8+10*ez(A1,N,f))
    else:
        jx,jz=.03*math.sin(f*1.9),.025*math.sin(f*2.7);aim(key,(-1.35,y-1.5,1.0),(-.35,y,1.2));aim(rim,(.75,y+1.1,2.2),(-.35,y,1.2));key.data.energy=40;rim.data.energy=62;d=1.45-.55*ez(0,A1,f)
        c=bl.cam((-.16+jx,y-d,.98+jz),(-.34,y+.25,1.17),fish=12.6,roll=5*math.sin(f*.33))
    for q in(key,rim):q.data.use_shadow=not top
    obj.append(c);e=D+'/t%d.exr'%sh;bl.render(e);R=bl.load(e);t=D+'/p%04d_%d.npz'%(f,sh);np.savez(t,rgb=R['rgb'].astype(np.float16),z=R['z'].astype(np.float16),id=R['id'].astype(np.int16),n=R['n'].astype(np.float16),p=R['p'].astype(np.float32),y=y);os.replace(t,D+'/%04d.npz'%f);print('POSE',f,flush=True)
