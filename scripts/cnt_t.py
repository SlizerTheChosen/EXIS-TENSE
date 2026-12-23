"""Count shot, 156 frames. A 0-67: he counts his fingers, and there are five. B 68-155: he checks his face in a puddle. It breaks, and comes back the same."""
import math
N=156;A1=68;UP=(8,18,28,38,48);DRIP=(84,116)
def ez(a,b,t):t=min(1,max(0,(t-a)/(b-a)));return t*t*(3-2*t)
src=lambda f:f//2*2
def count(f):return sum(f>=u for u in UP)
