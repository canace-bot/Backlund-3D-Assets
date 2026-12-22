# 《雾都余烬》 | 159 seconds, no samples, no plugins. All timelines are seconds.
import os
for word in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[word]='1'
from pathlib import Path
import hashlib, json, subprocess, wave, time, math, sys
import numpy as np
from scipy import signal as sg, ndimage as ndi
from scipy.io import wavfile
P=Path(__file__).resolve().parent
SR=48000; LEN=159; N=SR*LEN
F=np.float32; pi=np.pi; tau=pi*2
rng=np.random.default_rng(0)
def seed(n):
    global rng
    rng=np.random.default_rng(6203212+n)
def U(a=0.,b=1.,n=None):
    return rng.uniform(a,b,n)
def white(n):
    return rng.standard_normal(n,dtype=F)
def noise(N,lo,hi,o=2):
    return unit(bp(white(N),lo,hi,o))
def T(d):
    return np.arange(max(2,round(d*SR)),dtype=F)/SR
def s(x,a,b):
    z=((x-a)/(b-a)).clip(0.,1.)
    return z*z*(3-2*z)
def ease(t,a=.005,b=.02):
    return s(t,0,a)*(1-s(t,t[-1]-b,t[-1]))
def env(t,*vals):
    return np.interp(t,vals[::2],vals[1::2]).astype(F)
def rms(x):
    return float(np.sqrt(np.mean(x*x,dtype=np.float64)))
def db(v):
    return float(20*np.log10(max(1e-10,v)))
def unit(x):
    return (x/max(1e-8,rms(x))).astype(F)
def bp(x,lo,hi,order=2):
    cut,b=([lo,hi],'bandpass') if lo and hi else ((lo,'highpass') if lo else (hi,'lowpass'))
    return sg.sosfilt(sg.butter(order,cut,fs=SR,btype=b,output='sos'),x,axis=0).astype(F)
def drift(t,rate):
    a=max(2,round(float(t[-1])*rate)+1)
    return np.interp(t,np.linspace(0,t[-1],a),white(a)).astype(F)
def sine(p):
    return np.sin(p).astype(F)
def phase(t,f):
    return (tau*f*t).astype(F) if np.isscalar(f) else ((tau/SR)*np.cumsum(f,dtype=np.float64)).astype(F)
def hz(m):
    return 440*2**((m-69)/12)
def stereo():
    return np.zeros((N,2),dtype=F)
def put(B,at,x,g=1,p=0):
    i=round(at*SR); l=max(0,-i); r=min(N-i,len(x))
    if l>=r:return
    u=x[l:r];target=B[i+l:i+r]
    if x.ndim==2:
        target+=u*g;return
    if not np.isscalar(p):p=p[l:r].clip(-1,1)
    if not np.isscalar(g):g=g[l:r]
    target[:,0]+=u*g*np.sqrt(1-p)
    target[:,1]+=u*g*np.sqrt(1+p)
def grain(D,d,lo,hi):
    n=len(D); r=round(d*SR)
    buf=noise(n+r,lo,hi)
    return buf[r:r+n]
def strike(B,at,d,p,g,f=190,ratios=(1,1.48,2.3,3.56),fall=.12,bite=.4,low=190,hi=6900,slip=.06):
    t=T(d); x=np.zeros_like(t)
    for i,k in enumerate(ratios):
        x+=sine(tau*f*k*(t+slip*.006*(1-np.exp(-t/.006)))+U(-.4,.4))*(1+k*.7)**(-.86)*np.exp(-t*(1+.18*i)/fall)
    x=1.12*x+bite*noise(len(t),low,hi)*np.exp(-t/min(.025,fall*.45))
    put(B,at,x*ease(t,.00045,min(.04,d*.2)),g,p)
def wash(B,at,d,p,q,lo,hi,g,crest=.55,rate=7):
    t=T(d);u=t/d
    e=(s(u,0,crest)*(1-s(u,crest,1)))**.8
    e*=np.clip(1+.115*drift(t,rate),.35,1.9)
    put(B,at,e*noise(len(t),lo,hi),g,p+(q-p)*s(u,.16,.89))
def grate(B,at,d,p,g,lo,hi,dens=50,dec=.006):
    t=T(d); n=len(t)
    on=np.zeros(n,dtype=F)
    ids=np.floor(U(0,n,max(2,int(d*dens)))).astype(int)
    on[ids]=U(.15,1,len(ids))
    raw=sg.lfilter([1.],[1.,-np.exp(-1./(dec*SR))],on).astype(F)
    x=noise(n,lo,hi)*raw
    put(B,at,x*ease(t,.002,min(.016,d*.25)),g,p)
def space(B,tail,amount,freq,pre=.019,echoes=(),sense=.5):
    # Early masonry reflections then stochastic absorption. Restore some dry left-right information.
    L=round(tail*SR);t=T(tail);m=B.mean(axis=1)
    for ch in range(2):
        source=m*(1-sense)+B[:,ch]*sense
        h=(bp(white(L),115,freq)*np.exp(-t*8/tail)*.77+bp(white(L),100,1750)*np.exp(-t*5.7/tail))*s(t,0,.026)
        h*=1./np.linalg.norm(h)
        for delay,gain in echoes:
            h[int(SR*(delay+U(0,.006)))]+=gain*U(.82,1.12)
        y=sg.oaconvolve(source,h)
        j=round((pre+.0025*ch)*SR)
        B[j:,ch]+=amount*y[:N-j]
    return B
def report(path):
    p=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(path),'-af','loudnorm=i=-15:tp=-2:lra=11:print_format=json','-f','null','-'],capture_output=True)
    r=p.stderr.decode('utf-8',errors='ignore')
    return {k:float(v) for k,v in json.loads(r[r.rfind('{'):r.rfind('}')+1]).items() if k in ['input_i','input_lra','input_tp']}
def wav(path,data):
    assert data.shape==(N,2) and abs(data).max()<1 and np.isfinite(data).all()
    with wave.open(str(path),'wb') as f:
        f.setparams((2,3,SR,N,'NONE','not compressed'))
        for a in range(0,N,288000):
            p=data[a:a+288000].astype(np.float64)*8388608.
            p+=U(0,1,p.shape)-U(0,1,p.shape)
            f.writeframesraw(np.ascontiguousarray(p.round(),dtype='<i4').view('u1').reshape(-1,4)[:,:3].tobytes())
def ff(*args):
    subprocess.run(['ffmpeg','-v','error','-y','-threads','1',*map(str,args)],check=True)
def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for part in iter(lambda:f.read(1048576),b''):h.update(part)
    return h.hexdigest()

