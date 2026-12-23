"""Whispered words, spoken by a small speech program (he is code, so are they), then placed around the listener's head."""
import ctypes,numpy as np,espeakng_loader as el
_l=ctypes.CDLL(el.get_library_path());_b=[];_CB=ctypes.CFUNCTYPE(ctypes.c_int,ctypes.POINTER(ctypes.c_short),ctypes.c_int,ctypes.c_void_p)
@_CB
def _cb(w,n,e):
    if w and n>0:_b.append(np.ctypeslib.as_array(w,(n,)).copy())
    return 0
_SR=_l.espeak_Initialize(2,0,el.get_data_path().encode(),0);_l.espeak_SetSynthCallback(_cb)
def say(txt,female=False,rate=120,pitch=40,SR=48000):
    _b.clear();r=_l.espeak_SetVoiceByName(b'en-gb+whisperf' if female else b'en-gb+whisper');_l.espeak_SetParameter(1,rate,0);_l.espeak_SetParameter(3,pitch,0);t=txt.encode();_l.espeak_Synth(t,len(t)+1,0,1,0,1,None,None);_l.espeak_Synchronize()
    x=np.concatenate(_b).astype(float)/32768;n=int(len(x)*SR/_SR);x=np.interp(np.arange(n)*_SR/SR,np.arange(len(x)),x);return x/np.abs(x).max()
if __name__=='__main__':
    x=say('Wait for me.');print(_SR,len(x)/48000,np.sqrt((x**2).mean()));X=np.abs(np.fft.rfft(x));f=np.fft.rfftfreq(len(x),1/48000);print([round(float((X[(f>a)&(f<b)]**2).sum()/(X**2).sum()),3) for a,b in((0,200),(200,1000),(1000,3000),(3000,8000),(8000,11000))])
