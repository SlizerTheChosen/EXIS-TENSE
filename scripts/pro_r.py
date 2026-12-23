from kit_r import *;from pro_t import *;from run_t import gait;import wai_r
G={}
def setup(p,s):
    if p==0:bl.area((-1.8,-2.6,2.4),(0,-.3,1.4),.5,(1,.86,.70),95);bl.area((1.9,-.2,2.4),(0,-.3,1.4),.5,(.4,.85,1),75);bl.area((0,-3,1.2),(0,0,1.4),.8,(.7,.85,1),14)
    else:
        bl.area((-1.6,-2.2,2.8),(0,0,1.2),.5,(1,.9,.8),100);bl.area((1.6,.2,2.4),(0,0,1.2),.5,(.3,.8,1),70);O=wai_r.her();G['h']=O[:-2];G['u']=O[-2:]
        for o in G['u']:
            for v in o.data.vertices:v.co.x+=.08;v.co.y+=.13;v.co.z-=1.75
def build(f,p):
    if p==0:
        g=ez(GO-10,GO+4,f);w=max(0,f-GO+4);d=1.25*w/24;amp=min(1,w/10.);ph=1.55*2*math.pi/24*w;Lg,Ar,low=gait(ph,.55*amp) if w>0 else (None,None,0)
        H=wai_r.her(Lg,4*amp,la=mix(((22,-6,115),(9,-26,130)),((22,3,112),(22,-3,87)),g));rz=-1.98-2.75*g
        for o in H:o.location=(.34+d*.99,-.30-d*.10,-low*.01+.012*math.sin(ph*2)*amp);o.rotation_euler=(0,0,rz+.02*math.sin(f*.12))
        l=ez(GO+6,GO+22,f);r=ez(GO+14,GO+34,f)*(1-ez(GO+48,GO+66,f));bk=f in(40,41,66,67)
        P=char.full(dict(lid=(.86+.14*l) if not bk else .1,browup=.30+.35*l,browin=-.05-.12*l,mouth=.0+.18*l,smile=.85*(1-l),gaze=(.10+.35*l,-.02)),ra=((-24,2,112),(-23,-7,88)),la=(mix((24,2,112),(26,-10,118),r),mix((23,-7,88),(24,-35,122),r)),palm=(None,mix((-.9,-.3,0),(0,-.3,-1),r)),hkw=({},dict(curl=(.3,.3,.35,.4),spread=1.2,s=.2)),yaw=2+14*l+1.5*math.sin(f*.09),pitch=6-3*l,roll=1.5*math.sin(f*.07))
        O=bl.man(P,base=100)
        for o in O:o.location=(-.36,.06,0);o.rotation_euler=(0,0,.72)
        return O+H+[bl.cam(mix((.10,-3.9,1.30),(-.02,-3.25,1.38),f/G0),mix((.02,-.1,1.32),(-.12,0,1.36),f/G0),lens=36,roll=-3+3*f/G0)]
    q=f-G0;vis=f<BR[1]
    for o in G['h']:o.hide_render=not vis
    t=max(0,f-DROP)/24.;z=max(.50,1.75-.35*t-.42*t*t) if t else 1.75;L=ez(1.05,1.55,t);a=(.30*math.sin(t*2.6))*(1-L);tip=2.05*L
    for o in G['u']:o.matrix_world=Matrix.Translation((.22*math.sin(t*1.7)*(1-L*.3)-.08*(1-min(1,t*3)),-.13*(1-min(1,t*3)),z+.06*math.sin(L*3.14)))@Matrix.Rotation(a+tip,4,'Y')@Matrix.Rotation(.12*min(1,t*2)*(1-L)+.2*L,4,'X')@Matrix.Rotation(t*.9,4,'Z')
    return [bl.cam((.25,-3.9+.15*min(1,q/60.),.95),(0,0,1.02),lens=32,roll=-3)]
run('pr',N,lambda f:0 if f<G0 else 1,setup,build)
