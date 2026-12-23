from kit_c import *;from wai_t import *
PAPER=np.array([.93,.90,.82],f32)
FL=[1,1,.35,1,.6,1,1,1]
def frame(f,rf=None):
    rf=f if rf is None else rf
    g=f//2*2;R=ld('wa',g);p=part(f);I=R['id']
    if p!=2:
        exp={0:.62,1:.62,3:.66}[p];col,K,man=look(R,exp=exp,dens={0:.075,1:.10,3:.10}[p]);
        if p==0 and 20<=f<36 or p==0 and 84<=f<92:col=col*FL[f//2%8]
        if p==3:
            t=(f-324)/60.;h=np.array([1.,.86,.62],f32);b=np.exp(-((x/W-1.06)**2/.16+(y/H-.42)**2/.30));col=col+h*(b*1.5*t**2.4*(.55+.6*dots(x,y,16*S,.12)))[...,None]
            if f>=380:col=col*(1+.9*(f-379))+h*.16*(f-379)
        return col,.8
    # the memory: three colours on wet paper, the way things look when you are not sure
    t=(f-204)/119.;man=I>0;al,ee=eyes(R,np.ones((H,W),f32),1);lum=R['rgb']@np.array([.3,.55,.15],f32);tn=1-np.exp(-lum*1.5);DD=dots(x,y,11*S,.42);sil,inn=edges(R);K=lines(sil,inn,R,3.1 if S>.6 else 2)
    g_=.10+.90*sm(-.08,.08,tn*1.15-(1-DD)*.92);bg=np.array([.40,.60,.63],f32)*(.55+.45*sm(-.08,.08,(.30+.75*y/H)-(1-dots(x,y,19*S,.2))*.95))[...,None];o=bg
    um=I==12;o=np.where(man[...,None],np.array([.13,.30,.36],f32)*g_[...,None]+np.array([.02,.04,.06],f32),o);o=np.where((I==1)[...,None],PAPER*(.80+.20*g_)[...,None],o);o=np.where(um[...,None],np.array([.95,.05,.05],f32)*(.28+.72*g_)[...,None],o)
    o=np.where((I==6)[...,None],np.array([.20,.055,.035],f32)*(.35+1.1*g_)[...,None],o)
    o=o*(1-K[...,None])+INK*K[...,None]
    rg=np.random.RandomState(4);r=np.zeros((H,W),f32)      # rain
    for i in range(230):
        z=.4+rg.rand()*1.6;px=(rg.rand()*1.3-.15)*W;v=(.075+.02*rg.rand())*z;py=((rg.rand()+rf*v)%1.25-.12)*H;ln=60*z*S;cv2.line(r,(int(px*8),int(py*8)),(int((px-.16*ln)*8),int((py+ln)*8)),float(.45+.3*z*.5),max(1,int(1.6*z*S)),cv2.LINE_AA,3)
    o=o*(1-.0*r[...,None])+np.array([.95,1.,1.],f32)*(r*.42)[...,None]
    fc=I==1;k=ez(.62,.98,t)                                # the face does not resolve, it only gets closer
    if k>0:q=noise(H,W,34*S,60+f//2);w=sm(.62-.30*k,.66-.30*k,q)*fc*(R['p'][...,2]>1.52)*(R['p'][...,1]<.02);o=o*(1-.55*w[...,None])+np.array([.40,.60,.63],f32)*(.55*w)[...,None]
    e=ez(.93,1.,t);o=o*(1-e*.0);return o*.80,.55
if __name__=='__main__':go('wa',N,frame)
