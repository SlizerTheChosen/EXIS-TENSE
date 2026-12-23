"""Outline shot, version 2, 408 frames. A 0-83 the ink comes off his hands as code. B 84-191 he finds what he was waiting for. C 192-303 he finds his smile. D 304-407 he lets go."""
import math
N=408;A1=84;B1=192;C1=304
def ez(a,b,t):t=min(1,max(0,(t-a)/(b-a)));return t*t*(3-2*t)
src=lambda f:f//2*2
def part(f):return sum(f>=c for c in(A1,B1,C1))
def params(f):      # the numbers on screen in part C are these, and they are what moves his face
    if f<A1:return dict(mouth=.45+.15*math.sin(f*.5),smile=0.,lid=1.15,browin=-.1,browup=.75,gaze=(.35*math.sin(f*.12),-.75))
    if f<B1:
        t=f-A1;h=ez(52,62,t);d=ez(76,92,t);bk=t in(48,49);return dict(mouth=.22+.22*h-.12*d,smile=0.,lid=(1.0+.22*h-.45*d) if not bk else .1,browin=-.15*h-.15*d,browup=.35+.5*h,gaze=(-.62+.16*math.sin(t*.45)*(1-h),-.02-.5*d))
    if f<C1:
        t=f-B1;s=ez(50,84,t);return dict(mouth=.34-.12*s,smile=round(1.*s,2),lid=.92+.10*ez(20,30,t)-.24*s,browin=-.20+.25*s,browup=.80-.45*s,gaze=(-.62+.18*math.sin(t*.5)*(1-s)+.55*ez(92,102,t),-.02))
    t=f-C1;k=ez(16,28,t);return dict(mouth=.20,smile=1.,lid=.85-.78*k,browin=.05,browup=.35,gaze=(0,0))
