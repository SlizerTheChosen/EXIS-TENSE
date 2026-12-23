"""Hook, 0:00-0:05. Raw layers for every pose (he moves on twos). args: width [shard nshards]"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,bpy,math,char,bl,s1
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
W=int(A[0]);H=W*9//16;sh,ns=(int(A[1]),int(A[2])) if len(A)>2 else (0,1);SPP=40 if W>1000 else 14
def ez(a,b,t):t=min(1,max(0,(t-a)/(b-a)));return t*t*(3-2*t)
def L(a,b,k):return tuple(np.array(a,float)*(1-k)+np.array(b,float)*k) if hasattr(a,'__len__') else a*(1-k)+b*k
FA=list(range(0,52,2));FB=list(range(76,132,2))
os.makedirs('cache/hk',exist_ok=True)
def save(tag,f,R):np.savez('cache/hk/%s%04d_%d.npz'%(tag,f,W),rgb=R['rgb'].astype(np.float16),z=R['z'].astype(np.float16),id=R['id'].astype(np.uint8),n=R['n'].astype(np.float16),p=R['p'].astype(np.float32))
def poseA(f):
    t=f/24;k=ez(.12,.85,t);tr=math.sin(f*2.3)*.6
    hd=dict(lid=L(1.0,1.28,ez(.1,.4,t)),browin=L(-.15,-.1,k),browup=L(.55,.95,ez(.1,.5,t)),mouth=L(.30,1.15,ez(.25,.8,t))*(1-.8*ez(1.4,1.9,t)),smile=L(.75,0,ez(.05,.45,t)),gaze=(L(-.55,.02,ez(.3,.7,t)),L(-.02,.02,k)))
    return char.full(hd,ra=(L((-34,-12,122),(-30,-22,124),k),L((-36,-27,143+tr*.4),(-25,-50,148),k)),yaw=L(-16,-3,ez(.3,.9,t)),pitch=L(3,-1,k),roll=L(5,-2,k)+tr*.5,palm=(L((.55,-.75,.25),(.15,-1,.1),k),None),hkw=(dict(curl=(L(.12,.22,k),L(.06,.18,k),L(.14,.24,k),L(.26,.34,k)),spread=L(2.4,2.9,k),thumb=.05),{}))
def poseB(f):
    t=(f-76)/24;k=ez(.55,1.35,t);w=.03*math.sin(f*.9)
    return char.full(dict(lid=.95 if not(100<=f<=103) else .1,browin=.15,browup=L(.1,.4,k),mouth=L(.12,.38,ez(1.2,1.8,t)),gaze=(L(.1,-.62,ez(.7,1.0,t)),L(-.05,.02,k))),ra=(L((-26,-2,113),(-29,-10,121),k),L((-28,-14,92),(-27,-24,143),k)),yaw=L(4,-7,ez(.75,1.3,t)),pitch=L(12,7,k),palm=(L((.9,-.3,0),(.25,-1,.10),k),None),hkw=(dict(curl=tuple(np.array(L((.45,.45,.5,.55),(.10,.05,.12,.20),k))+w),spread=L(.8,2.6,k),thumb=0),{}))
jobs=[('A',f) for f in FA]+[('B',f) for f in FB]
for n,(q,f) in enumerate(jobs):
    if n%ns!=sh or os.path.exists('cache/hk/%s%04d_%d.npz'%(q,f,W)) and q=='B':continue
    if q=='A':
        P=poseA(f);s=bl.reset(W,H,SPP);s1.station(s);bl.man(P)
        bl.area((-1.3,-.7,2.1),(-.1,-.1,1.6),.25,(1,.56,.20),30);bl.area((1.1,.45,1.9),(0,0,1.6),.3,(.2,.85,1),55);bl.area((.5,-1.2,1.),(0,-.1,1.5),.5,(.3,.5,.6),4)
        cam=lambda:bl.cam((-.06,-1.12,1.56),(-.145,0,1.575),lens=33,roll=-3)
        cam();e='cache/hk/t%d.exr'%sh;bl.render(e);save('A',f,bl.load(e))
        s=bl.reset(W,H,16);k=bl.mat('blk',(0,0,0),1);w=bl.mat('wire',(1,1,1),1,emit=1)
        for o in bl.man(P,mats=k):
            c=len(o.data.polygons);m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,{'skin':6500,'coat':2600,'hair':9000}.get(o.name.split('.')[0],500)/c)
            r=o.modifiers.new('w','WIREFRAME');r.thickness=.0006 if o.name.startswith('hair') else .0011;r.use_replace=False;r.material_offset=1;o.data.materials.append(w)
        s.cycles.use_denoising=False;s.cycles.max_bounces=0;s.world.node_tree.nodes['Background'].inputs[1].default_value=0
        cam();bl.render(e);np.save('cache/hk/W%04d_%d.npy'%(f,W),np.clip(bl.load(e)['rgb'].mean(-1),0,4).astype(np.float16))
    else:
        t=(f-76)/24;fl=[1,.05,1,.05,.05,.9,1,1,.1,1][min(9,int((f-76)/2))] if f<96 else (.25 if f in(118,) else 1)
        s=bl.reset(W,H,SPP);s1.station(s,flick=fl);bl.man(poseB(f))
        bl.area((-1.5,-.9,2.3),(-.1,-.1,1.6),.25,(1,.55,.18),34*max(fl,.12));bl.area((1.2,.5,2.0),(0,0,1.6),.3,(.2,.85,1),60);bl.area((-.75,-.75,1.75),(-.27,-.25,1.5),.15,(1,.62,.28),3.2*max(fl,.2));bl.area((.6,-1.2,.6),(0,-.2,1.5),.5,(.12,.45,.6),3)
        bl.cam((.02,-.60,1.535),(-.055,0,1.615),fish=13.4,roll=-9);e='cache/hk/t%d.exr'%sh;bl.render(e);save('B',f,bl.load(e))
    print('POSE',q,f,flush=True)
