"""Exact time cues for latch and the first view into the apartment. Stills only."""
from pathlib import Path
import sys,os,importlib
F=Path(__file__).resolve().parent;sys.path.insert(0,str(F.parent))
os.environ['BK_SHARED_PREVIEW']='1'
from cinema import *
m=importlib.import_module(sys.argv[1]);t0=27.3;m.set_arrival(t0)
def lookout(x,y,h,p,d,fl=.886):return walk(m.X+x,m.Y+y,h,m.WORLD+V(p),t=t0+d,fl=fl,id=4)
def stance(t):
    return lookout(.712,1.228,m.L,(1.529,1.307,m.L+1.317),t,.749)
poses=[(f'+{t:.2f}',stance(t)) for t in [0.,.24,.51,.74,1.01,1.34]]
poses.extend([
 ('Across the strip',lookout(1.883,1.203,m.L,(4.438,3.627,m.L+1.082),2.65,.776)),
 ('From the papers',lookout(2.496,2.73,m.L,(5.424,5.926,m.L+1.084),3.24,.841)),
 ('External return',lookout(-.531,15.266,.046,(0.,11.356,4.337),0.,.829)),
 ('Inner borrowed light',lookout(-.603,4.318,m.G+8*m.H,(.076,5.69,3.897),0.,.814))])
proof('lock',poses,n=880,folder=F,cols=2,modules=[m.__name__,'bk_minsk_r','minsk_rest','bk_arch','bk_sodela'])
m.set_arrival(None)
