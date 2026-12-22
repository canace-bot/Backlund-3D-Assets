"""Shot 34 / private wheel exposure layer. No registration or scene writes.
Use coaches instead of bk_rig_stage.coaches, shadow only in the shadow pass and
mesh after opaque. The latter is straight alpha in linear light: M=51+.9*A.
Interpolate the packed M as a smooth varying. Use normal wood/metal shading.
"""
from functools import lru_cache
from math import tau
import numpy as np
import bk_rig_stage as rig
from coal import primitives,rgb

EMPTY=np.empty((0,10),'f4')
def _on(t):return 82.<=t<90.

@lru_cache(2)
def _pieces(radius):
    """Partition immutable instances by construction. Keep every hub
    cylinder, both felloes, all rim strips and all tyre surfaces."""
    wheel=rig._wheel(radius,2)
    static=rig.Part()
    static.raw.extend(wheel.raw)
    moving=[]
    n=14 if radius>.60 else 12
    counts=[0]*5
    for slot,items in enumerate(wheel.parts):
        for row in items:
            if (slot in (0,3)) or (slot==2 and np.hypot(row[0],row[2])>.25):
                moving.append((slot,row))
                counts[slot]+=1
            else:static.parts[slot].append(row)
    if counts!=[n//2,0,n*2,n,0]:raise ValueError(('Wheel ABI changed',counts))
    return static,moving

@lru_cache(2)
def _stock(radius):
    # Reuse the exact authored objects as shadow casters; no artificial opaque disc.
    _,moving=_pieces(radius)
    lib=primitives();raw=[]
    for slot,row in moving:
        v=lib[slot]
        a=np.asarray(row[3:12]).reshape(3,3)
        p=np.zeros((len(v),10),'f4')
        p[:,:3]=v[:,:3]@a+row[:3]
        p[:,3:6]=rig.unit(v[:,3:]@(a/(a*a).sum(axis=1)[:,None]))
        p[:,6:]=row[12:]
        raw.append(p)
    return np.concatenate(raw)

@lru_cache(3)
def _pose(t):
    P,R,v,s=rig.traffic_pose(t)
    arc,yaw,_=rig.wheel_paths(s)
    offsets=np.asarray(rig.WHEELS)
    pos=P[0]+offsets@R[0].T
    spin=R[0]@rig._yaws(yaw[0])@rig._spins(arc[0]/offsets[:,2])
    # Camera lies on the +Y side the whole time; for a rearward approach
    # draw front axle first in each pair. Never sort by current spoke phase.
    behind=rig.Cam(t).eye[0]<P[0,0]-.8745
    order=(2,0,3,1) if behind else (0,2,1,3)
    return pos,spin,float(v[0]),order

class _Split:
    def __init__(self,A,t):
        self.A=A;self.pos=_pose(t)[0]
        self.wheels={rig._wheel(r,2):r for x,r in rig.AXLES}
    def __getattr__(self,key):return getattr(self.A,key)
    def many(self,obj,P,R):
        radius=self.wheels.get(obj)
        # Hero is ID 0 and first in every nonempty sorted close-LOD batch
        # in which it appears. Verify the actual pivot too.
        if radius is not None and len(P) and np.min(((self.pos-P[0])**2).sum(axis=1))<1e-10:
            self.A.many(_pieces(radius)[0],P[:1],R[:1])
            if len(P)>1:self.A.many(obj,P[1:],R[1:])
        else:self.A.many(obj,P,R)

def coaches(A,t,cam):
    return rig.coaches(_Split(A,float(t)) if _on(t) else A,t,cam)

def _coverage(theta,half,pitch,width):
    """Exact box shutter convolution of a material interval on a periodic circle.
    Both neighboring spokes contribute at the pitch boundary; the result is a
    union in time, never additive blending of repeated translucent meshes."""
    d=(theta+.5*pitch)%pitch-.5*pitch
    if width<1e-9:return (np.abs(d)<=half).astype(float)
    a=np.zeros_like(d)
    for j in (-1.,0.,1.):
        c=d+j*pitch
        a+=np.maximum(0.,np.minimum(c+half,.5*width)-np.maximum(c-half,-.5*width))
    return np.clip(a/width,0.,1.)

def _panels(radius):
    length=radius-.078
    ferrule=.87*length;tip=.96*length
    wood=np.geomspace(.1175,ferrule,10)
    pin=radius-.075
    pins=pin+.012*np.sin(np.linspace(-np.pi/2,np.pi/2,11))
    # Lobes stop inside the existing rim. Pin heads alone project from its face.
    for rr,w,y,color in [(wood,.023,.022,'98673e'),
                          (np.linspace(ferrule,tip,4),.026,.024,'c09063'),
                          (np.linspace(tip,length,3),.023,.022,'98673e'),
                          (pins,0.,.052,'9e784f')]:
        h=np.arcsin(w/rr) if w else np.arccos(np.clip((rr*rr+pin*pin-.012**2)/(2*pin*rr),-1.,1.))
        yield rr,h,y,color

@lru_cache(8)
def _alpha(radius,seconds,speed):
    n=14 if radius>.6 else 12
    pitch=tau/n;width=seconds*speed/radius
    if not 0.<=width<=1.1*pitch:raise ValueError('Use the 0..25 ms test interval')
    # Angular boundaries include exact transitions plus regular samples.
    # Every sample is integrated before upload. One surface, no overdraw
    # where adjacent spokes contribute to the same exposure.
    parts=[]
    for rr,h,y,color in _panels(radius):
        d=np.broadcast_to(np.linspace(0.,pitch*.5,9),(len(rr),9))
        knots=np.abs((h[:,None]+np.array([-.5,.5])*width+.5*pitch)%pitch-.5*pitch)
        angles=np.sort(np.column_stack([d,knots]),axis=1)
        # Keep triangles well-defined when a knot lands on the regular grid.
        angles=angles*.998+np.linspace(0.,pitch*.5,angles.shape[1])*.002
        angles=np.hstack([-angles[:,:0:-1],angles])
        theta=angles[None]+np.arange(n)[:,None,None]*pitch
        alpha=_coverage(angles,h[:,None],pitch,width)
        data=np.zeros((*theta.shape,10),'f4')
        data[...,0]=rr[:,None]*np.cos(theta)
        data[...,1]=y
        data[...,2]=rr[:,None]*np.sin(theta)
        data[...,4]=1.
        data[...,6:9]=rgb(color)
        data[...,9]=51.+.9*alpha
        q=rig.quads
        a,b,c,d=data[:,:-1,:-1],data[:,:-1,1:],data[:,1:,1:],data[:,1:,:-1]
        p=np.stack((a,b,c,a,c,d),axis=-2).reshape(-1,3,10)
        parts.append(p[p[:,:,9].max(axis=1)>51.000001].reshape(-1,10))
    return np.concatenate(parts)

def _assemble(t,exposure_ms):
    if not _on(t):return EMPTY
    position,matrix,speed,order=_pose(float(t))
    layers=[]
    for i in order:
        radius=rig.WHEELS[i][2]
        shape=_stock(radius) if exposure_ms is None else _alpha(radius,float(exposure_ms)*.001,speed)
        z=shape.copy()
        z[:,:3]=shape[:,:3]@matrix[i].T+position[i]
        z[:,3:6]=shape[:,3:6]@matrix[i].T
        layers.append(z)
    return np.concatenate(layers)

def mesh(t,exposure_ms=25.):
    """Shot 34 only; painter order, far -Y then near +Y, one alpha surface each."""
    if not (0.<exposure_ms<=25.):raise ValueError('exposure_ms must be in (0,25]')
    return _assemble(t,exposure_ms)
def shadow(t):return _assemble(t,None)

__all__=['coaches','mesh','shadow']

