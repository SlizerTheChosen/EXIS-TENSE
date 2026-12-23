"""Joins the shots, letters his thoughts, lays the score. args: folder out [test frame numbers]"""
import sys,os,math,subprocess,numpy as np,cv2;from PIL import Image,ImageDraw,ImageFont
from film_t import *
d,out=sys.argv[1:3];W,H=1920,1080;FT=ImageFont.truetype('lettering.ttf',58)
def bubble(txt,seed,right=False):
    im=Image.new('RGBA',(1500,420),(0,0,0,0));dr=ImageDraw.Draw(im);b=dr.multiline_textbbox((750,190),txt,font=FT,anchor='mm',align='center',spacing=10);bx=(b[0]-62,b[1]-44,b[2]+62,b[3]+48);T=[(b[0]+18,b[3]+18),(b[0]+112,b[3]+30),(b[0]-128,b[3]+118)]
    if right:T=[(b[2]-112,b[3]+30),(b[2]-18,b[3]+18),(b[2]+150,b[3]+100)]
    for o,cl in((9,(26,170,190,255)),(0,(16,17,26,255))):dr.ellipse([bx[0]+o-5,bx[1]+o-5,bx[2]+o+5,bx[3]+o+5],fill=cl);dr.polygon([(x+o+(-7 if i==2 else 0),y+o+(6 if i==2 else 3)) for i,(x,y) in enumerate(T)],fill=cl)
    dr.ellipse(bx,fill=(250,246,236,255));dr.polygon([(T[0][0]+7,T[0][1]-14),(T[1][0]-7,T[1][1]-14),(T[2][0]+9,T[2][1]-5)],fill=(250,246,236,255));dr.multiline_text((750,190),txt,font=FT,fill=(16,17,26,255),anchor='mm',align='center',spacing=10);a=np.asarray(im).astype(np.float32);a[...,:3]*=a[...,3:]/255;return a
def box(txt,seed,soft):
    """a caption box, cut slightly crooked, printed slightly out of register"""
    rg=np.random.RandomState(seed);im=Image.new('RGBA',(1500,420),(0,0,0,0));dr=ImageDraw.Draw(im);b=dr.multiline_textbbox((750,210),txt,font=FT,anchor='mm',align='center',spacing=10);mx,my=38,25
    q=[(b[0]-mx,b[1]-my),(b[2]+mx,b[1]-my),(b[2]+mx,b[3]+my),(b[0]-mx,b[3]+my)];q=[(x+rg.uniform(-7,7),y+rg.uniform(-5,5)) for x,y in q]
    if soft:P,T,E=(14,17,28,235),(247,236,214,255),(247,190,96,255)
    else:P,T,E=(247,238,216,255),(16,17,26,255),(16,17,26,255)
    dr.polygon([(x-7,y+4) for x,y in q],fill=(228,32,36,255));dr.polygon([(x+7,y+7) for x,y in q],fill=(26,170,190,255));dr.polygon(q,fill=P);dr.line(q+[q[0],q[1]],fill=E,width=5,joint='curve');dr.multiline_text((750,210),txt,font=FT,fill=T,anchor='mm',align='center',spacing=10)
    a=np.asarray(im).astype(np.float32);a[...,:3]*=a[...,3:]/255;return a
DARK={'found','smile','undraw','you','choice','player'}
BX=[(AT[s]+a,AT[s]+b,bubble(t,i,kd=='him') if kd else box(t,i,s in DARK),x,y,i) for i,(s,a,b,t,x,y,kd) in enumerate(CAP)]
# one box that sits beside another: his shadow has just left without him, and the line before it stays up
BX.append((AT['chase']+74,AT['chase']+LEN['chase'],box('EVEN MY SHADOW.',41,False),.20,.86,41))
def letter(im,f):
    for a,b,A,x,y,i in BX:
        if a<=f<b:
            k=f-a;sc={0:.72,1:1.10,2:1.03}.get(k,1.);g=f//4;rot=(((i*37)%7)-3)*.35+[0,.25,-.2][(g+i)%3]*.6;M=cv2.getRotationMatrix2D((750,210),rot,sc);h,w=A.shape[:2];ys,xs=np.nonzero(A[...,3]);cx=min(max(x*W,(xs.max()-xs.min())/2+46),W-(xs.max()-xs.min())/2-46);X0,Y0=int(cx-750),int(y*H-210)
            B=cv2.warpAffine(A,M,(w,h),flags=cv2.INTER_LINEAR);x0,y0=max(0,X0),max(0,Y0);x1,y1=min(W,X0+w),min(H,Y0+h);B=B[y0-Y0:y1-Y0,x0-X0:x1-X0];v=im[y0:y1,x0:x1].astype(np.float32);im[y0:y1,x0:x1]=np.clip(v*(1-B[...,3:]/255)+B[...,:3],0,255).astype(np.uint8)
    return im
Y_,X_=np.mgrid[0:H,0:W].astype(np.float32)
_a=math.radians(15);_u=(X_*math.cos(_a)+Y_*math.sin(_a))/44;_v=(-X_*math.sin(_a)+Y_*math.cos(_a))/44;CELL=np.hypot(_u-np.floor(_u)-.5,_v-np.floor(_v)-.5)
def join(kind,K,k,prev,im):
    """the first K frames of a shot, while the last picture is still leaving"""
    p=(k+1)/(K+1);P=prev.astype(np.float32);I=im.astype(np.float32)
    if kind=='dots':                                   # the old picture breaks into print, corner to corner
        sw=(X_/W+Y_/H)/2;r=(p*1.9-sw*1.0)*.80;m=np.clip((r-CELL)*22+.5,0,1)[...,None];return (P*(1-m)+I*m).astype(np.uint8)
    if kind=='ink':                                    # out of one point, like a drop on wet paper: his head going in, her missing face coming out
        cx,cy=INKAT;r_=np.hypot((X_-W*cx),(Y_-H*cy))/(W*.72);e=p**1.35;r=(e*2.05-r_*1.15)*.80;m=np.clip((r-CELL)*20+.5,0,1)[...,None];return (P*(1-m)+I*m).astype(np.uint8)
    if kind=='lamp':                                   # the tube over the platform stutters on
        return np.clip(I*(.06,.70,.16,.98,.34,.85,1.10,.94,1.02)[min(8,k)],0,255).astype(np.uint8)
    if kind=='light':                                  # the headlamp slides off the lens and the train is already here
        g=np.clip((X_/W-(p*1.75-.55))/.5,0,1);g=(g*g*(3-2*g))[...,None];b=1+1.1*(1-p)**2;return np.clip(I*b*(1-g)+np.array([255,250,238],np.float32)*g,0,255).astype(np.uint8)
    if kind=='doors':                                  # his face opens down the middle
        e=p*p*(3-2*p);d=int(W*.52*e);c=int(W*.51);o=im.copy()
        L,R=c-d,c+d
        if L>0:o[:,:L]=prev[:,d:d+L]
        if R<W:o[:,R:]=prev[:,c:c+W-R]
        for a_,b_ in((L-9,L),(R,R+9)):o[:,max(0,a_):max(0,min(W,b_))]=(10,11,18)
        sh=np.exp(-np.clip(np.minimum(X_-L,R-X_),0,None)/60)*.55*((X_>=L)&(X_<R));return (o*(1-sh)[...,None]).astype(np.uint8)
    if kind=='whip':                                   # he bolts and the camera is thrown after him
        h=K//2+1;out=k<h;S=prev if out else im;n=int(520*(((k+1)/h) if out else (1-(k-h+1)/(K-h+1))))|1;t=int(-W*.30*((k+1)/h)**2) if out else int(W*.22*(1-(k-h+1)/(K-h+1))**2)
        S=cv2.warpAffine(S,np.float32([[1,0,t],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REPLICATE);return cv2.blur(S,(n,1))
# a hand on the camera: slow pushes on the shots that stood dead still. (zoom at start, zoom at end, where it leans to, how much it breathes)
CAM=dict(promise=(1.,1.06,.50,.46,.6),waitA=(1.,1.05,.36,.55,.8),waitB=(1.01,1.08,.62,.42,1.),count=(1.,1.05,.55,.42,.8),arrive=(1.,1.04,.5,.4,1.),doors=(1.,1.07,.56,.06,.9),undraw=(1.,1.04,.5,.5,1.2),found=(1.,1.05,.68,.45,.5),
 gone=(1.,1.05,.48,.45,.6),smile=(1.,1.04,.60,.42,.4),again=(1.,1.05,.36,.55,.6),choice=(1.,1.05,.06,.52,.7),turn=(1.02,1.05,.55,.40,.6),you=(1.05,1.,.50,.40,.0),last=(1.,1.09,.43,.42,.0))
INKAT=(.5,.5)
JOIN['player']=('dots',9)                               # the light goes out of his palm dot by dot
def cam(n,q,L,im):
    if n not in CAM:return im
    a,b,cx,cy,h=CAM[n];u=q/max(1,L-1);u=u*u*(3-2*u)*.5+u*.5;z=a+(b-a)*u+.006*min(1,h);t=q/24;w=min(1,q/10)*h
    dx=w*(3.2*math.sin(1.7*t+.4)+1.7*math.sin(3.1*t+1.9));dy=w*(2.4*math.sin(1.3*t+2.)+1.4*math.sin(2.7*t));px,py=W*cx,H*cy
    mx=(z-1)*min(px,W-px)*.95;my=(z-1)*min(py,H-py)*.95;dx=max(-mx,min(mx,dx));dy=max(-my,min(my,dy))
    return cv2.warpAffine(im,np.float32([[z,0,px*(1-z)+dx],[0,z,py*(1-z)+dy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def frames(src,a,b):
    p=subprocess.Popen(['ffmpeg','-v','error','-i',os.path.join(d,'EXIS-TENSE_%s_1080p.mp4'%src),'-vf','select=between(n\\,%d\\,%d)'%(a,b-1),'-vsync','0','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE);n=0
    while 1:
        r=p.stdout.read(W*H*3)
        if len(r)<W*H*3:break
        n+=1;yield np.frombuffer(r,np.uint8).reshape(H,W,3).copy()
    assert n==b-a,(src,n,b-a)
if __name__=='__main__':
    o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%(W,H),'-r','24','-i','-','-i','film.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','19','-maxrate','24M','-bufsize','48M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','320k','-movflags','+faststart',out],stdin=subprocess.PIPE);f=0
    RAIN={'promise','memory','gone','last'};only=os.environ.get('ONLY');prev=None
    for im in frames('open',0,104):o.stdin.write(im.tobytes())      # the cold open sits before 0:00
    for n,s,a,b in EDIT:
        if n in RAIN:src,a,b,k_='z'+n,0,LEN[n],[1]*LEN[n]
        else:src,k_=s,[MAP[n].count(i) for i in range(b-a)]
        INKAT={'memory':(.66,.42),'dots':(.55,.50)}.get(n,(.5,.5));kd,K=JOIN.get(n,('',0));q=0;last=prev
        for j,im in enumerate(frames(src,a,b)):
            for _ in range(k_[j]):
                im_=cam(n,q,LEN[n],im);v=join(kd,K,q,last,im_) if q<K else im_.copy();o.stdin.write(letter(v,f).tobytes());f+=1;q+=1
            prev=im_
        print(n,f,flush=True)
    o.stdin.close();print('rc',o.wait(),f,f/24)
