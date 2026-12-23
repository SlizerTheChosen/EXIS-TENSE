"""One frame, taken apart: what Blender hands over, and what the shader does with it. args: width height tag (reads the poster layers)"""
import poster_c as P,numpy as np,cv2,re,inspect,textwrap;from PIL import Image,ImageDraw,ImageFont
src=inspect.getsource(P.art);src=re.sub(r"B=\[.*?\] if TG=='tall' else \[.*?\]","B=BB",src);H,W=P.H,P.W
def layer(B):P.BB=B;exec(compile(src,'art','exec'),P.__dict__);return np.asarray(P.finish(P.art(),None,vig=.35,cx=.5))
f=-9.;n=9.;R=np.load('cache/hk/P%s.npz'%P.TG);man=(R['id']>0)&(R['id']<20)
rgb=np.clip(R['rgb'].astype('f4'),0,8);raw=np.uint8(255*np.clip(1-np.exp(-rgb*2.2),0,1)**.4545);nr=np.uint8(np.clip(R['n'].astype('f4')*.5+.5,0,1)*255);z=R['z'].astype('f4');d=np.uint8(255*np.clip(1-(z-.6)/(4.5-.6),0,1)**1.4)
PN=[('1  geometry from equations',layer([f,f,n,n,n])),('2  raw render',raw),('3  normals',nr),('4  depth',np.repeat(d[...,None],3,2)),('5  the code that makes him',layer([f,n,n,n,n])),('6  ink lines',layer([f,f,f,n,n])),('7  halftone',layer([f,f,f,f,n])),('8  final frame',layer([f]*5))]
C,G=1880,40;h=C*9//16;S=Image.new('RGB',(2*C+3*G,4*(h+96)+G),(9,10,16));dr=ImageDraw.Draw(S);ft=ImageFont.truetype('mono.ttf',46)
for i,(t,a) in enumerate(PN):x=G+(i%2)*(C+G);y=G+(i//2)*(h+96);S.paste(Image.fromarray(a).resize((C,h),Image.LANCZOS),(x,y));dr.text((x+4,y+h+16),t,font=ft,fill=(236,226,204))
S.save('out/poster/breakdown.png');S.save('out/poster/breakdown.jpg',quality=93)
