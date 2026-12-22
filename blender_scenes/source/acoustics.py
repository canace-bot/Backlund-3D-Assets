"""48 kHz stereo sound editing. Gains in dBFS. Curves use seconds."""
from approved import base,stem,field,edge,level,signal,np,subprocess
from timeline import rate,duration
from scipy.io import wavfile
from functools import lru_cache

def db(g):
    return 10**(g/20)

def length(y):
    return np.arange(len(y),dtype='f')/rate

def envelope(y,t,v):
    return y*np.interp(length(y),t,v).astype('f')[:,None]

def eq(y,lo=0,hi=0,n=2):
    if lo and hi:hz,mode=(lo,hi),'bandpass'
    elif lo:hz,mode=lo,'highpass'
    elif hi:hz,mode=hi,'lowpass'
    else:return y
    sos=signal.butter(n,hz,mode,fs=rate,output='sos')
    return signal.sosfilt(sos,y,axis=0).astype('f')

def speed(y,k):
    return signal.resample_poly(y,1000,int(round(1000*k)),axis=0).astype('f')

def at_level(y,gain,peak=False):
    ref=np.abs(y).max() if peak else np.sqrt(np.mean(y*y))
    return y*(db(gain)/ref)

def tame(y,crest=4):
    # Look ahead 4 ms for a close recorded droplet, recover over the next 60 ms.
    from scipy.ndimage import maximum_filter1d
    m=np.max(abs(y),axis=1)
    target=crest*np.sqrt(np.mean(y*y))
    held=maximum_filter1d(m,3072,origin=1290)
    gain=np.minimum(1,target/(held+1e-8))**.84
    gain=signal.lfilter([.008],[1,-.992],gain,zi=[.992*gain[0]])[0]
    return y*gain.astype('f')[:,None]

def balance(y,p):
    # Constant power. The short ITD is for narrow sources only.
    p=np.clip(p,-.91,.91)
    gains=np.sqrt(np.stack((1-p,1+p),axis=-1)).astype('f')
    if y.ndim==1:y=y[:,None]
    y=y*gains
    if np.ndim(p)==0 and abs(p)>.045:
        ch=int(p<0)
        i=round(20*abs(p))
        if i:y[i:,ch],y[:i,ch]=y[:-i,ch].copy(),0
    return y

def blank(sec=duration):
    return np.zeros((round(sec*rate),2),'f')

def place(dst,t,y):
    offset=round(t*rate)
    a=max(0,offset)
    b=min(len(dst),offset+len(y))
    if b>a:dst[a:b]+=y[a-offset:b-offset]

# Early returns, then a diffuse stereo tail with a faster HF decay.
@lru_cache(None)
def response(space):
    seed,rt,first,cut={
       'room':(1,.61,.008,6600),'lane':(2,1.47,.028,4100),
       'works':(3,2.57,.032,4860),'nave':(4,5.37,.046,5410),
       'port':(5,2.114,.063,3020),'stage':(6,2.53,.027,7380),
       'roof':(7,4.07,.113,2710)
    }[space]
    rng=np.random.default_rng(910+seed)
    a=blank(rt+first)
    t=length(a)
    noise=rng.standard_normal(a.shape,dtype='f')
    wash=eq(noise,124,cut)*np.exp(-10.71*t/rt)[:,None]
    wash+=1.073*eq(noise,92,2180)*np.exp(-6.91*t/rt)[:,None]
    wash*=np.clip((t[:,None]-first)/(.014+.052*rt),0,1)**2
    wash/=np.sqrt((wash**2).sum(axis=0))
    for side in range(2):
        for i in range(12):
            n=round(rate*first*(1+.364*i+rng.uniform(0,.132)))
            a[n,side]=(-1)**(i+side)*(.51-.025*i)*rng.uniform(.46,1.29)
    a=eq(a,107,cut)
    a/=np.sqrt((a*a).sum(axis=0))
    return .56*a+.826*wash

def reflect(y,space):
    ir=response(space)
    x=(y*.69+y[:,::-1]*.31).astype('f')
    return signal.oaconvolve(x,ir,axes=0).astype('f')

def save(name,y,folder='audio'):
    path=base/folder/(name+'.wav')
    wavfile.write(str(path),rate,np.ascontiguousarray(y,dtype='f'))
    print(name,'rms, peak',level(y),flush=True)

def read(name):
    return wavfile.read(str(base/'audio'/(name+'.wav')))[1]
