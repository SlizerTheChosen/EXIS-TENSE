"""Puts his left index fingertip on a point in space (cm)."""
import math,numpy as np
C1=(.04,1.35,1.4,1.45)
def hand_tip():                # index fingertip in the hand's own space, cm
    c=C1[0];p=np.array([3.0,0,9.0]);a=0;sp=2.9*.055*.4
    for k,fr in enumerate((.46,.31,.25)):a+=c*(1 if k==0 else 1.25);p=p+7.4*fr*np.array([np.sin(sp),-np.sin(a),np.cos(a)])
    p=p+np.array([0,-.3,.8]);p[0]*=-1;return p
def solve(T):
    """elbow and wrist (cm) that put the left index fingertip on T (cm)"""
    S=np.array([17.5,0.,136.5]);w=T+np.array([0,14,-9.]);n0=np.array([0,-.55,-.85])
    for _ in range(30):
        m=S+(w-S)*.5;dist=np.linalg.norm(w-S);bend=math.sqrt(max(0,26.**2-min(dist*.5,25.9)**2));e=m+np.array([.45,.10,-.88])*bend;u=(w-e);u/=np.linalg.norm(u);n=n0-u*(n0@u);n/=np.linalg.norm(n);M=np.stack([np.cross(-n,u),-n,u],1);w=w+.7*(T-(M@hand_tip()+w+u*2.5))
    return tuple(e),tuple(w),tuple(n0)
