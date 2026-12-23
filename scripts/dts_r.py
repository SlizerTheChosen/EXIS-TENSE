import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,bpy,math,char,bl,s1;from sdf import *;from mathutils import Matrix;from dts_t import *
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
W=int(A[0]);H=W*9//16;sh,ns=(int(A[1]),int(A[2])) if len(A)>2 else (0,1);only=[int(v) for v in A[3:]];D='cache/dt%d'%W;os.makedirs(D,exist_ok=True)
L=only or sorted({src(f) for f in range(N)});SPP=20 if W>1000 else 10
def sleeve():
    v,f=mesh(lambda P:np.maximum(cap(P,(0,.6,-34),(0,0,-3.2),6.2,4.9)-.45*np.sin(P[2]*.62+P[0]*.35)*np.clip((-P[2]-4)/6,0,1),P[2]+3.4),(-9,-9,-36),(9,9,-2),.45);return v,f
SL=sleeve();cur=None
def save(f,R):
    t=D+'/p%04d_%d.npz'%(f,sh);np.savez(t,rgb=R['rgb'].astype(np.float16),z=R['z'].astype(np.float16),id=R['id'].astype(np.int16),n=R['n'].astype(np.float16),p=R['p'].astype(np.float32));os.replace(t,D+'/%04d.npz'%f);print('POSE',f,flush=True)
s=None
for n,f in enumerate(L):
    if n%ns!=sh or (not only and os.path.exists(D+'/%04d.npz'%f)):continue
    face=A1<=f<B1
    if s is None or face!=cur:
        s=bl.reset(W,H,SPP);s.render.use_persistent_data=True;s1.station(s);cur=face;obj=[]
        if face:
            bl.area((-.75,-.75,2.0),(0,-.1,1.67),.12,(1,.55,.18),13);bl.area((.8,-.15,1.85),(0,-.05,1.66),.2,(.2,.85,1),20);bl.cam((-.012,-.62,1.705),(-.006,-.07,1.698),lens=98,roll=-5)
        else:
            bl.area((-.55,-.10,2.05),(0,.42,1.62),.16,(1,.56,.20),9);bl.area((.62,.62,1.85),(.02,.42,1.62),.2,(.2,.85,1),15);bl.area((.1,-.3,1.2),(0,.42,1.6),.4,(.3,.45,.6),1.0);bl.cam((0,-.02,1.62),(0,.6,1.625),lens=30,roll=2)
    for o in obj:bpy.data.objects.remove(o,do_unlink=True)
    if face:
        j=ez(66,69,f);g=ez(50,53,f)-ez(58,60,f)
        P=char.full(dict(lid=.95+.33*ez(60,64,f) if f not in(56,57) else .12,browin=.2,browup=.2+.7*ez(60,66,f),mouth=.2+.4*ez(62,68,f),gaze=(-.55+.45*g,-.25+.12*g)),hands=(False,False),yaw=3+1.6*math.sin(f*.5)-4*j,pitch=4-6*j,roll=2*math.sin(f*.33)+3*j)
        obj=bl.man(P,loc=(0,.02*j,0))
    else:
        x,z,ro,ti,cu,sp=hand(f);v,fc=char.hand(side=1,curl=(cu,cu*.7,cu,cu*1.5),spread=sp,thumb=.05,s=.11 if W>1000 else .16)
        M=Matrix.Translation((x,.42,1.555+z))@Matrix.Rotation(ro,4,'Y')@Matrix.Rotation(ti,4,'X');obj=[bl.add('hand',v,fc,bl.mat('skin',bl.ALB['skin'],.85),1),bl.add('sleeve',*SL,bl.mat('coat',bl.ALB['coat'],.55),7)]
        for o in obj:o.matrix_world=M
    e=D+'/t%d.exr'%sh;bl.render(e);save(f,bl.load(e))
