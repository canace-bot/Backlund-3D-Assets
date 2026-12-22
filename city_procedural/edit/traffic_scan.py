"""Swept camera safety relative to occupied vehicle envelopes in the 159 s re-cut."""
from ghost import *
import bk_transit as tr
def dist(p,lo,hi):return np.linalg.norm(np.maximum(np.maximum(p-hi,lo-p),0),axis=-1)
def rolling():
    c=[camera_at(f) for f in range(TOTAL)]
    eyes=np.array([q.eye for q in c]);t=[q.t for q in c]
    p,d,u,x=[np.asarray(r) for r in zip(*(tr.traffic(k) for k in t))]
    assert p.shape==(TOTAL,80,3) and np.isfinite(p).all()
    D=np.stack([d,d,np.ones_like(d)],axis=-1)
    g=dist((eyes[:,None]-p)*D,[-2.8,-1.12,-.01],[4.2,1.12,3.13])
    ferr=[];rays=[]
    for k,eye in zip(t,eyes):
        q,r=tr.train_pose(k)
        rays.append(min(dist((eye-pt)@rot,[-K,-1.56,-.02],[5.52,1.56,4.69]) for pt,rot,K in zip(q,r,[285,63,63])))
        b,M,s,z=tr.voyage(k);ferr.append(dist((eye-b)@M,[-18,-5.,-2.],[21.1,5.,12.91]))
    a=dict()
    for n,arr in [('cabs',g.min(axis=1)),('rail',np.array(rays)),('packet',np.array(ferr))]:
        a[n]=dict(nearest_m=round(float(arr.min()),4),nearest_t=round(np.argmin(arr)/24,4),within_25_cm=int(np.sum(arr<.25)))
    (OUT/'vehicles.json').write_text(json.dumps(a,indent=2))
    print(a)
if __name__=='__main__':rolling()

