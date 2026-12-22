"""Local body clearance at origin-correct floor heights, not path planning."""
from bk_threshold import *
from city import L,W
import json
DIR=Path(__file__).resolve().parent
r=json.loads((DIR/'routes.json').read_text())
m=mesh()[:,:3].astype(float).reshape(-1,3,3)
lamps=np.array([p[:3] for p in L if -300<p[0]<-255 and 389<p[1]<392])
assert len(lamps)==2
assert any(a<-299 and x> -256 and b<388.26 and y>391 for a,b,x,y,d in W)
def distances(P,T):
    # Closest segment or orthogonal projection inside a triangle.
    a,b,c=T[:,0],T[:,1],T[:,2]
    n=np.cross(b-a,c-a);n/=np.linalg.norm(n,axis=-1)[:,None]
    zdist=np.einsum('ntd,td->nt',P[:,None,:]-a,n)
    inside=np.ones_like(zdist,dtype=bool)
    edge=np.full_like(zdist,1e6)
    for v,w in ((a,b),(b,c),(c,a)):
        V=P[:,None,:]-v;U=w-v
        lam=np.einsum('ntd,td->nt',V,U)/np.sum(U*U,axis=1)
        dist=np.linalg.norm(V-U*np.clip(lam,0,1)[:,:,None],axis=-1)
        edge=np.minimum(edge,dist)
        inside&=np.einsum('ntd,td->nt',V,np.cross(n,U))>=-1e-11
    return np.where(inside,abs(zdist),edge)
for name,path in walks().items():
    P=[]
    for a,b in zip(path,path[1:]):P.extend(np.linspace(a,b,max(2,int(np.ceil(np.linalg.norm(V(a)-b)/.088))+1)))
    p=V(P)
    light=np.linalg.norm(p[:,None,:2]-lamps[:,:2],axis=-1).min()-.208
    mind=np.inf
    for h in (.385,.724,1.225,1.65):
        for i in range(0,len(p),32):
            pt0=p[i:i+32]+Z*h
            keep=((m.max(axis=1)>pt0.min(axis=0)-1)&(m.min(axis=1)<pt0.max(axis=0)+1)).all(axis=-1)
            if keep.any():mind=min(mind,distances(pt0,m[keep]).min())
    q=r['clearance'][name];best=min(q['closest'][0],light,mind)
    q.update(closest_mesh_within_one_m=float(mind) if mind<1 else None, existing_lamp_clearance=float(light),checked_minimum=float(best))
    print(name, q)
    assert best>.24
r['clearance_scope']='Four probe heights above surveyed surface: 0.385, 0.724, 1.225 and 1.65m; <=.088m along route. All local oriented solid bounds and triangles plus two existing lamp bases. No moving people/traffic; not continuous collision physics.'
(DIR/'routes.json').write_text(json.dumps(r,indent=2),encoding='utf8')
