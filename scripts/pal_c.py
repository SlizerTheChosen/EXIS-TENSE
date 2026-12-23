from kit_c import *;from pal_t import *
PAPER=np.array([1.,.93,.80],f32);AMB=np.array([1.,.52,.12],f32)
def frame(f):
    R=ld('pa',f//2*2);col,K,man=look(R,exp=.64,dens=.10);I=R['id'];q=ez(TOUCH,TOUCH+10,f)
    if f>=TOUCH-2:                                # contact: the print of his hand is pressed onto the glass, then its dots grow until they are all there is
        hand=(I==1)&(R['p'][...,1]<-.24);a=f-TOUCH;p=26*S;k=ez(TOUCH+2,N-14,f);DD=dots(x,y,p,.42);h=blur(hand.astype(f32),3*S);gl=blur(h,60*S)
        d2=h*sm(-.06,.06,.30+1.0*k-(1-DD));c=np.array([1.,.62,.20],f32);col=col*(1-.55*q)+0;col=col*(1-d2[...,None]*q)+c*.62*(d2*q)[...,None]+AMB*(gl*.35*q)[...,None]
        s_=ez(TOUCH+18,N-3,f);e=np.hypot((x/W-.47),(y/H-.52)*H/W);m=sm(-.05,.05,s_*2.1-e*1.7-DD*.55-.06);col=col*(1-m[...,None])+INK*.30*m[...,None]
    if False:                                 # the line
        F1=int(62*S);ft=ImageFont.truetype('mono.ttf',F1);v=value(f);A='waiting_for = ';im=Image.new('L',(W,H));d=ImageDraw.Draw(im);X=W*.5-d.textlength(A+'None',font=ft)/2;Y=H*.835;d.text((X,Y),A,font=ft,fill=255);hi=Image.new('L',(W,H));dh=ImageDraw.Draw(hi);x1=X+d.textlength(A,font=ft);dh.text((x1,Y),v,font=ft,fill=255)
        cur=(f//8)%2==0 or ERASE[0]<=f<TYPE[-1]+4;x2=x1+d.textlength(v,font=ft)
        if cur and f<REACH[1]:dh.rectangle((x2+5*S,Y+4*S,x2+31*S,Y+F1*1.08),fill=255)
        o=1-ez(REACH[1]-6,TOUCH+6,f);t=np.asarray(im).astype(f32)/255*o;u=np.asarray(hi).astype(f32)/255*o;bx=blur(((np.abs(x-W/2)<W*.29)&(np.abs(y-Y-F1*.6)<F1*.95)).astype(f32),5*S)*.80*o;col=col*(1-bx[...,None])+INK*.35*bx[...,None];w=1.+1.2*ez(TYPE[-1],TYPE[-1]+4,f)*(1-.5*ez(TYPE[-1]+4,TYPE[-1]+20,f))
        col=np.maximum(col,PAPER*(t*.75)[...,None]);col=np.maximum(col,AMB*(u*2.4)[...,None])+(blur(u,10*S)*1.+blur(u,44*S)*1.5)[...,None]*AMB*w*.8
    return col,.75
if __name__=='__main__':go('pa',N,frame)
