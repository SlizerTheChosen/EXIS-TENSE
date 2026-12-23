"""Shared render loop for a shot. build(f) returns the objects made for that pose; setup(part) builds what stays."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,bpy,math,char,bl,s1;from mathutils import Matrix,Vector
def ez(a,b,t):t=min(1,max(0,(t-a)/(b-a)));return t*t*(3-2*t)
def mix(a,b,k):
    r=np.array(a,float)*(1-k)+np.array(b,float)*k;return tuple(r) if r.ndim else float(r)
def aim(o,p,t):o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def board(txt,loc=(-.5,1.6,2.62),w=1.02,size=.21):
    x,y,z=loc;bl.boxo('board',(x,y,z),(w,.06,.17),bl.mat('boardb',(.012,.012,.016),.5),31)
    c=bpy.data.curves.new('bt','FONT');c.body=txt;c.size=size;c.align_x='CENTER';c.align_y='CENTER';o=bpy.data.objects.new('bt',c);bpy.context.scene.collection.objects.link(o);o.location=(x,y-.066,z);o.rotation_euler=(math.pi/2,0,0);c.materials.append(bl.mat('boardt',(1.,.50,.10),1,emit=6));o.pass_index=32;return o
def run(name,N,parts,setup,build,spp=18,extra=(),src=lambda f:f//2*2):
    A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    W=int(A[0]);H=W*9//16;sh,ns=(int(A[1]),int(A[2])) if len(A)>2 else (0,1);only=[int(v) for v in A[3:]];D='cache/%s%d'%(name,W);os.makedirs(D,exist_ok=True)
    L=only or list(extra)+sorted({src(f) for f in range(N)});cur=None;obj=[]
    for n,f in enumerate(L):
        if n%ns!=sh or (not only and os.path.exists(D+'/%04d.npz'%f)):continue
        p=parts(f)
        if p!=cur:
            s=bl.reset(W,H,spp if W>1000 else 9);s.render.use_persistent_data=True;setup(p,s);cur=p;obj=[]
        for o in obj:bpy.data.objects.remove(o,do_unlink=True)
        obj=list(build(f,p));e=D+'/t%d.exr'%sh;bl.render(e);R=bl.load(e);t=D+'/p%04d_%d.npz'%(f,sh)
        np.savez(t,rgb=R['rgb'].astype(np.float16),z=np.minimum(R['z'],6e4).astype(np.float16),id=R['id'].astype(np.int16),n=R['n'].astype(np.float16),p=np.clip(R['p'],-6e4,6e4).astype(np.float32));os.replace(t,D+'/%04d.npz'%f);print('POSE',f,flush=True)
