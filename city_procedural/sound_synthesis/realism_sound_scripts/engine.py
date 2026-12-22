"""雾都余烬 · 194 s editorial audition only. All audio sources synthesized by this engine.
Clip clocks are external seconds. No resampling or stretching previous material.
"""
from __future__ import annotations
import os
for name in ('MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[name]='1'
import argparse,sys,json,subprocess,math,wave,time,zlib,ctypes,hashlib
from pathlib import Path
if os.name=='nt':
    # Lower the priority of this worker only. No GPU access.
    k=ctypes.windll.kernel32;k.SetPriorityClass(k.GetCurrentProcess(),0x4000)
import numpy as np
import scipy.signal as sg
from scipy import ndimage
from scipy.io import wavfile
P=Path(__file__).resolve().parent; S=48000; F=24; N=S*194; pi=math.pi; tau=2*pi
TAGS=['Environment','Foley','Music','SFX']
CUES=[]
placeholders={"ship":14.875,"engine":21.,"platform":24.25,"steam1":25.6,"steam2":27.63,
    "tradebell":45.90,"wood":47.20,"eaves":61.55,"stair":64.2,"tea":68.1,"latch":70.18,"open":71.514,
    "stove":72.6,"papers":75.90,"lock":83.2,"puddle":87.2,"wash":92.7,"laundry":96.9,
    "gasoff":115.65,"wing":116.50,"arch":122.2,"openair":125.,"strain":128.22,"traverse":133.338,"clerk":134.5,"return":138.50,
    "turn":139.45,"contact":142.65,"crest":146.10,"shed":147.17,"stop":150.96,"horse":152.0,"bell":172.25,"bell_return":177.4}
if not (P/'anchors.json').exists():(P/'anchors.json').write_text(json.dumps(placeholders,indent=2))
A=json.loads((P/'anchors.json').read_text(encoding='utf-8-sig'))
def ts(d):return np.arange(max(2,round(d*S)),dtype='f')/S
def hz(m):return 440.*2**((m-69.)/12.)
def db(x):return 20*math.log10(max(1e-9,float(x)))
def rms(x):return math.sqrt(np.mean(x*x,dtype=np.float64)+1e-18)
def rng(tag):return np.random.default_rng(zlib.crc32(tag.encode('utf8')))
def smooth(t,a,b):
    v=np.clip((t-a)/(b-a),0,1);return v*v*(3-2*v)
def taper(t,a=.001,b=.022):return smooth(t,0,a)*(1-smooth(t,t[-1]-b,t[-1]))
def levels(t,*points):return np.interp(t,points[::2],points[1::2]).astype('f')
def filt(x,lo,hi,k=2):
    cut,mode=([lo,hi],'bandpass') if lo and hi else ((lo,'highpass')if lo else (hi,'lowpass'))
    return sg.sosfilt(sg.butter(k,cut,btype=mode,fs=S,output='sos'),x,axis=0).astype('f')
def norm(x):return x/max(1.e-9,rms(x))
def drift(r,t,rate):
    m=max(2,math.ceil(t[-1]*rate)+1)
    return np.interp(t,np.linspace(0,t[-1],m),r.normal(size=m)).astype('f')
def noise(r,t,lo,hi):
    return norm(filt(r.standard_normal(len(t),dtype='f'),lo,hi))
def phase(h):return np.cumsum(h,dtype=np.float64)*(tau/S)
def osc(t,h):return np.sin(phase(h) if np.ndim(h) else tau*h*t).astype('f')
def modes(t,h,ratios=(1,1.562,2.71,3.89,6.74),g=(1,.59,.34,.18,.09),fall=.16):
    out=np.zeros_like(t)
    for j,(k,w) in enumerate(zip(ratios,g)):
        if k*h>17800:continue
        d=fall[j] if np.ndim(fall) else fall/(1.+.29*j)
        out+=w*np.exp(-t/d)*np.sin(h*k*t*tau+.362*j)
    return out
def w24(path,x):
    assert np.isfinite(x).all() and x.ndim==2 and x.shape[1]==2
    pk=np.max(np.abs(x));assert pk<.999999,(path,pk)
    g=rng(path.name)
    with wave.open(str(path),'wb') as w:
        w.setparams((2,3,S,len(x),'NONE','not compressed'))
        for start in range(0,len(x),S*3):
            y=x[start:start+S*3].astype('d')*8388607.
            y+=g.random(y.shape)-g.random(y.shape)
            w.writeframesraw(np.rint(y).astype('<i4',order='C').view('u1').reshape(-1,4)[:,:3].tobytes())
def read(path):
    sr,x=wavfile.read(path)
    assert sr==S
    return x.astype('f')/(2147483648. if x.dtype==np.int32 else 1)
def ff(*args):
    return subprocess.run(['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1','-y',*map(str,args)],check=True)
def metrics(path):
    p=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-nostats','-threads','1','-filter_threads','1','-i',str(path),'-af','loudnorm=I=-16:TP=-2:LRA=12:print_format=json','-f','null','-'],capture_output=True,check=True)
    txt=p.stderr.decode('utf-8','replace');v=json.loads(txt[txt.rfind('{'):txt.rfind('}')+1])
    return {k:float(v[k]) for k in ('input_i','input_tp','input_lra')}
# pre-delay; three arrival gaps; RT60; air absorption; room/dry ratio.
ROOM={
    'river':(.054,[.022,.106,.179],1.12,3100,.12),
    'quay':(.027,[.036,.064,.131],1.25,4850,.19),
    'under':(.010,[.017,.046,.081],1.29,4830,.55),
    'hall':(.019,[.009,.021,.052],1.42,7310,.31),
    'kitchen':(.007,[.009,.018,.039],.71,5270,.23),
    'study':(.009,[.007,.018,.032],.59,3890,.19),
    'narrow':(.0048,[.0068,.011,.017],.37,3180,.24),
    'yard':(.016,[.027,.036,.066],.93,3570,.29),
    'street':(.022,[.019,.037,.071],1.45,4830,.245),
    'shed':(.014,[.018,.043,.066],1.87,3810,.48),
    'station':(.022,[.032,.054,.083],2.37,4880,.37),
    'nave':(.069,[.058,.141,.228],6.05,5030,.65),
    'bronze':(.082,[.063,.129,.261],4.09,4150,.57),
    'air':(.081,[.073,.146,.236],2.23,2610,.15),
    'stage':(.041,[.013,.035,.079],2.52,6440,.39)}
class Clip:
    def __init__(self,name,bus,lo,hi,room=None,pad=.65,tail=None):
        self.name=name;self.bus=bus;self.room=room;self.lo=lo;self.hi=hi
        self.start=round((lo-pad)*S);self.at=self.start/S
        release=tail if tail else (ROOM[room][2]+.84 if room else 1.01)
        self.audio=np.zeros((round((hi+release)*S)-self.start,2),'f')
        self.r=rng(name);self.u=self.r.uniform;self.events=[]
    def add(self,at,x,g=1,p=0,label=None):
        i=round(at*S)-self.start;j=max(0,-i);k=min(len(x),len(self.audio)-i)
        assert k>j,(self.name,at)
        if label:self.events.append(dict(name=label,seconds=round(at,6),frame=round(at*F),sample=round(at*S)))
        dest=self.audio[i+j:i+k+j] if not j else self.audio[i+j:i+k]
        if np.ndim(g):g=g[j:k]
        if np.ndim(p):p=np.clip(p[j:k],-.98,.98)
        y=x[j:k]*g
        if y.ndim>1:dest+=y
        else:
            dest[:,0]+=np.sqrt(.5-.5*p)*y;dest[:,1]+=np.sqrt(.5+.5*p)*y
    def cloud(self,at,d,lo,hi,g,p0,p1,attack,release,curve=None,grain=.13,spread=.34):
        t=ts(d);u=t/d
        v=taper(t,attack,release)*(.95+grain*drift(self.r,t,5.31)+.41*grain*drift(self.r,t,19))
        if curve:v*=levels(u,*curve)
        self.add(at,noise(self.r,t,lo,hi)*v,g,p0+(p1-p0)*smooth(u,.18,.89))
        if spread:
            for side in (-1,1):self.add(at,noise(self.r,t,lo,hi)*v,g*spread,side*.87)
    def hit(self,a,h,g,p,fall=.084,kind='wood',label=None):
        t=ts(min(5.,max(.17,fall*5.)))
        table={'wood':((1,1.76,2.38,3.62,5.78),(1,.45,.39,.18,.11),254,2430,.352,.021),
               'steel':((1,1.015,2.731,4.019,5.632,7.413),(1,.37,.37,.26,.16,.1),1194,9650,.251,.008),
               'stone':((1,1.47,1.913,2.65,4.209),(1,.56,.33,.19,.18),132,1740,.501,.015),
               'cup':((1,1.011,2.481,3.983,5.974),(1,.63,.38,.14,.074),1700,11700,.22,.0092),
               'thin':((1,1.0043,1.814,2.633,3.017,4.729),(1,.38,.36,.19,.21,.1),1190,9480,.15,.006)}
        ratios,w,lo,hi,bite,atk=table[kind]
        body=modes(t,h,ratios,w,fall)
        # hammer/rebound and local modes of the mount, different on each touch
        grit=noise(self.r,t,lo,hi)
        near=noise(self.r,t,max(h*.68,41.),min(h*2.79,8900))
        rebound=self.u(.0027,.012)
        mount=np.exp(-t/(fall*self.u(.51,.97)))
        x=np.maximum(t-rebound,0)
        y=body*.86+bite*grit*np.exp(-t/atk)+(.21 if kind in ('stone','wood') else .094)*mount*near
        y+=self.u(.14,.29)*np.sin(tau*h*self.u(1.31,1.93)*x)*mount
        if kind=='steel':y+=.157*mount*np.sin(tau*h*3.319*x)
        self.add(a,y*taper(t,.00081,min(.097,t[-1]*.21)),g,p,label)
    def rub(self,a,d,g,p,lo,hi,density=126,decay=.008,p2=None,label=None):
        t=ts(d);impulse=np.zeros(len(t),'f');n=max(2,round(d*density));ix=self.r.integers(0,len(t),n)
        impulse[ix]=self.u(.1,1.,n)
        gain=sg.lfilter([1],[1,-np.exp(-1./(S*decay))],impulse).astype('f')
        y=norm(noise(self.r,t,lo,hi)*(.19+.76*gain))*taper(t,min(.059,d*.27),min(.089,.27*d))
        self.add(a,y,g,p if p2 is None else p+(p2-p)*smooth(t,0,d),label)
    def roomize(self,name,source):
        # Deterministic early reflections, followed by frequency-dependent absorption.
        pre,gaps,tail,roll,power=ROOM[name];t=ts(tail+.03);out=np.zeros_like(source)
        for ch in range(2):
            r=rng('chamber/'+name+str(ch))
            w=noise(r,t,75,544)*np.exp(-t*6.908/tail)*.48+noise(r,t,544,roll)*np.exp(-t*10.36/tail)
            w*=smooth(t,pre,pre+.081);w/=max(1.e-7,np.linalg.norm(w))
            for k,d in enumerate(gaps):w[round(S*(pre+d+r.uniform(-.0015,.0023)))]+=[.82,.61,-.49][k]
            wet=sg.oaconvolve(.71*source[:,ch]+.29*source[:,1-ch],w)
            out[:,ch]=filt(wet[:len(source)],61,roll)
        return out*(power*rms(source)/max(1e-8,rms(out)))
    def save(self,sends=None):
        x=self.audio; t=ts(len(x)/S)+self.at
        if sends:
            x=x.copy()
            for name,curve in sends:x+=self.roomize(name,self.audio*levels(t,*curve)[:,None])
        elif self.room:x=x+self.roomize(self.room,x)
        x=filt(x,27,16900,2)
        x*=taper(t-self.at,.009,.082)[:,None]
        pk=np.max(np.abs(x));scale=min(1,.873/max(pk,.0001))
        w24(P/'handles'/(self.name+'.wav'),x*scale)
        entry=dict(clip=self.name,bus=TAGS[self.bus],start_sample=self.start,first=self.lo,last=self.hi,frames=len(x),gain=round(1./scale,8),room=self.room,
                  sends=sends,events=self.events)
        (P/'handles'/(self.name+'.json')).write_text(json.dumps(entry,indent=2,ensure_ascii=False),encoding='utf8')
        print('source',self.name,round(db(rms(x)),1),round(db(pk),1),len(self.events),flush=True)

