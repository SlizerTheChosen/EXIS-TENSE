import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,bpy,math,char,bl,s1;from end_t import *
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
W=int(A[0]);H=W*9//16;sh,ns=(int(A[1]),int(A[2])) if len(A)>2 else (0,1);only=[int(v) for v in A[3:]];D='cache/en%d'%W;os.makedirs(D,exist_ok=True)
L=only or sorted({src(f) for f in range(N)});s=bl.reset(W,H,20 if W>1000 else 10);s.render.use_persistent_data=True;s1.station(s)
bl.area((-1.5,-.9,2.3),(-.1,-.1,1.6),.25,(1,.55,.18),34);bl.area((1.2,.5,2.0),(0,0,1.6),.3,(.2,.85,1),60);bl.area((-.75,-.75,1.75),(-.27,-.25,1.5),.15,(1,.62,.28),3.2);bl.area((.6,-1.2,.6),(0,-.2,1.5),.5,(.12,.45,.6),3)
mix=lambda a,b,k:tuple(np.array(a,float)*(1-k)+np.array(b,float)*k);obj=[]
for n,f in enumerate(L):
    if n%ns!=sh or (not only and os.path.exists(D+'/%04d.npz'%f)):continue
    for o in obj:bpy.data.objects.remove(o,do_unlink=True)
    k=ez(84,112,f);o_=ez(60,66,f);g=ez(88,96,f)*(1-ez(120,126,f));sm_=ez(62,74,f);w=.03*math.sin(f*.9);b=1 if f in(80,) else 0
    hd=dict(lid=(.05+.85*o_)*(1-b)+.08*b,browin=.08,browup=.30+.15*k,mouth=.18,smile=1.05*sm_,gaze=(.02-.64*g,-.02))
    P=char.full(hd,ra=(mix((-26,-2,113),(-29,-10,121),k),mix((-28,-14,92),(-27,-24,143),k)),yaw=3-8*g,pitch=9-3*o_,palm=(mix((.9,-.3,0),(.25,-1,.10),k),None),hkw=(dict(curl=tuple(np.array(mix((.45,.45,.5,.55),(.08,.04,.09,.16),k))+w),spread=.8+1.9*k,thumb=0),{}))
    q=ez(20,N,f);obj=bl.man(P)+[bl.cam((.02,-.60-.16*(1-q),1.535+.03*(1-q)),(-.055*q,0,1.615+.02*(1-q)),fish=13.4,roll=-9*q)];e=D+'/t%d.exr'%sh;bl.render(e);R=bl.load(e);t=D+'/p%04d_%d.npz'%(f,sh);np.savez(t,rgb=R['rgb'].astype(np.float16),z=R['z'].astype(np.float16),id=R['id'].astype(np.int16),n=R['n'].astype(np.float16),p=R['p'].astype(np.float16));os.replace(t,D+'/%04d.npz'%f);print('POSE',f,flush=True)
