import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,bpy,math,char,bl;from ln2_t import *
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
W=int(A[0]);H=W*9//16;sh,ns=(int(A[1]),int(A[2])) if len(A)>2 else (0,1);only=[int(v) for v in A[3:]];D='cache/l2%d'%W;os.makedirs(D,exist_ok=True)
L=only or sorted({src(f) for f in range(N)});cur=None;obj=[]
for n,f in enumerate(L):
    if n%ns!=sh or (not only and os.path.exists(D+'/%04d.npz'%f)):continue
    p=part(f)
    if p!=cur:
        s=bl.reset(W,H,14 if W>1000 else 8);s.render.use_persistent_data=True;cur=p;obj=[]
        if p in(1,2):bl.area((-.60,-.95,1.74),(0,-.1,1.66),.3,(1,.60,.22),26);bl.area((.7,.1,1.9),(0,-.05,1.66),.2,(.2,.85,1),12)
        else:bl.area((-.9,-1.0,2.0),(0,0,1.4),.3,(1,.62,.25),40);bl.area((.9,.2,2.0),(0,0,1.4),.3,(.2,.85,1),45)
    for o in obj:bpy.data.objects.remove(o,do_unlink=True)
    q=params(f)
    if p==0:
        t=.6*math.sin(f*2.3);u=1.2*math.sin(f*.17);P=char.full(q,ra=((-27,-8,113),(-15+t*.2,-27,131+u)),la=((27,-8,113),(15,-27+t*.2,129-u)),palm=((.25,.75,.6),(-.25,.75,.6)),hkw=(dict(curl=(.22,.28,.32,.4),spread=1.2,s=.16),)*2,pitch=17,yaw=5*math.sin(f*.10))
    elif p==1:t=f-A1;P=char.full(q,hands=(False,False),yaw=-11-3*ez(52,62,t),pitch=1+9*ez(76,94,t),roll=1.5*math.sin(f*.09)-4*ez(76,96,t))
    elif p==2:t=f-B1;P=char.full(q,hands=(False,False),yaw=-13+9*ez(92,102,t),pitch=9*(1-ez(14,26,t))-3*ez(92,104,t)+1,roll=2*math.sin(f*.09)-4*(1-ez(14,26,t)))
    else:P=char.full(q,hands=(True,True),pitch=-10*ez(C1+16,C1+34,f))
    o0=bl.man(P);
    if p==0:c=bl.cam((0,-1.55+.12*f/A1,1.56),(0,0,1.43),lens=34)
    elif p==1:c=bl.cam((-.02,-1.22+.16*ez(A1,B1,f),1.66),(-.165,-.05,1.655),lens=57,roll=2)
    elif p==2:c=bl.cam((-.02,-.98+.08*ez(B1,C1,f),1.67),(-.125,-.05,1.672),lens=57,roll=-2)
    else:c=bl.cam((0,-1.7-.35*ez(C1,N,f),1.52),(0,0,1.44),lens=38)
    obj=list(o0)+[c];e=D+'/t%d.exr'%sh;bl.render(e);R=bl.load(e);t=D+'/p%04d_%d.npz'%(f,sh);np.savez(t,rgb=R['rgb'].astype(np.float16),z=R['z'].astype(np.float16),id=R['id'].astype(np.int16),n=R['n'].astype(np.float16));os.replace(t,D+'/%04d.npz'%f);print('POSE',f,flush=True)
