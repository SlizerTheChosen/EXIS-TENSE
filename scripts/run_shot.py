"""Render on the GPU and colour on the CPU at the same time; restart any render that stalls. args: render.py colour.py width shards procs cachedir"""
import subprocess,sys,os,time,glob
B=os.environ.get('ET_BLENDER',r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe');r,c,w,k,p,d=sys.argv[1:7];k=int(k);t=time.time()
go=lambda i:subprocess.Popen([B,'-b','--factory-startup','--python-use-system-env','--python-exit-code','1','-P',r,'--',w,str(i),str(k)])
C=subprocess.Popen([sys.executable,c,w],env=dict(os.environ,ET_PROCS=p));S={i:go(i) for i in range(k)};last={i:time.time() for i in S};tries={i:0 for i in S};seen=-1
while S:
    time.sleep(2)
    for i in list(S):
        f='cache/%s/t%d.exr'%(d,i)
        if os.path.exists(f):last[i]=max(last[i],os.path.getmtime(f))
        rc=S[i].poll();stall=time.time()-last[i]>120
        if rc==0:S.pop(i);continue
        if rc is not None or stall:
            tries[i]+=1;print('RESTART shard %d (%s)'%(i,'stalled' if rc is None else 'exit %s'%rc),flush=True)
            if rc is None:S[i].kill();S[i].wait()
            if tries[i]>6:C.kill();sys.exit('shard %d keeps failing'%i)
            last[i]=time.time();S[i]=go(i)
    if C.poll() not in(None,0):[q.kill() for q in S.values()];sys.exit('colouring failed')
print('RENDER %.1fs'%(time.time()-t),flush=True);rc=C.wait();print('ALL %.1fs'%(time.time()-t),flush=True);sys.exit(rc)
