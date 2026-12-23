"""The rainy shots, coloured again on the film's own clock so the rain never stutters. Also the last shot."""
from kit_c import *;import film_t as F,pro_c,wai_c
def job(a):
    n,f=a;cv2.setNumThreads(1);d='out/z_'+n;fn=d+'/%04d.jpg'%f
    if n=='last':
        k=min(74,41+f*33/170.);r,v=pro_c.frame(int(k)//2*2,41+f)
        c=ez(170,194,f);DD=dots(x,y,30*S,.42)
        if c>0:e=np.hypot((x/W-.47),(y/H-.50)*H/W);m=sm(-.05,.05,c*1.55-(.66-e)*1.1-DD*.30-.02);r=r*(1-m[...,None])+INK*.30*m[...,None]
        im=finish(r.astype(f32),None,vig=v)
        if f>=196:
            im=im.astype(f32)
            if (f//7)%2==0:im[(np.abs(x-W/2)<15*S)&(np.abs(y-H/2)<31*S)]=(255,226,170)
            im=np.clip(im+blur(((np.abs(x-W/2)<15*S)&(np.abs(y-H/2)<31*S)).astype(f32),26*S)[...,None]*np.array([255,150,50],f32)*(.5 if (f//7)%2==0 else 0),0,255).astype(np.uint8)
    else:
        src=F.MAP[n][f]
        if n=='memory':r,v=wai_c.frame(244+src,244+f)
        else:r,v=pro_c.frame((156 if n=='gone' else 0)+src,(156 if n=='gone' else 0)+f)
        im=finish(r.astype(f32),None,vig=v)
    cv2.imwrite(fn,im[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,95]);return n,f
if __name__=='__main__':
    J=[]
    for n in('promise','memory','gone','last'):os.makedirs('out/z_'+n,exist_ok=True);J+=[(n,f) for f in range(F.LEN[n])]
    if len(sys.argv)>2:J=[(a.split(':')[0],int(a.split(':')[1])) for a in sys.argv[2:]]
    with Pool(max(2,(os.cpu_count() or 4)-4)) as P:
        for a in P.imap_unordered(job,J,chunksize=1):print('FRAME',*a,flush=True)
