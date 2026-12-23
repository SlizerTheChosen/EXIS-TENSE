import numpy as np
from skimage.measure import marching_cubes
def V(*a): return np.array(a,np.float32)
def ln(x,y,z): return np.sqrt(x*x+y*y+z*z)
def su(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def ss(a,b,k): # a minus b
    h=np.clip(.5-.5*(a+b)/k,0,1); return a*(1-h)-b*h+k*h*(1-h)
def si(a,b,k): return -su(-a,-b,k)
def ell(P,c,r):
    x,y,z=[(P[i]-c[i])for i in range(3)]
    k0=ln(x/r[0],y/r[1],z/r[2]); k1=ln(x/r[0]**2,y/r[1]**2,z/r[2]**2)
    return k0*(k0-1)/np.maximum(k1,1e-6)
def sph(P,c,r): return ln(P[0]-c[0],P[1]-c[1],P[2]-c[2])-r
def cap(P,a,b,ra,rb=None):
    rb=ra if rb is None else rb
    a=np.asarray(a,float);b=np.asarray(b,float);d=b-a
    t=np.clip(sum((P[i]-a[i])*d[i] for i in range(3))/max((d@d),1e-9),0,1)
    return ln(*[P[i]-a[i]-d[i]*t for i in range(3)])-(ra+(rb-ra)*t)
def box(P,c,h,r=0,R=None):
    q=[P[i]-c[i] for i in range(3)]
    if R is not None: q=[sum(R[j][i]*q[j] for j in range(3)) for i in range(3)]
    q=[abs(q[i])-h[i]+r for i in range(3)]
    return ln(*[np.maximum(v,0) for v in q])+np.minimum(np.maximum(q[0],np.maximum(q[1],q[2])),0)-r
def grid(lo,hi,s):
    ax=[np.arange(lo[i],hi[i]+s,s,dtype=np.float32) for i in range(3)]
    return np.meshgrid(*ax,indexing='ij',sparse=True)
def mesh(f,lo,hi,s):
    P=grid(lo,hi,s); d=np.broadcast_to(f(P),[P[0].shape[0],P[1].shape[1],P[2].shape[2]]).astype(np.float32)
    v,fc,_,_=marching_cubes(d,0,spacing=(s,s,s)); return v+np.array(lo),fc[:,::-1]
