import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,bpy,math,char,bl;from mathutils import Matrix,Vector;from trn_t import *
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
only=[int(v) for v in A[3:]];W=int(A[0]);H=W*9//16;sh,ns=(int(A[1]),int(A[2])) if len(A)>2 else (0,1);D='cache/tr%d'%W;os.makedirs(D,exist_ok=True)
s=bl.reset(W,H,32 if W>1000 else 12);s.render.use_persistent_data=True
tr=bl.mat('train',(.10,.16,.19),.32,spec=.6);met=bl.mat('met',(.05,.06,.07),.4);PIV=Matrix.Translation((0,.04,1.555))
FACE=[dict(lid=.85,browin=.5,mouth=.12),dict(lid=.95,browin=.2,browup=.3,mouth=.25),dict(lid=1.1,browin=.0,browup=.45,mouth=.4),dict(lid=1.15,browin=.35,browup=.2,mouth=.10,smile=.55)]
P=[char.full(k,hands=(False,False)) for k in FACE];HEAD={'skin','sclera','iris','pupil','glint','hair'}
bl.boxo('low',(0,TY-.03,(Z0-1)/2),(12,.03,(Z0+1)/2),tr,40);bl.boxo('hi',(0,TY-.03,(Z1+4)/2),(12,.03,(4-Z1)/2),tr,40)
bl.boxo('stripe',(0,TY+.004,.82),(12,.006,.035),bl.mat('st',(1,.55,.15),1,emit=2.2),42);bl.boxo('back',(0,TY-1.1,1.5),(12,.02,2),bl.mat('bk',(.3,.3,.3),1),50)
bl.boxo('floor',(0,1.5,-.05),(12,3.1,.05),bl.mat('fl',(.15,.18,.2),.12,spec=.6),21)
G=[];wm=bl.mat('wire',(1,1,1),1,emit=1);bk=bl.mat('blk',(0,0,0),1)
def lamp(loc,to,sz,col,pw):
    o=bl.area(loc,to,sz,col,pw);o['pw']=pw;return o
for q in range(8):
    st=q%4;g=dict(style=st,fr=[],man=[],li=[],wire=[])
    if q<4:bus=bl.man(P[st],base=100*(q+1))
    else:                       # same body as window q-4: share its geometry, half the GPU memory
        bus=[]
        for a_ in G[q-4]['man']:
            u=a_.copy();s.collection.objects.link(u);u.pass_index=a_.pass_index+400;bus.append(u)
    g['man']=bus
    for zz in(Z0,Z1):g['fr'].append(bl.boxo('fr',(0,TY+.012,zz),(WW+.035,.02,.03),met,41))
    for d in(-WW,WW):g['fr'].append(bl.boxo('fr',(d,TY+.012,(Z0+Z1)/2),(.03,.02,(Z1-Z0)/2+.03),met,41))
    # posts either side: 1.05 between a pair, .99 more across the doors
    a=st%2==0
    g['fr'].append(bl.boxo('post',(-.525,TY-.03,(Z0+Z1)/2),(.055,.03,(Z1-Z0)/2),tr,40) if a else bl.boxo('post',(-.99,TY-.03,(Z0+Z1)/2),(.52,.03,(Z1-Z0)/2),tr,40))
    w=((1,.60,.24),(1,1,1),(1,1,1),(1,1,1))[st];c=((.25,.85,1),(.8,.9,1),(.8,.9,1),(.8,.9,1))[st];out=((1,.55,.18),(.9,.92,.95),(.1,.8,1),(1,.72,.42))[st]
    g['li']=[lamp((-.36,TY-.16,2.12),(0,TY-.8,1.6),.25,w,22),lamp((.55,TY-.5,1.4),(0,TY-.75,1.6),.25,c,9),lamp((0,TY+.06,1.6),(0,2,1.4),.8,out,(24,15,20,12)[st])]
    if st==2:
        for o in bus:
            u=bpy.data.objects.new('w_'+o.name,o.data.copy());s.collection.objects.link(u);u.data.materials.clear();u.data.materials.append(bk);u.data.materials.append(wm);n=len(u.data.polygons)
            m=u.modifiers.new('d','DECIMATE');k=o.name.split('.')[0];m.ratio=min(1,{'skin':4200,'coat':1500,'hair':9000}.get(k,500)/n);r=u.modifiers.new('w','WIREFRAME');r.thickness=.0012 if k=='hair' else .0026;r.use_replace=False;r.material_offset=1;u.hide_render=True;g['wire'].append(u)
    for o in g['fr']+g['li']:o['x0']=o.location.x
    G.append(g)
him=bl.man(char.full({},hands=(False,False)));fix=[lamp((1.5,1.0,2.2),(0,.4,1.45),.35,(.2,.85,1),34),lamp((-1.6,1.3,1.9),(0,.4,1.3),.35,(1,.50,.16),16),lamp((0,.8,3.6),(0,TY,1.2),2.5,(.25,.75,.9),17)]
cm=bl.cam((0,2.02,1.6),(0,-1.75,1.55),lens=26.5,roll=4);every=[o for o in s.objects if o.type in('MESH','LIGHT')];wd=s.world.node_tree.nodes['Background'].inputs[1]
L=only or ([f for f in range(0,STOP)]+[f for f in range(STOP,104,2)]+[f for f in range(94,104)]+list(range(104,N)));L=sorted(set(L))
def R3(a):return Matrix.Rotation(a,4,'Z')
for n,f in enumerate(L):
    if n%ns!=sh or (not only and os.path.exists(D+'/%04d.npz'%f)):continue
    W_=wins(f);vis={q:(st,x) for q,st,x in W_}
    for o in every:o.hide_render=False
    for q,g in enumerate(G):
        on=q in vis;al=g['fr']+g['man']+g['li']
        for o in g['wire']:o.hide_render=True
        for o in al:o.hide_render=not on
        if not on:continue
        st,x=vis[q];l=lit(st,f)
        for o in g['fr']+g['li']:o.location.x=o['x0']+x
        for o in g['li']:o.data.energy=o['pw']*max(l,1e-4)
        M=Matrix.Translation((x*1.165 if f<104 or st!=3 else x*1.165,TY-.62,1.60-1.63*RS))@Matrix.Diagonal((RS,RS,RS,1))@R3(math.pi)
        for o in g['man']+g['wire']:
            k=o.name.replace('w_','').split('.')[0];o.matrix_world=M@(PIV@R3(look(st,x,f))@PIV.inverted() if k in HEAD else Matrix())
    h=f//2*2;hy=(-.32*ez(40,58,h)+.62*ez(72,76,h)-.30*ez(82,86,h) if h<104 else 0);rc=.05*ez(82,86,h)*(1-.5*ez(88,100,h))
    for o in him:
        k=o.name.split('.')[0];o.matrix_world=Matrix.Translation((0,.50+rc,-.02))@(PIV@R3(hy)@PIV.inverted() if k in HEAD else Matrix());o.hide_render=f>=114
    for o,p in zip(fix,(1,1,1)):o.data.energy=o['pw']*(.25+.75*(1-ez(94,106,f)))
    c=camp(f);shk=(.012*math.sin(f*2.7)+.008*math.sin(f*5.1))*max(0,1-f/STOP)
    cm.location=Vector((c[0],c[1],c[2]+shk));t=Vector(camto(f));cm.rotation_euler=(t-cm.location).to_track_quat('-Z','Y').to_euler();cm.rotation_euler.rotate_axis('Z',math.radians(4*(1-ez(106,126,f))+shk*40))
    e=D+'/t%d.exr'%sh;s.cycles.use_denoising=True;s.cycles.samples=32 if W>1000 else 12;s.cycles.max_bounces=3;wd.default_value=.25;bl.render(e);R=bl.load(e)
    ww=np.zeros((1,),np.float16)
    if any(v[0]==2 for v in vis.values()):
        for o in every:o.hide_render=True
        for q in vis:
            for o in G[q]['wire']:o.hide_render=False
        s.cycles.use_denoising=False;s.cycles.samples=12;s.cycles.max_bounces=0;wd.default_value=0;bl.render(e);ww=np.clip(bl.load(e)['rgb'].mean(-1),0,4).astype(np.float16)
    np.savez(D+'/p%04d_%d.npz'%(f,sh),rgb=R['rgb'].astype(np.float16),z=R['z'].astype(np.float16),id=R['id'].astype(np.int16),n=R['n'].astype(np.float16),p=R['p'].astype(np.float32),w=ww,cam=np.array(cm.location))
    os.replace(D+'/p%04d_%d.npz'%(f,sh),D+'/%04d.npz'%f);print('POSE',f,flush=True)
