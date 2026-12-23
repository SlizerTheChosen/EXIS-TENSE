from kit_c import *;from ext_t import *
PAPER=np.array([.93,.90,.82],f32);INKB=INK*.30
def frame(f):
    R=ld('ex',f//2*2);I=R['id']
    if f<B0:
        man=(I>0)&(I<20);al,ee=eyes(R,s1.tiles(R),2.6);sil,inn=edges(R);K=lines(sil*(1-ee*.85),inn*(1-ee*.85),R,LW);lum=R['rgb']@np.array([.3,.55,.15],f32)*al
        tone=np.clip(1-np.exp(-lum*np.where(I==7,9.,np.where((I==6)|(I==8),13.,2.2))),0,1);DD=dots(x,y,9*S,.42);g=.05+.95*sm(-.08,.08,tone*1.12-(1-DD)*.92);him=PAPER*(g*(1-K))[...,None]+INK*.4
        lim=34*(1-ez(2,70,f))**2.0+.4;v=(R['z']+3.*noise(H,W,70*S,7+f//2)*(R['z']/12)<lim)&(np.abs(R['p']).sum(-1)>0);ed=np.exp(-np.abs(R['z']-lim)/(.10*lim+.05))*v      # nothing past this distance is drawn any more
        bgl=lines(np.maximum(sil,0),inn,R,LW*1.15);jt=np.clip(1-np.abs(al-.15)*4,0,1)*(I!=0)*0;t2=.10+.30*sm(-.08,.08,(1-np.exp(-lum*1.6))-(1-DD)*.95)
        bg=np.array([.40,.62,.66],f32)*(t2*(1-bgl)*v)[...,None]+np.array([1.,.55,.2],f32)*(ed*.55*(.4+.6*(DD>.5)))[...,None]+INKB
        o=np.where(man[...,None],him,bg);h=blur(man.astype(f32),1.2*S);o=o+PAPER*(np.clip(h*(1-h)*4,0,1)*ez(24,60,f)*.55)[...,None];return o,.7
    if f<C0:
        t=(f-B0)/84.;al=np.ones((H,W),f32);lum=R['rgb']@np.array([.3,.55,.15],f32);tn=1-np.exp(-lum*1.5);DD=dots(x,y,11*S,.42);sil,inn=edges(R);K=lines(sil,inn,R,3.1 if S>.6 else 2);g_=.28+.72*sm(-.08,.08,tn*1.15-(1-DD)*.92)
        o=np.array([.40,.60,.63],f32)*(.55+.45*sm(-.08,.08,(.30+.75*y/H)-(1-dots(x,y,19*S,.2))*.95))[...,None]
        gy=H*.845;fl=y>gy;o=np.where(fl[...,None],o*.72,o);u=I==12;z_=1.95-.55*t*3.5;sw=max(.15,1-abs(.5-t)*.9);sh=np.exp(-(((x-W*.50)/(W*(.10+.10*t)))**2+((y-H*.90)/(H*.022))**2)**1.5);o=o*(1-.55*t*sh)[...,None]
        o=np.where(u[...,None],np.array([.95,.05,.05],f32)*g_[...,None],o);o=np.where((I==13)[...,None],INK,o);o=o*(1-K[...,None])+INK*K[...,None]
        rg=np.random.RandomState(4);r=np.zeros((H,W),f32)
        for i in range(230):
            z=.4+rg.rand()*1.6;px=(rg.rand()*1.3-.15)*W;v=(.075+.02*rg.rand())*z;py=((rg.rand()+f*v)%1.25-.12)*H;ln=60*z*S;cv2.line(r,(int(px*8),int(py*8)),(int((px-.16*ln)*8),int((py+ln)*8)),float(.45+.3*z*.5),max(1,int(1.6*z*S)),cv2.LINE_AA,3)
        for i in range(26):                                        # rings where the rain lands
            a=(f+int(rg.rand()*14))%14;px=rg.rand()*W;py=gy+rg.rand()*(H-gy);cv2.ellipse(r,(int(px),int(py)),(int((3+a*3.2)*S),int((1+a*.9)*S)),0,0,360,float(.7*(1-a/14)),max(1,int(1.6*S)),cv2.LINE_AA)
        o=o+np.array([.95,1.,1.],f32)*(r*.42)[...,None];return o*.80,.55
    col,K,man=look(R,exp=.62,dens=.09);q=f-C0
    if FLIP<=q<FLIP+3:col=col*1.5
    return col,.8
if __name__=='__main__':go('ex',N,frame)
