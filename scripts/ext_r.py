from kit_r import *;from ext_t import *;import wai_r
G={}
def setup(p,s):
    if p==0:s1.station(s);bl.area((-1.1,-.9,2.0),(0,-.1,1.6),.25,(1,.8,.6),30);bl.area((1.1,.3,2.0),(0,0,1.6),.3,(.6,.85,1),45)
    elif p==1:
        G['u']=wai_r.umbrella();bl.area((-1.6,-2.2,3.2),(0,0,1.0),.5,(1,.9,.8),110);bl.area((1.6,.2,2.6),(0,0,1.0),.5,(.3,.8,1),70);bl.cam((.25,-3.9,.95),(0,0,1.02),lens=32,roll=-3)
        for o in G['u']:                          # hang it from the middle of its shaft so it can turn over
            for v in o.data.vertices:v.co.x+=.08;v.co.y+=.13;v.co.z-=1.75
    else:
        s1.station(s);G['a']=board('LAST TRAIN   1 MIN',(-.3,1.6,2.62));G['b']=board('LAST TRAIN   HERE',(-.3,1.594,2.62));bl.area((-1.4,-.4,2.0),(-.3,1.6,2.6),.3,(1,.56,.2),14);bl.area((1.6,.6,3.2),(-.3,1.6,2.6),.3,(.2,.85,1),30)
def build(f,p):
    if p==0:
        k=ez(6,20,f);g=ez(30,44,f);w=.7*math.sin(f*2.1)*(1-g);bk=f in(26,27)
        P=char.full(dict(lid=(1.05+.2*k) if not bk else .1,browin=-.2,browup=.6+.35*k,mouth=.35+.25*k+.08*math.sin(f*.9),gaze=(.65*k*(1-g)+.05*g,.1*k)),ra=((-27,-8,115),(-13,-21,141)),la=((27,-8,115),(14,-20,140)),palm=((.55,.75,.2),(-.55,.75,.2)),hkw=(dict(curl=(.5,.55,.6,.65),spread=1.,s=.18),)*2,yaw=-8+34*k*(1-g)+w,pitch=4+w,roll=w)
        return bl.man(P)+[bl.cam((.03+.006*math.sin(f*1.9),-1.02+.16*f/B0,1.60),(-.02,0,1.625),lens=36,roll=3-2*f/B0)]
    if p==1:
        t=(f-B0)/24.;z=max(.50,1.95-.55*t-.22*t*t);L=ez(1.55,2.05,t);a=-.25+.35*math.sin(t*2.3)*(1-L);tip=2.05*L
        for o in G['u']:o.matrix_world=Matrix.Translation((.28*math.sin(t*1.7)*(1-L*.3),.0,z+.06*math.sin(L*3.14)))@Matrix.Rotation(a+tip,4,'Y')@Matrix.Rotation(.35*(1-L)+.2*L,4,'X')@Matrix.Rotation(t*.9,4,'Z')
        return []
    q=f-C0;on=q>=FLIP and q not in(FLIP+2,FLIP+3)
    for o in(G['a'],):o.hide_render=on or q in(FLIP-4,FLIP-3,FLIP-1)
    G['b'].hide_render=not on
    return [bl.cam((.10,-.15+.14*q/48,2.18),(-.3,1.6,2.56),lens=25,roll=4)]
run('ex',N,lambda f:0 if f<B0 else 1 if f<C0 else 2,setup,build)
