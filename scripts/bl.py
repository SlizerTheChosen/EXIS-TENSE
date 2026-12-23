import bpy,numpy as np,math
from mathutils import Vector
IDS=dict(skin=1,sclera=2,iris=3,pupil=4,glint=5,hair=6,coat=7,trouser=8,boot=9,shirt=10)
ALB=dict(skin=(.80,.50,.36),sclera=(.9,.88,.82),iris=(.10,.42,.48),pupil=(.004,.004,.006),glint=(1,1,1),hair=(.018,.02,.035),coat=(.72,.018,.022),trouser=(.03,.035,.055),boot=(.02,.02,.025),shirt=(.05,.06,.08))
def gpu(s):
    p=bpy.context.preferences.addons['cycles'].preferences;s.cycles.device='CPU'
    for t in('OPTIX','CUDA'):
        try:
            p.compute_device_type=t;p.get_devices();d=[x for x in p.devices if x.type==t]
            if d:
                for x in p.devices:x.use=x.type==t
                s.cycles.device='GPU';s.cycles.denoiser='OPTIX' if t=='OPTIX' else 'OPENIMAGEDENOISE';print('GPU',t,[x.name for x in d],flush=True);return
        except Exception as e:print(t,e)
def reset(w=1920,h=1080,spp=32):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
    s.render.engine='CYCLES';gpu(s);s.cycles.samples=spp;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False
    s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2;s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.view_settings.view_transform='Raw'
    v=s.view_layers[0];v.use_pass_z=True;v.use_pass_normal=True;v.use_pass_object_index=True;v.use_pass_position=True
    s.render.image_settings.media_type='MULTI_LAYER_IMAGE' if hasattr(s.render.image_settings,'media_type') else s.render.image_settings.file_format
    s.render.image_settings.file_format='OPEN_EXR_MULTILAYER';s.render.image_settings.color_depth='16'
    wd=bpy.data.worlds.new('w');s.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=(.02,.05,.07,1);wd.node_tree.nodes['Background'].inputs[1].default_value=.25
    return s
_m={}
def mat(name,col,rough=.9,emit=0,spec=.2):
    if name in bpy.data.materials:return bpy.data.materials[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=spec
    if emit:b.inputs['Emission Color'].default_value=(*col,1);b.inputs['Emission Strength'].default_value=emit
    return m
def add(name,v,f,m,idx=0,smooth=True,scale=.01):
    me=bpy.data.meshes.new(name);me.from_pydata((np.asarray(v)*scale).tolist(),[],np.asarray(f).tolist());me.update()
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);o.data.materials.append(m);o.pass_index=idx;return o
def man(parts,loc=(0,0,0),rz=0,base=0,mirror=False,mats=None,only=None):
    out=[]
    for k,(v,f) in parts.items():
        if only and k not in only:continue
        m=mat(k,ALB[k],rough=.55 if k in('coat','hair') else .85,emit=(1.5 if k=='glint' else 0)) if mats is None else mats
        o=add(k,v,f,m,base+IDS[k]);o.location=loc;o.rotation_euler=(0,0,rz)
        if mirror:o.scale.x=-1
        out.append(o)
    return out
def boxo(name,c,h,m,idx=0,bev=0):
    x,y,z=h;v=[(sx*x,sy*y,sz*z) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=add(name,v,f,m,idx,False,1);o.location=c
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2
    return o
def area(loc,to,size,col,pw,sy=None):
    l=bpy.data.lights.new('a','AREA');l.energy=pw;l.color=col;l.size=size
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new('a',l);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def cam(loc,to,lens=35,roll=0,fish=None):
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);s=bpy.context.scene;s.collection.objects.link(o);s.camera=o
    o.location=loc;q=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y');o.rotation_euler=q.to_euler();o.rotation_euler.rotate_axis('Z',math.radians(roll))
    c.lens=lens;c.clip_start=.01;c.clip_end=300
    if fish:
        c.type='PANO';p=c if hasattr(c,'panorama_type') else c.cycles
        p.panorama_type='FISHEYE_EQUISOLID';p.fisheye_lens=fish;p.fisheye_fov=math.radians(200)
    return o
def render(path):
    s=bpy.context.scene;import os;s.render.filepath=os.path.abspath(path);bpy.ops.render.render(write_still=True)
def load(path):
    import OpenEXR
    R={}
    for p in OpenEXR.File(path).parts:
        n=p.name().split('.',1)[-1]
        for k,c in p.channels.items():
            a=c.pixels.astype(np.float32); R[n if a.ndim==3 else k.split('.',1)[-1]]=a
    o={'rgb':R['Combined'][...,:3],'z':R['Depth.Z'],'id':np.rint(R['Object Index.X']).astype(np.int32)}
    o['p']=np.stack([R['Position.'+c] for c in 'XYZ'],-1);o['n']=np.stack([R['Normal.'+c] for c in 'XYZ'],-1);return o
