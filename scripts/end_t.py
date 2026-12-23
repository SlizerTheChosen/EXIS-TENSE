"""Last shot, 144 frames. One dot, then another, then the platform and him, the same as before. Ends on his raised hand, which is where the film begins."""
import math
N=144
def ez(a,b,t):t=min(1,max(0,(t-a)/(b-a)));return t*t*(3-2*t)
src=lambda f:min(f//2*2,N-2)
