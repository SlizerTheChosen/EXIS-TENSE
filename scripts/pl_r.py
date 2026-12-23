from kit_r import *;from pl_t import *;from reach import solve,C1
def setup(p,s):
    s1.station(s);bl.area((-1.5,-.9,2.3),(-.1,-.1,1.6),.25,(1,.55,.18),34);bl.area((1.2,.5,2.0),(0,0,1.6),.3,(.2,.85,1),60);bl.area((-.35,-1.1,1.9),(0,-.3,1.5),.2,(1,.62,.28),2.4);bl.area((.6,-1.2,.6),(0,-.2,1.5),.5,(.12,.45,.6),3);bl.area((.0,-1.0,1.1),(0,-.1,1.55),.3,(1,.80,.55),2.2)
def build(f,p):
    r=1-ez(*LOWER,f);dn=ez(*LOOKDN,f)*(1-ez(*LOOKUP,f));g=ez(*REACH,f)*(1-ez(*LET,f));dr=ez(DRAG[0],DRAG[0]+8,f)*(1-ez(LET[0],LET[1],f));u,_=knob(f);tn=ez(*TURN,f);j=.4*math.sin(f*.11);bk=f in(62,63,106,107,132,133)
    fol=(u-.5)*2                                    # his eyes follow the bar
    gx=.62*dn+fol*.6*max(dr,ez(142,148,f)*(1-ez(DRAG[0],DRAG[0]+4,f)));gy=-.80*dn-.70*max(dr,ez(142,148,f)*(1-dr)*(f<DRAG[0]+4))
    hd=dict(lid=(1.0-.12*dn-.10*dr) if not bk else .08,browin=.02-.18*dn,browup=.45+.35*dn-.15*ez(118,128,f),mouth=.18+.12*dn,smile=.95*(1-ez(46,58,f))+.75*ez(120,134,f),gaze=(gx,gy))
    e,w,n=solve(tip(f)*100);rE,rW=(25,2,112),(25,-6,87)
    P=char.full(hd,ra=(mix((-26,-2,113),(-13,-23,116),r),mix((-28,-10,90),(-5,-36,139.5),r)),la=(mix(rE,e,g),mix(rW,w,g)) if g>0 else (rE,rW),yaw=10*dn+9*fol*dr+j,pitch=2+15*dn+9*dr,roll=3*dn-2*fol*dr+j,palm=(mix((.9,-.3,0),(.05,-1,-.25),r),tuple(mix((-.9,-.3,0),n,g))),
        hkw=(dict(curl=mix((.45,.45,.5,.55),(.03,.02,.03,.06),r),spread=.8+.9*r,thumb=0),dict(curl=tuple(mix((.4,.45,.5,.55),C1,g)),spread=.4,thumb=.9*g+.1,s=.15)))
    O=bl.man(P)
    for o in O:o.location=(0,-.03*r+.10*tn,0);o.rotation_euler=(0,0,-2.7*tn)
    return O+[bl.cam(tuple(LOC),tuple(TO),fish=FISH,roll=0)]
run('pl',N,lambda f:0,setup,build,spp=18)
