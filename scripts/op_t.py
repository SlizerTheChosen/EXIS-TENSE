"""Cold open, 104 frames: somebody has just reached the end, and he winds it back to the start. (from the player shot) His world is a video, and it is nearly over. He takes hold of the bar and drags it back to her."""
import math,numpy as np
N=104;PULL=(-50,-40);LOWER=(-200,-190);LOOKDN=(900,901);LOOKUP=(902,903);REACH=(9,21);DRAG=(26,72);LET=(74,84);TURN=(900,901);GONE=(78,94);PUSH=(88,103)
BX0,BX1,BY=.075,.925,.905
def ez(a,b,t):t=min(1,max(0,(t-a)/(b-a)));return t*t*(3-2*t)
LOC=np.array([.02,-.61,1.55]);TO=np.array([-.02,0,1.60]);FISH=14.6
P0,P1,DP=.972,.0,.0004
def prog(f):
    """how far along the film is: true to the frame until he takes hold of it"""
    p=P0+DP*min(f,DRAG[0]);k=ez(DRAG[0],DRAG[1],f);return p*(1-k)+P1*k
def knob(f):return BX0+(BX1-BX0)*prog(f),BY
def ray(u,v):
    """direction through a point of the picture (0..1) in the fisheye lens"""
    z=LOC-TO;z=z/np.linalg.norm(z);x=np.cross((0,0,1),z);x/=np.linalg.norm(x);y=np.cross(z,x);mx=(u-.5)*36;my=(.5-v)*36*9/16;r=math.hypot(mx,my)+1e-9;th=2*math.asin(min(.99,r/(2*FISH)));return math.sin(th)*(mx/r*x+my/r*y)-math.cos(th)*z
def tip(f):
    u,v=knob(f);return LOC+ray(u,v-.012)*.235
