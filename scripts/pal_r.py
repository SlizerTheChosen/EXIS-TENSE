from kit_r import *;from pal_t import *
def setup(p,s):
    s1.station(s);bl.area((-1.5,-.9,2.3),(-.1,-.1,1.6),.25,(1,.55,.18),34);bl.area((1.2,.5,2.0),(0,0,1.6),.3,(.2,.85,1),60);bl.area((-.35,-1.1,1.9),(0,-.3,1.5),.2,(1,.62,.28),2.4);bl.area((.6,-1.2,.6),(0,-.2,1.5),.5,(.12,.45,.6),3)
def build(f,p):
    you=value(f)=='you';k=ez(SEE,SEE+12,f) if you else 0;r=ez(*REACH,f);j=.4*math.sin(f*.11);bk=f in(40,41,SEE-4,SEE-3)
    hd=dict(lid=(.62+.42*k-.12*r) if not bk else .08,browin=.05*(1-k),browup=.15+.55*k-.15*r,mouth=.12+.18*k,smile=.95*ez(SEE+14,SEE+30,f),gaze=((-.35+.35*k),-.55*(1-k)))
    P=char.full(hd,ra=(mix((-26,-2,113),(-13,-23,116),r),mix((-28,-14,92),(-5,-36,139.5),r)),yaw=-12*(1-k)+j,pitch=17*(1-k)+2,roll=3*k*(1-r)+j,palm=(mix((.9,-.3,0),(.05,-1,-.25),r),None),hkw=(dict(curl=mix((.45,.45,.5,.55),(.03,.02,.03,.06),r),spread=.8+.9*r,thumb=0),{}))
    O=bl.man(P);c=bl.cam((.02,-.64+.03*r,1.55),(-.02,0,1.60),fish=14.6,roll=-5+5*k)
    for o in O:o.location=(0,-.03*r,0)
    return O+[c]
run('pa',N,lambda f:0,setup,build,spp=20)
