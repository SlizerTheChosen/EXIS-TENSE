import sys;import numpy as np,math,cv2;from comic import *
try:import bpy,char,bl
except ImportError:pass  # colouring runs in plain Python
W,H=(1920,1080) if 'hi' in sys.argv else (960,540);S=W/1920
CX,CZ,RAD=1.0,1.15,4.1
def station(s,y0=-9,y1=46,flick=1.):
    dark=bl.mat('wall',(.30,.38,.40),.6);fl=bl.mat('floor',(.20,.23,.25),.16,spec=.6);met=bl.mat('met',(.06,.07,.08),.4)
    A=np.linspace(-.62,math.pi+.62,73);Y=np.arange(y0,y1+.1,1.);v=[(CX+RAD*math.cos(a),y,CZ+RAD*math.sin(a)) for y in Y for a in A];n=len(A)
    bl.add('vault',v,[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(len(Y)-1) for j in range(n-1)],dark,20,True,1)
    for y in np.arange(y0+1,y1,3.):
        q=[];f=[]
        for j,a in enumerate(A):
            for r,d in((RAD,-.16),(RAD-.17,-.16),(RAD-.17,.16),(RAD,.16)):q.append((CX+r*math.cos(a),y+d,CZ+r*math.sin(a)))
        for j in range(n-1):
            for k in range(3):f.append((j*4+k,j*4+k+1,j*4+k+5,j*4+k+4))
        bl.add('rib',q,f,met,22,False,1)
    bl.boxo('plat',(-1.0,(y0+y1)/2,-.6),(2.6,(y1-y0)/2,.6),fl,21);bl.boxo('trackbed',(3,(y0+y1)/2,-1.3),(1.4,(y1-y0)/2,.1),met,23)
    for x in(2.35,3.65):bl.boxo('rail',(x,(y0+y1)/2,-1.08),(.05,(y1-y0)/2,.08),bl.mat('rail',(.5,.5,.5),.2),24)
    for z,r in((2.35,.035),(2.5,.05),(2.68,.03)):
        a=math.pi-math.asin((z-CZ)/RAD);x=CX+(RAD-.1)*math.cos(a);bl.boxo('cable',(x,(y0+y1)/2,z),(r,(y1-y0)/2,r),met,25)
    for i,y in enumerate(np.arange(y0+2.5,y1,3.)):
        on=i in(3,6,7,9,12,14); warm=(1,.56,.17) if y<13 else (.25,.85,.95)
        bl.boxo('hous',(CX-1.3,y,4.62),(.13,1.0,.07),met,26)
        bl.boxo('tube',(CX-1.3,y,4.53),(.05,.92,.03),bl.mat('T%d%d%d'%(on,y<13,i==3),warm if on else(.02,.03,.03),1,emit=16*(flick if i==3 else 1) if on else 0),27)
        if on:bl.area((CX-1.3,y,4.45),(CX-1.3,y,0),.12,warm,60*(flick if i==3 else 1) if y<13 else 130,1.8)
    for y in(3.4,9.6,17.):
        bl.boxo('bench',(-2.75,y,.45),(.28,.95,.04),met,28);[bl.boxo('leg',(-2.75,y+d,.22),(.22,.04,.22),met,28) for d in(-.7,.7)]
    for y in(5.4,20.):
        bl.boxo('sign',(-1.0,y,2.95),(.95,.07,.21),bl.mat('signb',(.02,.10,.12),.6),29)
        c=bpy.data.curves.new('t','FONT');c.body='PLATFORM 0';c.size=.27;c.align_x='CENTER';c.align_y='CENTER';o=bpy.data.objects.new('t',c);s.collection.objects.link(o);o.location=(-1.0,y-.075,2.95);o.rotation_euler=(math.pi/2,0,0);c.materials.append(bl.mat('signt',(.45,.95,1),1,emit=5));o.pass_index=30
def tiles(R):
    """tile joints, slabs and grime, computed from world position"""
    p=R['p'];i=R['id'];z=R['z'];px=np.clip(z*.0022/S,.004,.2);a=np.ones(z.shape,f32)
    th=np.arctan2(p[...,2]-CZ,p[...,0]-CX)*RAD
    def joint(u,v,su_,sv,w): 
        r=np.floor(v/sv);uu=u/su_+.5*(r%2);du=np.abs(uu-np.rint(uu))*su_;dv=np.abs(v/sv-np.rint(v/sv))*sv
        return 1-sm(w,w+px,np.minimum(du,dv)),hsh(np.floor(uu),r)
    j,hh=joint(p[...,1],th,.42,.21,.008);m=i==20;fade=np.exp(-z*.07)
    a=np.where(m,(1-.85*j*fade)*(.72+.42*hh)*np.where(hh>.965,.12,1),a)
    j,hh=joint(p[...,0],p[...,1],.75,.75,.007);m=i==21;a=np.where(m,(1-.8*j*fade)*(.75+.4*hh),a)
    e=m&(p[...,0]>1.12)&(p[...,0]<1.42);dx=((p[...,0]*10)%1-.5);dy=((p[...,1]*10)%1-.5);a=np.where(e,2.6*(1+.8*(dx*dx+dy*dy<.08)),a)
    return a.astype(f32)
if __name__=='__main__':
    s=bl.reset(W,H,40 if W>1000 else 16);station(s)
    P=char.full(dict(lid=.95,browin=.15,browup=.35,mouth=.35,gaze=(-.62,.02)),ra=((-29,-10,121),(-27,-24,143)),yaw=-7,pitch=7,palm=((.25,-1,.10),None),hkw=(dict(curl=(.10,.05,.12,.20),spread=2.6,thumb=.0),{}))
    bl.man(P)
    bl.area((-1.5,-.9,2.3),(-.1,-.1,1.6),.25,(1,.55,.18),34);bl.area((1.2,.5,2.0),(0,0,1.6),.3,(.2,.85,1),60);bl.area((-.75,-.75,1.75),(-.27,-.25,1.5),.15,(1,.62,.28),3.2);bl.area((.6,-1.2,.6),(0,-.2,1.5),.5,(.12,.45,.6),3)
    bl.cam((.02,-.60,1.535),(-.055,0,1.615),fish=13.4,roll=-9)
    bl.render('cache/s1.exr');R=bl.load('cache/s1.exr');np.savez('cache/s1.npz',**R)
