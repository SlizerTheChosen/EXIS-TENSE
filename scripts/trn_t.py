"""Train shot: shared timing. 132 frames. Windows rush past, brake, stop. Four of him turn to look. Lights die. Push into the code."""
import math
N=132;STOP=60;RS=2.1;WW=.47;Z0,Z1=.92,2.24;TY=-1.75
def ez(a,b,t):t=min(1,max(0,(t-a)/(b-a)));return t*t*(3-2*t)
def offs(f):return 0. if f>=STOP else 18.18*(1-f/STOP)**2.3     # 18.18 m = 6 door-to-door lengths
def base(n):return 2.04-3.03*(n//2)-1.05*(n%2)
def wins(f):   # (slot, style, x) of windows in view
    X=offs(f);return [(n%8,n%4,base(n)+X) for n in range(-4,40) if abs(base(n)+X)<(4.0 if f<104 else 3.4)]
TURN=[70,73,76,82]            # each head snaps round on its own beat, code last
OFF=[94,98,102,999]           # window lights die, code stays
def look(style,x,f):
    him=math.atan2(x,2.87);side=him-1.15;k=ez(TURN[style],TURN[style]+4,f);over=.16*math.exp(-max(0,f-TURN[style]-4)*.55)*(1 if f>TURN[style]+3 else 0)
    if style==3 and f>=104:cx,cy,_=camp(f);him=him+(math.atan2(x*1.165-cx,cy+2.37)-him)*ez(104,112,f)
    return side+(him-side)*k+over
def lit(style,f):
    if f<OFF[style]:return 1.
    return [.0,.55,.0][min(2,(f-OFF[style]))]
def camp(f):
    k=ez(105,130,f)**1.15;return (0+(-2.25)*k,2.02+(-1.38-2.02)*k,1.60+.08*k)
def camto(f):
    k=ez(104,124,f);return (-2.38*k,-1.75-.6*k,1.55+.13*k)
