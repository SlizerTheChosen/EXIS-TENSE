"""Title and name over the art. args: art tag out [name]"""
import sys,numpy as np;from PIL import Image,ImageDraw,ImageFont,ImageFilter
art,tg,out=sys.argv[1:4];name=sys.argv[4] if len(sys.argv)>4 else '';I=Image.open(art).convert('RGB');W,H=I.size
PAPER,RED,CYAN=(247,238,216),(228,32,36),(26,170,190)
def track(d,xy,t,ft,fill,tr):
    x,y=xy
    for c in t:d.text((x,y),c,font=ft,fill=fill);x+=d.textlength(c,font=ft)+tr
def width(t,ft,tr):d=ImageDraw.Draw(Image.new('L',(8,8)));return sum(d.textlength(c,font=ft)+tr for c in t)-tr
a=np.asarray(I).astype('f4');y,x=np.mgrid[0:H,0:W].astype('f4')
if tg=='tall':sh=np.clip((y/H-.66)/.16,0,1)*.80
else:sh=np.clip((.60-x/W)/.34,0,1)*np.clip((y/H-.50)/.22,0,1)*.86
I=Image.fromarray(np.uint8(a*(1-sh[...,None])+np.array([9,10,16])*sh[...,None]))
def title(lines,size,x0,y0,lead,tr):
    global I
    for col,dx,dy in((RED,-.0040,.0022),(CYAN,.0040,.0034),(PAPER,0,0)):
        L=Image.new('L',(W,H));d=ImageDraw.Draw(L);ft=ImageFont.truetype('title.ttf',size)
        for i,t in enumerate(lines):track(d,(x0+dx*min(W,H)*1.6,y0+i*lead+dy*min(W,H)*1.6),t,ft,255,tr)
        I.paste(Image.new('RGB',(W,H),col),(0,0),L)
if tg=='tall':
    m=int(W*.075);t='EXIS-TENSE';s=100;f=ImageFont.truetype('title.ttf',s);tr=.012;s=int(s*(W-2*m)/width(t,f,s*tr));y0=int(H*(.775 if name else .795));title([t],s,m,y0,0,s*tr);bot=y0+int(s*1.28)
else:
    m=int(W*.045);s=int(H*.235);y0=int(H*(.575 if name else .655));title(['EXIS-TENSE'],s,m,y0,0,s*.012);bot=y0+int(s*1.30)
if name:
    d=ImageDraw.Draw(I);t1,t2='DIRECTED BY',name.upper();u=int(min(W,H)*(.024 if tg=='tall' else .026));f1=ImageFont.truetype('mono.ttf',u);f2=ImageFont.truetype('title.ttf',int(u*2.05))
    track(d,(m+u*.15,bot+u*.95),t1,f1,PAPER,u*.22);w1=width(t1,f1,u*.22);track(d,(m+w1+u*1.3,bot+u*.12),t2,f2,PAPER,u*.12)
I.save(out,quality=96)
