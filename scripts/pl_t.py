"""The player, 308 frames. His world is a video, and it is nearly over. He takes hold of the bar and drags it back to her."""
import math,numpy as np
N=308;PULL=(4,34);LOWER=(28,46);LOOKDN=(48,60);LOOKUP=(108,117);REACH=(146,161);DRAG=(165,236);LET=(238,250);TURN=(244,270);GONE=(266,290);PUSH=(284,307)
BX0,BX1,BY=.075,.925,.905
def ez(a,b,t):t=min(1,max(0,(t-a)/(b-a)));return t*t*(3-2*t)
LOC=np.array([.02,-.61,1.55]);TO=np.array([-.02,0,1.60]);FISH=14.6
def _start():
    import film_t as F
    return F.AT['player']/F.N,(F.AT['promise']+14)/F.N,1/F.N
P0,P1,DP=_start()
def prog(f):
    """how far along the film is: true to the frame until he takes hold of it"""
    p=P0+DP*min(f,DRAG[0]);k=ez(DRAG[0],DRAG[1],f);return p*(1-k)+P1*k+DP*max(0,f-DRAG[1])
def knob(f):return BX0+(BX1-BX0)*prog(f),BY
def ray(u,v):
    """direction through a point of the picture (0..1) in the fisheye lens"""
    z=LOC-TO;z=z/np.linalg.norm(z);x=np.cross((0,0,1),z);x/=np.linalg.norm(x);y=np.cross(z,x);mx=(u-.5)*36;my=(.5-v)*36*9/16;r=math.hypot(mx,my)+1e-9;th=2*math.asin(min(.99,r/(2*FISH)));return math.sin(th)*(mx/r*x+my/r*y)-math.cos(th)*z
def tip(f):
    u,v=knob(f);return LOC+ray(u,v-.012)*.235
