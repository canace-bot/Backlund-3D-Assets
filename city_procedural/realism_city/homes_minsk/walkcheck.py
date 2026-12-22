"""Minsk Street stationary clearance survey: all meshes and oriented solid bounds.
Use one sample every <=5cm. Vertical rays directly measure step headroom.
This tests the residential package and its own routes, not pedestrians or traffic.
"""
from pathlib import Path
import sys,importlib,json
mod=importlib.import_module(sys.argv[1])
from coal import np
F=Path(__file__).resolve().parent
s,T=mod.make();raw=T[:,:3].astype(float).reshape((-1,3,3))
a0=raw[:,0];e1=raw[:,1]-a0;e2=raw[:,2]-a0;normal=np.cross(e1,e2);normal/=np.linalg.norm(normal,axis=-1)[:,None]
lo=raw.min(axis=1);hi=raw.max(axis=1)
C=[];R=[];W=[]
for i,g in enumerate(s):
    A=g[:,3:12].reshape((-1,3,3));ln=np.linalg.norm(A,axis=-1)
    C.extend(g[:,:3]);R.extend(A/np.maximum(ln,1e-10)[:,:,None])
    W.extend(ln*np.array([[.5]*3,[1.]*3,[1.,1.,.5],[1.,1.,.5],[1.]*3])[i])
C=np.array(C);R=np.array(R);W=np.array(W)
ext=np.einsum('bi,bij->bj',W,np.abs(R))
def dist(P,T):
    a,b,c=T[:,0],T[:,1],T[:,2]
    n=np.cross(b-a,c-a);n/=np.linalg.norm(n,axis=-1)[:,None]
    zdist=np.einsum('ntd,td->nt',P[:,None,:]-a,n)
    inside=np.ones_like(zdist,dtype=bool);edge=np.full_like(zdist,1e6)
    for v,w in ((a,b),(b,c),(c,a)):
        V=P[:,None,:]-v;U=w-v
        lam=np.einsum('ntd,td->nt',V,U)/np.sum(U*U,axis=1)
        d=np.linalg.norm(V-U*np.clip(lam,0,1)[:,:,None],axis=-1)
        edge=np.minimum(edge,d)
        inside&=np.einsum('ntd,td->nt',V,np.cross(n,U))>=-1e-11
    return np.where(inside,abs(zdist),edge)
def ceiling(P):
    W0=(C-ext)[:,0:2];W1=(C+ext)[:,0:2];best=(999.,None,None)
    for p in P:
        if p[1]<406.25:continue
        mask=(W0<=p[:2]).all(axis=1)&(W1>=p[:2]).all(axis=1)
        O=np.einsum('bi,bji->bj',p-C[mask],R[mask]);D=R[mask,:,2]
        a=(-O-W[mask])/np.where(abs(D)>1e-10,D,1e-12)
        b=(-O+W[mask])/np.where(abs(D)>1e-10,D,1e-12)
        L=np.minimum(a,b).max(axis=-1);H=np.maximum(a,b).min(axis=-1)
        vals=np.where((L<=H)&(L>.198),L,999.)
        if len(vals)>0 and vals.min()<best[0]:best=(float(vals.min()),p.tolist(),C[mask][vals.argmin()].tolist())
    # Ray vs any nonvertical triangles covering the exact tread position.
    mask=(abs(normal[:,2])>1e-6)&(hi[:,:2]>=P.min(axis=0)[:2]).all(axis=1)&(lo[:,:2]<=P.max(axis=0)[:2]).all(axis=1)
    a=raw[mask];n=normal[mask]
    for p in P:
        take=((a[:,:,:2].min(1)<=p[:2]).all(axis=1)&(a[:,:,:2].max(1)>=p[:2]).all(axis=1))
        if not take.any():continue
        q=a[take];r=n[take]
        z=((q[:,0]-p)*r).sum(axis=1)/r[:,2]
        inside=(z>.198)
        v=p+np.stack((z*0,z*0,z),axis=-1)
        for i in range(3):
            inside&=(np.cross(q[:,i]-q[:,i-1],v-q[:,i-1])*r).sum(axis=1)>-1e-10
        if inside.any() and z[inside].min()<best[0]:
            best=(float(z[inside].min()),p.tolist(),q[inside][z[inside].argmin()].mean(0).tolist())
    return best
def survey(P):
    r={}
    for h in (.395,.765,1.21,1.65,1.827):
        best=(999.,None,None)
        for i in range(0,len(P),24):
            pts=P[i:i+24]+(0.,0.,h);a=pts.min(axis=0)-.65;b=pts.max(axis=0)+.65
            mask=((C-ext)<=b).all(axis=1)&((C+ext)>=a).all(axis=1)
            if mask.any():
                local=np.einsum('abi,bji->abj',pts[:,None,:]-C[mask],R[mask])
                ds=np.linalg.norm(np.maximum(0.,abs(local)-W[mask]),axis=-1)
                ii,jj=np.unravel_index(ds.argmin(),ds.shape)
                if ds[ii,jj]<best[0]:best=(float(ds[ii,jj]),pts[ii].tolist(),C[mask][jj].tolist())
            mask=(lo<=b).all(axis=1)&(hi>=a).all(axis=1)
            if mask.any():
                ds=dist(pts,raw[mask]);ii,jj=np.unravel_index(ds.argmin(),ds.shape)
                if ds[ii,jj]<best[0]:best=(float(ds[ii,jj]),pts[ii].tolist(),raw[mask][jj].mean(0).tolist())
        r[str(h)]=best
    return r
report={'instance_count':len(C),'triangles':len(T)//3,
    'bounds':[np.minimum((C-ext).min(0),lo.min(0)).tolist(),np.maximum((C+ext).max(0),hi.max(0)).tolist()],
    'route_source':mod.walks(),'views':mod.viewpoints(),'routes':{},
    'method':'Local OBB and triangle distances at 0.395,0.765,1.21,1.65 and 1.827 m. Headroom by vertical ray to overhang from authored feet; no moving people/traffic; 0.05m max centre spacing.'}
print(report['bounds'])
for name,Q in mod.walks().items():
    P=[]
    for a,b in zip(Q,Q[1:]):P.extend(np.linspace(a,b,1+max(1,int(np.ceil(np.linalg.norm(np.array(a)-b)/.05)))))
    P=np.array(P);r=survey(P);c=ceiling(P)
    report['routes'][name]={'samples':len(P),'probes':r,'headroom':c}
    print(name,len(P),'closest',min(r.values()),'headroom',c,flush=True)
(F/('clearance_'+sys.argv[2]+'.json')).write_text(json.dumps(report,indent=1))
