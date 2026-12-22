"""Measure stretch in every warp and weft, anchor errors, and closest panel intervals."""
from pathlib import Path
import sys,time,os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
P=Path(__file__).resolve().parent
sys.path[:0]=[str(P),str(P.parent),str(P.parents[1]/'edit')]
import numpy as n
import draught_stage as original
import draught_refit as trial
def stats(d):
    k,j,w,m,q,v,p,L,*_=d.cloth_index()
    ts=n.linspace(48.05,51.85,122)
    start=time.perf_counter()
    g=n.array([d.cloth_grid(t)[0] for t in ts])
    print(d.__name__, len(ts),'frames',round((time.perf_counter()-start)*1.e3/len(ts),3),'ms/frame')
    delta=n.diff(g,axis=3)
    weft=n.linalg.norm(delta,axis=-1); ratio=n.ptp(weft,axis=0)/weft.mean(0)
    vals=n.percentile(ratio,[50,90,99,99.9,100])
    print('weft width % p50 p90 p99 p99.9 p100',n.round(vals*100.,2),'backfolds',int((delta[...,0]<0.).sum()))
    J=n.unravel_index(ratio.argmax(),ratio.shape)
    A=weft[(slice(None),)+J]
    print('worst i,j,k',n.array(J),n.round([delta[(idx,)+J] for idx in [A.argmin(),A.argmax()]],4))
    print('worst tension drift % by row',n.ptp(weft,axis=0).max((0,2)).round(4))
    print('warp err',abs(n.linalg.norm(n.diff(g,axis=2),axis=-1)/(n.diff(v,axis=1)*L)-1.).max())
    p=g[...,0].reshape(len(ts),4,12,-1)
    print('closest',n.min(p[:,:,1:].min(-1)-p[:,:,:-1].max(-1)),'outer gap',min(p.min()-141.85,161.15-p.max()))
    speed=n.diff(g,axis=0)/(ts[1]-ts[0])
    print('peak speed,accel',n.linalg.norm(speed,axis=-1).max(),n.linalg.norm(n.diff(speed,axis=0)/(ts[1]-ts[0]),axis=-1).max())
    print('median travel by line',n.round(n.median(n.ptp(g[:,:,-1,:,1],axis=0).reshape(4,-1),axis=1),4))
if __name__=='__main__':stats(original);stats(trial)