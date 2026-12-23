"""Renders EXIS-TENSE from nothing. Needs Blender 5.x, Python 3.10+, ffmpeg and the packages in requirements.txt.

    python make_film.py                 everything, 1080p
    python make_film.py --list          show the steps and stop
    python make_film.py --from palm     carry on from a shot
    python make_film.py --sound         only the sound (no Blender, about a minute)

Set ET_BLENDER to your blender executable. ET_SHARDS is how many Blenders run at once (3 is right for 8 GB of video memory)."""
import os,sys,subprocess,shutil,time,wave,glob
HERE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'scripts');W=os.environ.get('ET_WIDTH','1920');PY=sys.executable
B=os.environ.get('ET_BLENDER') or shutil.which('blender') or r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
K=os.environ.get('ET_SHARDS','3');P=str(max(2,(os.cpu_count() or 4)-4))
# name in the edit: (render+colour scripts, frames folder)
SHOTS=[('hook','hook','hk'),('train','trn','tr'),('dots','dts','dt'),('chase','run','rn'),('ending','end','en'),('count','cnt','ct'),('wait','wai','wa'),('doors','dor','do'),('outline','ln2','l2'),('palm','pal','pa'),('links','ext','ex'),('promise','pro','pr'),('choice','fin','fi')]
def silent(frames):
    n=len(glob.glob(os.path.join(HERE,'out',frames,'*.jpg')));w=wave.open(os.path.join(HERE,'silence.wav'),'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(48000);w.writeframes(b'\0'*(n*2000*4));w.close();return 'silence.wav'
def run(*a):print('>',*[os.path.basename(str(x)) for x in a],flush=True);subprocess.check_call([str(x) for x in a],cwd=HERE,env=dict(os.environ,ET_BLENDER=B,PYTHONIOENCODING='utf8'))
def shot(s,f):
    if s=='hook':run(B,'-b','--factory-startup','-P','hook_r.py','--',W);run(PY,'hook_c.py',W)
    else:run(PY,'run_shot.py',s+'_r.py',s+'_c.py',W,K,P,f+W)
def clip(n,f):run(PY,'mux.py',f,silent(f),os.path.join('..','clips','EXIS-TENSE_%s_1080p.mp4'%n))
def rain():
    run(PY,'rtc_c.py',W)                                          # the rain, coloured again on the film's own clock
    for n in('promise','memory','gone','last'):clip('z'+n,'z_'+n)
def sound():
    for s in('hook_s.py','end_s.py'):run(PY,s)
    run(PY,'film_s.py')
STEPS=[(n,lambda s=s,f=f,n=n:(shot(s,f),clip(n,f))) for n,s,f in SHOTS]+[('rain',rain),('player',lambda:(shot('pl','pl'),clip('player','pl'))),('open',lambda:(shot('op','op'),clip('open','op'))),('sound',sound),('edit',lambda:run(PY,'film_c.py',os.path.join('..','clips'),os.path.join('..','EXIS-TENSE.mp4')))]
if __name__=='__main__':
    a=sys.argv[1:];names=[n for n,_ in STEPS]
    if '--list' in a:print('\n'.join(names));sys.exit()
    if '--sound' in a:STEPS=[s for s in STEPS if s[0]=='sound']
    if '--from' in a:STEPS=STEPS[names.index(a[a.index('--from')+1]):]
    for d in('clips',os.path.join('scripts','cache'),os.path.join('scripts','out')):os.makedirs(os.path.join(os.path.dirname(HERE),d),exist_ok=True)
    t=time.time()
    for n,f in STEPS:print('\n== %s  (%.0f min in)'%(n,(time.time()-t)/60),flush=True);f()
