"""Static apartment clearance and sightline tests, not a player physics solver.
No street geometry outside boundaries included. A sweep of oriented-bounding
volumes and exact mesh faces, eye rays against shell and staged door assembly.
"""
from pathlib import Path
import json,importlib,sys
import numpy as np
F=Path(__file__).resolve().parent
m=importlib.import_module(sys.argv[1])
def prepare(data):
    inst,t=data
    cent=[];rot=[];radius=[]
    for i,a in enumerate(inst):
        mat=a[:,3:12].reshape(-1,3,3).astype('f8')
        length=np.linalg.norm(mat,axis=2)
        cent.extend(a[:,:3].astype('f8'))
        rot.extend(mat/np.maximum(1e-12,length)[:,:,None])
        radius.extend(length*np.array([[.5]*3,[1.]*3,[1.,1.,.5],[1.,1.,.5],[1.]*3])[i])
    C=np.array(cent);R=np.array(rot);W=np.array(radius)
    ext=np.einsum('bi,bij->bj',W,np.abs(R))
    raw=t[:,:3].astype('f8').reshape(-1,3,3)
    n=np.cross(raw[:,1,:]-raw[:,0,:],raw[:,2,:]-raw[:,0,:])
    n/=np.maximum(1e-14,np.linalg.norm(n,axis=1))[:,None]
    return C,R,W,C-ext,C+ext,raw,n,raw.min(axis=1),raw.max(axis=1)
def cast(data,from_,to_):
    C,R,W,lo,hi,A,N,t0,t1=data
    a=np.array(from_,dtype='f8');b=np.array(to_,dtype='f8');D=b-a
    l=np.minimum(a,b);h=np.maximum(a,b)
    mask=((lo<=h).all(axis=1)&(hi>=l).all(axis=1))
    O=np.einsum('ij,ikj->ik',a-C[mask],R[mask]);d=R[mask]@D
    t=(-O-W[mask])/np.where(abs(d)>1e-9,d,1e-12)
    q=(-O+W[mask])/np.where(abs(d)>1e-9,d,1e-12)
    start=np.minimum(t,q).max(axis=1);end=np.maximum(t,q).min(axis=1)
    start=start[(start>=0)&(start<=1)&(end>=start)]
    mask=(t0<=h).all(axis=1)&(t1>=l).all(axis=1)
    A=A[mask];N=N[mask]
    d=N@D
    X=np.sum((A[:,0]-a)*N,axis=1)/np.where(abs(d)>1e-9,d,1e-12)
    P=a+X[:,None]*D
    good=(X>=0)&(X<=1)
    for j in range(3):
        good&=(np.cross(A[:,j]-A[:,j-1],P-A[:,j-1])*N).sum(axis=1)>=-1e-11
    result=np.r_[start,X[good]]
    return None if not len(result) else round(float(result.min()),6)
static=prepare(m.structure())
def world(p):return m.WORLD+np.asarray(p)
def wet(p):
    return [round(float(x),5) for x in p]
def check_window():
    # Between the outer opening and the internal stair glazing, free of opaque backing.
    results=[]
    for x in (-.48,.48):
        for z in (3.654,4.451):
            a=world((x,5.832,z));b=world((x,11.067,z))
            results.append(dict(a=wet(a),b=wet(b),fraction=cast(static,a,b)))
    return results
def check_floor():
    segs=[];paths=m.walks();seen=set()
    for k,Q in paths.items():
        for a,b in zip(Q,Q[1:]):
            if (a,b) in seen:continue
            seen.add((a,b))
            P=np.linspace(a,b,1+int(np.ceil(np.linalg.norm(np.array(a)-b)/.084)))
            for q in P:
                if q[1]<398.666:continue
                x=cast(static,q+(0.,0.,.175),q-(0.,0.,.175))
                segs.append((2. if x is None else abs(x-.5)*.35,wet(q)))
    return dict(method='0.084m max tread samples, nearest upper support between +/- 0.175m from designed feet; inside private plot only.',samples=len(segs),
                largest_offset=max(segs),missing=[q for d,q in segs if d>1.])
def occlusion():
    out={}
    for origin,eye in [('landing',(.712,1.228,m.L+1.65)),('threshold',(1.883,1.203,m.L+1.65)),('papers',(2.496,2.73,m.L+1.65)),
                       ('supper',(4.308,2.698,m.L+1.65))]:
        rays={}
        for item,p in [('pan',(5.767,6.719,m.L+.991)),('paper',(1.744,2.59,m.L+.928)),('mug',(3.986,1.627,m.L+.845))]:
            a,b=world(eye),world(p)
            rays[item]=dict(static_fraction=cast(static,a,b),from_eye=wet(a),to=wet(b))
            if origin=='landing':
                m.set_arrival(0)
                rays[item]['door_samples']={str(t):cast(prepare(m._leaf(t)),a,b) for t in [0,.18,.45,.62,.74,.95,1.34]}
        out[origin]=rays
    m.set_arrival(None)
    return out
def motion():
    out={}
    # Moving cloth must deform at its unattached edge; the top rod must not drift.
    cloth=np.stack([m._cloth(t)[:,:3] for t in np.linspace(0,5,41)])
    out['curtain_peak_displacement_m']=float(np.linalg.norm(cloth[:,0:4*15*12*6]-cloth[:1,0:4*15*12*6],axis=2).max())
    out['cloth_pins_max_displacement_m']=float(np.abs(cloth[:,0]-cloth[0,0]).max())
    m.set_arrival(0)
    # A person waits 0.749m back from the hinge; passage begins after latch motion.
    close=999.
    for t in np.linspace(0,1.4,37):
        C,R,W,*_=prepare(m._leaf(t))
        p=world((.712,1.228,m.L))
        for h in (.395,.765,1.21,1.65,1.827):
            local=np.einsum('ij,ikj->ik',p+(0,0,h)-C,R)
            close=min(close,np.linalg.norm(np.maximum(0.,abs(local)-W),axis=1).min())
    m.set_arrival(None)
    out['wait_vs_door_obbs_min_m']=float(close)
    return out
if __name__=='__main__':
    report=dict(window_duct=check_window(),rays=occlusion(),textiles=motion(),support=check_floor())
    print(json.dumps(report,separators=(',',':')),flush=True)
    (F/('sight_'+sys.argv[2]+'.json')).write_text(json.dumps(report,indent=1))
