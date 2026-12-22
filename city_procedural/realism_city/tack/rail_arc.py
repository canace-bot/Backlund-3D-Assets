"""Independent R1 test: integrate the six lead red wheels' 16 repeating spokes only.

Instead of trains(A,t,cam), call rail_arc.trains(A,t,cam) or pass the original
as the fourth argument. Feed shadow(t,cam) only to the shadow-map pass. Feed
mesh(t,exposure_ms=12.5,cam=cam) to the transparent pass. No auto-registration.
Use smooth 52+.9*alpha -> material 6, original sRGB, straight linear-light alpha.
Provide cam (or gate on cam.id == 3) on every draw; other shots share t.
"""
from functools import lru_cache
from math import tau,pi,sin,cos
import numpy as np
import bk_transit as tr
from coal import primitives,rgb

RADIUS=.841
SPEED=21.*tr.DIST
OMEGA=SPEED/RADIUS
SPOKES=16
PITCH=tau/SPOKES
WIDTH=.031
HALF_BAR=RADIUS-.115
SIDE=.784
RED='743728'
OFFSETS=np.asarray([(x,s*SIDE,RADIUS) for s in (-1.,1.) for x in (-2.31,-.51,1.29)])
EMPTY=np.empty((0,10),'f4')

def active(t,cam=None):
    # p03 follows the last coaches, not the lead. The boat overlaps source 8..16.
    if not (8.01<=t<10.51 or 16.<=t<24.):return False
    if cam is None:return True
    if getattr(cam,'id',None)!=3:return False
    return np.linalg.norm(np.asarray(cam.eye)-tr.train_pose(t)[0][0])<83.

@lru_cache(1)
def _split():
    original=tr.railwheel(RADIUS,2,True)
    opaque=tr.Part();opaque.raw.extend(original.raw)
    bars=[]
    for k,group in enumerate(original.parts):
        for row in group:
            if k==0 and row[-1]==6 and np.allclose(row[:3],0.,atol=1.e-7):
                sizes=np.linalg.norm(np.asarray(row[3:12]).reshape(3,3),axis=1)
                if not np.allclose(sizes,[2*WIDTH,2*WIDTH,2*HALF_BAR]):
                    raise ValueError('Red wheel section changed')
                bars.append(row)
            else:opaque.parts[k].append(row)
    if len(bars)*2!=SPOKES:raise ValueError('Red wheel count changed')
    return original,opaque,tuple(bars)

@lru_cache(4)
def _pose(t):
    points,axes=tr.train_pose(t)
    origin=points[0]+OFFSETS@axes[0].T
    # Exact phase and quarter-turn coupling from bk_transit.trains.
    phase=t*SPEED/RADIUS
    mat=np.stack((axes[0]@tr.yrot(phase+pi*.5),axes[0]@tr.yrot(phase)))
    return origin,mat

def _order(t,cam):
    if cam is not None:
        p,axes=tr.train_pose(t)
        ahead=float((np.asarray(cam.eye)-p[0])@axes[0][:,0])>=-.51
    elif t<10.51:
        head_x=(515.+21.*(t-16.))*tr.DIST-2.55*.18/tr.DIST
        ahead=382.91-.604*(t-8.01)>=head_x-.51
    else:return _order(t,tr.Cam(t))
    # Far bank first, then near bank; wheel order is independent of spoke phase.
    return (0,1,2,3,4,5) if ahead else (2,1,0,5,4,3)

class _Adapter:
    """Forward ALL non-target calls to the caller's saloon-aware assembly."""
    def __init__(self,assembly,t):
        self._a=assembly
        self._centres=_pose(float(t))[0]
        self._old,self._static,_=_split()
    def __getattr__(self,key):return getattr(self._a,key)
    def place(self,obj,P,R=tr.EYE):
        if obj is self._old and np.min(np.sum((self._centres-P)**2,axis=1))<1.e-10:
            obj=self._static
        return self._a.place(obj,P,R)

def trains(A,t,cam,source=None):
    """Exact pass-through except for ID=3, p02 and p04, train slot zero."""
    emit=tr.trains if source is None else source
    return emit(_Adapter(A,t) if active(t,cam) else A,t,cam)
train=trains

def _coverage(theta,half,width):
    # Intersection length of the centred shutter and repeating bar footprints.
    d=(theta+.5*PITCH)%PITCH-.5*PITCH
    half=np.minimum(half,.5*PITCH)
    if width<=1.e-10:return (np.abs(d)<=half).astype(float)
    a=0.
    for i in (-1.,0.,1.):
        c=d+i*PITCH
        a=a+np.maximum(0.,np.minimum(c+half,.5*width)-np.maximum(c-half,-.5*width))
    return np.clip(a/width,0.,1.)

@lru_cache(4)
def _panel(exposure_ms):
    width=OMEGA*exposure_ms*.001
    # No hub or rim material in this layer. The 3D originals occlude the tips.
    radii=np.r_[.143,WIDTH/sin(.5*PITCH),np.geomspace(.165,HALF_BAR,13)]
    h=np.minimum(np.arcsin(WIDTH/radii),.5*PITCH)[:,None]
    # Sample all four knots of the box-filtered profile in each pitch.
    # Extra uniform subdivisions bound the chord error on the largest ring.
    angles=np.broadcast_to(np.linspace(0.,.5*PITCH,9),(len(radii),9))
    knots=np.abs((h+width*np.array([-.5,.5])+.5*PITCH)%PITCH-.5*PITCH)
    a=np.sort(np.column_stack((angles,knots)),axis=1)
    a=.998*a+.002*np.linspace(0.,.5*PITCH,a.shape[1])
    a=np.hstack((-a[:,:0:-1],a))
    opacity=_coverage(a,h,width)
    theta=a[None]+PITCH*np.arange(SPOKES)[:,None,None]
    raw=np.zeros((*theta.shape,10),'f4')
    raw[...,0]=np.cos(theta)*radii[:,None]
    raw[...,1]=WIDTH
    raw[...,2]=np.sin(theta)*radii[:,None]
    raw[...,4]=1.
    raw[...,6:9]=rgb(RED)
    raw[...,9]=52.+.9*opacity
    a,b,c,d=raw[:,:-1,:-1],raw[:,:-1,1:],raw[:,1:,1:],raw[:,1:,:-1]
    triangles=np.stack((a,b,c,a,c,d),axis=-2).reshape(-1,3,10)
    return triangles[triangles[:,:,9].max(axis=1)>52.000001].reshape(-1,10)

@lru_cache(1)
def _casters():
    # Same central instant and box geometry as the original visible cast.
    cube=primitives()[0];q=[]
    for row in _split()[2]:
        a=np.asarray(row[3:12]).reshape(3,3)
        p=np.empty((len(cube),10),'f4')
        p[:,:3]=cube[:,:3]@a+row[:3]
        p[:,3:6]=tr.unit(cube[:,3:]@(a/(a*a).sum(axis=1)[:,None]))
        p[:,6:]=row[12:]
        q.append(p)
    return np.concatenate(q)

def _place(t,cam,part):
    origin,axes=_pose(float(t));n=len(part)
    out=np.empty((6,n,10),'f4')
    for idx,i in enumerate(_order(t,cam)):
        m=axes[i//3].T
        out[idx,:,:3]=part[:,:3]@m+origin[i]
        out[idx,:,3:6]=part[:,3:6]@m
        out[idx,:,6:]=part[:,6:]
    return out.reshape(-1,10)

def mesh(t,exposure_ms=12.5,cam=None):
    if not active(t,cam):return EMPTY
    if not 0.<exposure_ms<=15.45:raise ValueError('Stay within one driving-wheel pitch')
    return _place(t,cam,_panel(float(exposure_ms)))

def shadow(t,cam=None):
    return _place(t,cam,_casters()) if active(t,cam) else EMPTY

__all__=['trains','train','active','mesh','shadow']

