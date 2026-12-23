from kit_c import *;from pro_t import *
PAPER=np.array([.93,.90,.82],f32);WET=np.array([.40,.60,.63],f32)
def frame(f,rf=None):
    rf=f if rf is None else rf
    R=ld('pr',f//2*2);I=R['id'];p=0 if f<G0 else 1;al,ee=eyes(R,np.ones((H,W),f32),2.2);lum=R['rgb']@np.array([.3,.55,.15],f32);tn=1-np.exp(-lum*1.5);DD=dots(x,y,11*S,.42);sil,inn=edges(R);sil=sil*(1-ee*.8);inn=inn*(1-ee*.8);K=lines(sil,inn,R,3.0 if S>.6 else 2)
    g=.14+.86*sm(-.08,.08,tn*1.15-(1-DD)*.92);gy=H*(.845 if p else .93);bg=WET*(.55+.45*sm(-.08,.08,(.30+.75*y/H)-(1-dots(x,y,19*S,.2))*.95))[...,None];bg=np.where((y>gy)[...,None],bg*.72,bg);o=bg;M=I%100;him=I>=100
    def put(m,c,k=g):
        nonlocal o;o=np.where(m[...,None],np.array(c,f32)*k[...,None],o)
    put(np.isin(I,(7,8,9,10)),(.15,.33,.39));put(I==6,(.24,.07,.045),.4+1.*g);put((I==1),PAPER,.82+.18*g);put(I==12,(.95,.05,.05),.28+.72*g);put(I==13,INK,g*0+1)
    if p==0:
        put(him&(M==7),(.95,.07,.07),.22+.78*g);put(him&(M==1),(.98,.70,.44),.45+.55*g);put(him&(M==6),(.06,.065,.10),.5+.9*g);put(him&np.isin(M,(8,9,10)),(.09,.11,.17),.5+.7*g);put(him&(M==2),PAPER,g*0+1);put(him&(M==3),(.16,.52,.58),g*0+1);put(him&(M==4),INK,g*0+1);put(him&(M==5),(1,1,1),g*0+1)
    o=o*(1-K[...,None])+INK*K[...,None]
    if p==1 and f<BR[1]+26:                       # she comes apart from the face outwards, as print
        k=ez(BR[0],BR[1],f);man=(I>0)&(I<11);d=np.hypot((x/W-.488)*1.6,(y/H-.405)*.62);n=noise(H,W,40*S,31);T=d*1.5+.30*n;m=sm(-.05,.05,k*1.55-T-.22*(DD-.5)-.10)*man
        o=o*(1-m[...,None])+bg*m[...,None];e=np.exp(-np.abs(k*1.55-T-.10)*16)*man*(k>0)*(k<1);o=o+np.array([1.,.85,.6],f32)*(e*.55)[...,None]
        rg=np.random.RandomState(6);L_=np.zeros((H,W,3),f32)
        for i in range(620):
            u=rg.rand(6);px=.488+(u[0]-.5)*.17*(1 if u[1]>.35 else .6);py=.33+.56*u[1];t0=BR[0]+4+(BR[1]-BR[0])*min(1,np.hypot((px-.488)*1.6,(py-.405)*.62)*1.5+.15*u[2]);a=(f-t0)/24.
            if a<=0:continue
            X=(px+(u[3]-.5)*.22*a)*W;Y=(py+.02*a+.62*a*a-(u[4]*.10)*a)*H;fl=gy+(H-gy)*(.15+.7*u[5])
            if Y>fl:Y=fl-abs(math.sin((a-.5)*7+u[2]*3))*22*S*max(0,1-(a-.6)*1.2)
            r=(2.5+6*u[4])*S*max(0,1-max(0,a-1.0)*1.1)
            if r>.6:c=[(.15,.33,.39),(.15,.33,.39),(.93,.90,.82),(.24,.07,.045)][int(u[2]*3.99)];cv2.circle(o,(int(X*16),int(Y*16)),int(r*16),c,-1,cv2.LINE_AA,4)
    if p==1:
        u=I==12;t=max(0,f-DROP)/36.;sh=np.exp(-(((x-W*.50)/(W*.16))**2+((y-H*.90)/(H*.022))**2)**1.5);o=np.where(u[...,None],o,o*(1-.5*min(1,t+.15)*sh)[...,None])
    r=np.zeros((H,W),f32);rg=np.random.RandomState(4)
    for i in range(260):
        z=.4+rg.rand()*1.6;px=(rg.rand()*1.3-.15)*W;v=(.075+.02*rg.rand())*z;py=((rg.rand()+rf*v)%1.25-.12)*H;ln=60*z*S;cv2.line(r,(int(px*8),int(py*8)),(int((px-.16*ln)*8),int((py+ln)*8)),float(.45+.3*z*.5),max(1,int(1.6*z*S)),cv2.LINE_AA,3)
    for i in range(26):
        a=(rf+int(rg.rand()*14))%14;px=rg.rand()*W;py=gy+rg.rand()*(H-gy);cv2.ellipse(r,(int(px),int(py)),(int((3+a*3.2)*S),int((1+a*.9)*S)),0,0,360,float(.7*(1-a/14)),max(1,int(1.6*S)),cv2.LINE_AA)
    return (o+np.array([.95,1.,1.],f32)*(r*.42)[...,None])*.80,.55
if __name__=='__main__':go('pr',N,frame)
