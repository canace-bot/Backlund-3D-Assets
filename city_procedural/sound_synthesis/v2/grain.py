"""A small offline Foley workshop. Units: metres, seconds, full-scale float."""
from pathlib import Path
from math import sqrt,pi,tau
from dataclasses import dataclass
import io, json, hashlib, wave
import numpy as np
import scipy.signal as sg
FS=48000
def size(s):return round(s*FS)
def T(s):return np.arange(size(s),dtype=np.float64)/FS
def smooth(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
def edge(t,a,b):return smooth(t/a)*smooth((t[-1]-t)/b)
def rms(y):return np.sqrt(np.mean(y*y)+1.e-24)
def db(y):return float(20*np.log10(max(1e-12,y)))
def tp(y):return np.max(np.abs(sg.resample_poly(y,4,1,axis=0)))
def filt(y,lo,hi,n=2):return sg.sosfilt(sg.butter(n,[lo,hi],btype='bandpass',fs=FS,output='sos'),y,axis=0)
def wav(path,y):
    assert len(y.shape)==2 and y.shape[1]==2 and np.all(np.isfinite(y)) and abs(y).max()<.99998
    # 24-bit quantization. Inactive handles stay perfectly black.
    raw=np.rint(y*2**23).astype('<i4',order='C').view(np.uint8).reshape(-1,4)[:,:3].tobytes()
    with wave.open(str(path),'wb') as w:
        w.setparams((2,3,FS,len(y),'NONE','not compressed'));w.writeframes(raw)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def window(v):return v/(1e-7+np.max(np.abs(v)))
def add(x,n,v):
    if n<0:v=v[-n:];n=0
    L=min(len(x)-n,len(v))
    if L>0:x[n:n+L]+=v[:L]
# Body modes: (frequency Hz, relative level, seconds to decay by e^-1).
bodies={
 'boards':[(81,1.0,.088),(127,.76,.079),(201,.84,.061),(266,.44,.073),(357,.58,.045),(506,.31,.046),(794,.21,.023),(1260,.14,.018)],
 'tray':[(208,.7,.041),(364,1.,.065),(493,.47,.055),(759,.69,.052),(992,.31,.036),(1496,.17,.031),(2417,.13,.021)],
 'iron':[(284,.87,.059),(521,.77,.11),(778,.65,.106),(1152,1.,.071),(1767,.46,.069),(2408,.36,.035),(3452,.16,.034)],
 'brass':[(481,.81,.065),(808,.51,.099),(1627,.86,.106),(2714,.81,.097),(4371,.45,.043),(6940,.19,.027)],
 'kettle':[(296,.81,.086),(551,.67,.033),(619,.75,.102),(868,.78,.12),(1341,.62,.057),(1662,.64,.084),(2532,.37,.071),(3695,.19,.018)],
 'ceramic':[(762,.4,.041),(1378,1.,.137),(1392,.15,.10),(2023,.73,.084),(3172,.65,.044),(4239,.37,.038),(5497,.18,.026)],
 'call':[(645,.30,.22),(1027,.99,.53),(1033,.23,.39),(1811,.54,.32),(2780,.5,.28),(3587,.34,.17),(5011,.23,.10),(6272,.20,.056)],
}
# Separate early returns and late diffuse field. No captured impulses.
# RT60 (s), late HF limit, relative energy gain, early reflection times in ms
spaces={
 'roof':(1.27,6430,.53,[13.2,18.4,26.1,42.6,51.2,72.1]),
 'room':(.38,3450,.32,[4.2,7.6,10.5,12.1,17.7,23.8]),
 'alley':(.78,5400,.45,[7.5,15.7,19.4,35.6,47.,72.4]),
 'court':(.93,4950,.47,[12.,18.4,32.7,41.2,53.6,86.2]),
 'river':(.60,3160,.20,[13.4,25.5,57.1,96.3,154.5]),
 'shed':(.72,3820,.37,[6.1,20.9,26.1,48.2,61.,80.7]),
 'stone':(1.04,4060,.49,[10.4,21.6,25.8,51.3,67.2,77.9]),
}
@dataclass
class Slip:
    name:str;zone:str;space:str;seconds:float;frame:int;hit:str;position:tuple;peak:float;note:str
class Desk:
    def __init__(self,slip):
        self.s=slip
        self.t=T(slip.seconds);self.direct=np.zeros((len(self.t),2))
        self.r=np.random.default_rng(int(hashlib.sha256((slip.name+' saltwater 5').encode()).hexdigest()[:8],16))
        self.U=self.r.uniform
    def band(self,t,lo,hi,n=2):
        y=filt(self.r.standard_normal(len(t)),lo,hi,n)
        return y/rms(y)
    def wob(self,t,hz=42,low=.7,high=1.1):
        k=max(2,round(t[-1]*hz)+1)
        return np.interp(t,np.linspace(0,t[-1],k),self.U(low,high,k))
    def place(self,at,y,pan,amp=1.):
        p=np.clip(pan,-.91,.91)
        n=size(at)
        for i,v in enumerate((-1.,1.)):
            # Short interaural delay plus smooth level & shadow; no polarity tricks.
            d=round(max(0.,-v*p)*.000226*FS)
            z=y if d==0 else sg.sosfilt(sg.butter(1,11500-7800*abs(p),fs=FS,output='sos'),y)
            add(self.direct[:,i],n+d,z*(amp*sqrt((1+v*p)*.5)))
    def air(self,at,d,pan,a,lo,hi,attack=.02,rel=.1,rate=14.):
        t=T(d);self.place(at,self.band(t,lo,hi)*edge(t,attack,rel)*self.wob(t,rate,.28,1.13),pan,a)
    def hit(self,at,body,a,p=.0,scale=1.,dec=1.,hard=.52):
        modes=bodies[body]
        t=T(7.75*dec*max(b[2] for b in modes)+.009)
        y=np.zeros_like(t)
        for f,w,d in modes:
            A=(.2+.8*hard)**(f/3720.)
            ph=self.U(-.67,.67)
            y+=np.sin(tau*f*scale*self.U(.9993,1.0007)*t+ph)*w*self.U(.73,1.15)*np.exp(-t/(d*dec))*A
        y=window(y);y*=edge(t,.00014+.00166*(1-hard)**1.65,.007)
        rush=.007+.008*(1-hard)
        y+=self.band(t,105,1320+10260*hard)*np.exp(-t/rush)*(.103+.134*hard)*smooth(t/.00019)
        if body!='call':
            # A physical collision isn't a clean mallet sample. Give it a second
            # dispersive contact point and unpitched grain under the modes.
            tint,cavity,light,roll={
                'boards':(.39,102,831,.68),'tray':(.48,252,1262,.74),
                'iron':(.59,490,2342,.89),'kettle':(.51,348,2085,.73),
                'brass':(.58,930,4380,.65),'ceramic':(.72,944,5070,.71)}[body]
            y*=tint*np.exp(-t*(1.-roll)/(.058*dec))
            low=self.band(t,cavity*.76*scale,light*scale)
            high=self.band(t,light*.71*scale,min(14670,light*(2+hard)*scale))
            fall=(.017+.014*(1-hard))*dec**.62
            y+=((low*.246+high*.19*hard)*np.exp(-t/fall)
                +high*.19*np.exp(-t/(fall*.19)))*smooth(t/.00037)
            y+=low*.143*np.exp(-np.abs(t-.0056)/(.0032*dec**.33))*smooth(t/.00028)
        self.place(at,y,p,a)
    def beads(self,at,d,p,a,count,f0=1275,span=2.5,spread=.12):
        # Minute entrained bubbles. Drainage rises in pitch; no trigger grid.
        for i in range(count):
            u=self.U()**1.38;f=f0*span**self.U(-1,1)*(1+.29*u)
            f=np.clip(f,135.,7600)
            dt=self.U(.005,.011)*(920/f)**.62
            t=T(6*dt)
            glide=self.U(.04,.24)
            y=np.sin(tau*f*(t+glide*t*t/(4*dt)))*np.exp(-t/dt)*smooth(t/.00043)
            y+=self.band(t,430,8800)*.294*np.exp(-t/.0038)*smooth(t/.00019)
            self.place(at+u*d,y,p+self.U(-spread,spread),a*self.U(.15,1.)*(1-.64*u))
    def friction(self,at,d,p,a,f,lo,hi,warp=.16):
        # Stick–slip excites rough fibres and dry rot; microperiods wander.
        t=T(d);slide=np.sin(pi*t/d)**.63
        speed=f*(.45+.65*slide)*self.wob(t,16,1-warp,1+warp)
        pulse=np.mod(np.cumsum(speed)/FS,1.)
        y=np.exp(-pulse*8.4)+.095
        y*=slide*self.wob(t,57,.16,1.36)
        g=self.band(t,lo,hi)
        self.place(at,filt(y*(g+.47),lo,hi)*edge(t,.007,.012),p,a)
    def rub(self,at,d,p,a,f):
        t=T(d);env=np.sin(pi*t/d)**.57
        x=self.wob(t,67,.88,1.125)*self.wob(t,206,.903,1.083)
        ph=np.cumsum(x*(f*(.93+.12*env)+f*.041*np.sin(tau*9*t)))*tau/FS
        y=np.sin(ph)+.46*np.sin(ph*2.26)+.24*np.sin(ph*3.14)+.19*np.sin(ph*5.16)
        y*=self.wob(t,49,.09,1.13)*env
        pulse=self.wob(t,26,-.462,1.1).clip(0,1)
        r=self.band(t,f*.89,f*1.63)*.53+self.band(t,f*2.06,f*3.26)*.29
        self.place(at,(.51*y+r*env)*pulse,p,a)
        self.friction(at,d,p,a*1.64,self.U(35,57),231,2950,.42)
        for u in self.U(.01,d-.022,int(d*39)):
            self.air(at+u,.019,p,a*self.U(.263,.477),116,1831,.001,.017,105)
    def cloth(self,at,d,p,a,wet=False):
        t=T(d);h=self.wob(t,15,.34,1.07)*self.wob(t,62,.51,1.28)
        y=self.band(t,198,1110)*.62+self.band(t,1300,3550)*(.49 if wet else .92)
        y+=self.band(t,4830,10300)*(.13 if wet else .365)
        self.place(at,y*h*edge(t,d*.39,d*.51),p,a)
    def finish(self):
        s=self.s;r=self.r
        dry=filt(self.direct,37,17320,2);wet=np.zeros_like(dry)
        rt,hi,level,early=spaces[s.space]
        t=T(rt*1.13)
        for c in [0,1]:
            y=(dry[:,c]*.16+dry[:,1-c]*.84)
            ir=np.zeros_like(t)
            for k,m in enumerate(early):
                n=size(m*.001+self.U(-.00086,.00086))
                ir[n]=self.U(.71,1.)*(.79**k)*(1 if (k+c)%3 else -.64)
            ir=filt(ir,123,hi*1.26)
            field=filt(r.standard_normal(len(t)),102,hi)*np.exp(-t*6.91/rt)*smooth((t-early[2]*.001)/.022)
            field+=filt(r.standard_normal(len(t)),149,1392)*np.exp(-t*5.84/rt)*smooth((t-early[2]*.001)/.035)*.9
            ir=ir/np.linalg.norm(ir)+field/np.linalg.norm(field)*.94
            wet[:,c]=sg.fftconvolve(y,ir)[:len(y)]
        wet*=level*rms(dry)/rms(wet)
        fade=edge(self.t,.012,.112)[:,None];dry*=fade;wet*=fade
        k=10**(s.peak/20)/tp(dry+wet)
        return dry*k,wet*k
