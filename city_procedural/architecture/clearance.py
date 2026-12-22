"""Collision audit of the authored precincts against all editorial camera poses."""
from bk_arch import *
from camera import Cam
import json
s=Shapes();fixed(s)
T=mesh().reshape(-1,3,10)[:,:,:3]
A=[np.asarray(a) for a in s.freeze() if len(a)]
# Bounding boxes of the true primitive surfaces. Oriented boxes conservatively enclose tubes and spheres.
P=np.concatenate(A);axis=P[:,3:12].reshape(-1,3,3);half=np.linalg.norm(axis,axis=2)
for a in s.freeze()[1:]:
    pass
half[:len(A[0])]*=.5
half[len(A[0]):,2]*=.5
half[-len(A[-1]):,2]*=2
basis=axis/np.linalg.norm(axis,axis=2)[:,:,None]
cent=P[:,:3]
ext=np.einsum('ijk,ij->ik',np.abs(basis),half)
def dot(x,y):return np.einsum('ij,ij->i',x,y)
def trilow(tris,eye):
    a,b,c=tris[:,0],tris[:,1],tris[:,2]
    N=np.cross(b-a,c-a);N/=np.maximum(np.linalg.norm(N,axis=1),1.e-14)[:,None]
    sd=dot(eye-a,N)
    inside=np.ones(len(a),bool);low=1e6
    for x,y in ((a,b),(b,c),(c,a)):
        v=y-x;w=eye-x
        inside &= (dot(np.cross(v,w),N)>=0)
        h=np.clip(dot(v,w)/np.maximum(1.e-18,dot(v,v)),0,1)
        low=min(low,np.linalg.norm(w-v*h[:,None],axis=1).min(initial=1e6))
    return min(low,np.abs(sd[inside]).min(initial=1e6))
def rectlow(mask,eye):
    q=np.einsum('ij,ikj->ik',eye-cent[mask],basis[mask])
    gap=np.maximum(0.,np.abs(q)-half[mask])
    return np.linalg.norm(gap,axis=1).min(initial=1e6)
cameras=[Cam(i/24.) for i in range(2880)]
tri0=T.min(axis=1);tri1=T.max(axis=1)
result={}
for shot in range(1,17):
    # Reject whole regions with no view within 18 m. Sample time-invariant surfaces only.
    cams=[c for c in cameras if c.id==shot];eyes=np.array([c.eye for c in cams])
    lo=eyes.min(axis=0)-18;hi=eyes.max(axis=0)+18
    bmask=np.all((cent+ext>lo)&(cent-ext<hi),axis=1)
    tmask=np.all((tri1>lo)&(tri0<hi),axis=1);inds=np.flatnonzero(tmask)
    a0=tri0[tmask];a1=tri1[tmask];tri=T[tmask]
    closest=18.;time=None
    for c in cams:
        eye=c.eye
        if bmask.any():d=rectlow(bmask,eye)
        else:d=1e6
        if tmask.any():
            tm=np.all((a0<eye+closest)&(a1>eye-closest),axis=1)
            if tm.any():d=min(d,trilow(tri[tm],eye))
        if d<closest:closest=d;time=c.t
    result[shot]=(float(closest),time);print(shot,closest,time,flush=True)
json.dump(result,open('clearance.json','w'),indent=2)
