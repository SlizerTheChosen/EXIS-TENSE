"""frames + sound -> finished mp4. args: frames_dir wav outfile"""
import sys,os,glob,subprocess
LIB=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'libs')
try:import av
except ImportError:
    subprocess.check_call([sys.executable,'-m','pip','install','--target',LIB,'--no-deps','av']);sys.path.insert(0,LIB);import av
import cv2,wave,numpy as np
from fractions import Fraction
fr=sorted(glob.glob('out/%s/*.jpg'%sys.argv[1]));h,w=cv2.imread(fr[0]).shape[:2]
o=av.open(sys.argv[3],'w',options={'movflags':'+faststart'});v=o.add_stream('libx264',rate=24);v.width,v.height,v.pix_fmt=w,h,'yuv420p';v.options={'crf':'16','preset':'slow'}
q=wave.open(sys.argv[2]);d=np.frombuffer(q.readframes(q.getnframes()),'<i2').reshape(-1,2);a=o.add_stream('aac',rate=q.getframerate());a.bit_rate=256000
for i,f in enumerate(fr):
    F=av.VideoFrame.from_ndarray(cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB),format='rgb24');F.pts=i;F.time_base=Fraction(1,24)
    for p in v.encode(F):o.mux(p)
for p in v.encode():o.mux(p)
for i in range(0,len(d),1024):
    c=d[i:i+1024];A=av.AudioFrame.from_ndarray(np.ascontiguousarray(c).reshape(1,-1),format='s16',layout='stereo');A.sample_rate=q.getframerate();A.pts=i;A.time_base=Fraction(1,q.getframerate())
    for p in a.encode(A):o.mux(p)
for p in a.encode():o.mux(p)
o.close();print('wrote',sys.argv[3],os.path.getsize(sys.argv[3]))
