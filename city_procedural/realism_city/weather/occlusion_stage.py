"""Conservative visibility and placement diagnostics for the East washhouse.
No GPU, no rig edits. All rays reference the real edit camera.
"""
from pathlib import Path
import sys,os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ[k]='1'
P=Path(__file__).resolve().parent
sys.path[:0]=[str(P),str(P.parent),str(P.parents[1]/'edit')]
import numpy as np,json
import draught_stage as d
from cut import camera_at,FR

def intersects(eye,target,instances,raw):
    # A transformed unit box is conservative for spheres and pipes.
    # For triangles use a barycentric ray test on the exact static mesh.
    ray=target-eye
    hit=[]
    for idx,o in enumerate(instances):
        if not len(o):continue
        axes=o[:,3:12].astype(float).reshape(-1,3,3)
        size=np.linalg.norm(axes,axis=-1)
        a=axes/np.maximum(size,1.e-8)[:,:,None]
        half=size*np.array([[.5,.5,.5],[1.,1.,1.],[1.,1.,.5],[1.,1.,.5],[1.,1.,1.]])[idx]
        p=np.einsum('nic,nc->ni',a,o[:,:3]-eye)
        q=np.einsum('nic,c->ni',a,ray)
        u=np.where(abs(q)<1.e-10,1.e-10,q)
        lower=np.minimum((p-half)/u,(p+half)/u)
        upper=np.maximum((p-half)/u,(p+half)/u)
        good=np.maximum(.01,lower.max(1))<np.minimum(.998,upper.min(1))
        if good.any():hit.extend([(idx,int(i),o[i,:3].round(3).tolist()) for i in np.where(good)[0]])
    a,b,c=raw.reshape(-1,3,10)[:,:,:3].transpose(1,0,2)
    u=b-a;v=c-a
    h=np.cross(ray,v)
    det=np.sum(u*h,axis=1)
    off=eye-a
    inv=np.where(abs(det)<1.e-10,0.,1./np.where(det==0.,1.,det))
    al=np.sum(off*h,axis=1)*inv
    terms=np.cross(off,u)
    be=(terms@ray)*inv
    t=np.sum(terms*v,axis=1)*inv
    ok=(al>=0.)&(be>=0.)&(al+be<=1.)&(t>.01)&(t<.998)
    if ok.any():hit.append(('tri',int(np.where(ok)[0][0]),np.mean(a[ok],axis=0).round(3).tolist()))
    return hit
def probe(x,y,z=.139):
    inst,raw=d.kept();target=np.array([x,y,z])
    rows=[];good=0;n=0
    for f in range(round(92.5*FR),round(96.*FR),2):
        c=camera_at(f)
        uv=c.project(target)
        if not ((uv>=0)&(uv<=1)).all():continue
        n+=1
        hit=intersects(c.eye,target,inst,raw)
        good+=0 if hit else 1
        rows.append((round(f/FR,4),hit[:3]))
    return [n,good,rows]
def sweep():
    inst,raw=d.kept();details=[]
    for x in [147.235,147.951,148.442,148.88,149.391,149.515,150.016]:
        n,good,h=probe(x,293.884)
        print(x,n,good,[r for r in h if r[1]][:1],flush=True)
        details.append(dict(x=x,frustum_samples=n,clear_samples=good,hits=h))
    (P/'drip_occlusion.json').write_text(json.dumps(details,indent=1),encoding='utf8')
if __name__=='__main__':sweep()
