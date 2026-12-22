"""Track review. Never include still-photo file inserts. Tests actual model at each frame."""
from cut import *
from fieldcheck import *
from check import groups
import sys,contextlib,io
def test(routes,groups,idmap=MODULES):
    totals={}
    pts=np.vstack([v for k,v in routes.items()])
    target=np.hstack([np.full(len(v),j) for j,v in enumerate(routes.values())])
    labels=list(routes.keys())
    # 8m broad-phase bins; only nearby geometry enters the exact tests below.
    cells=(pts[:,:2]//8).astype(np.int32);keys=cells[:,0]+4096*cells[:,1]
    order=np.argsort(keys);starts=np.where(np.diff(keys[order]))[0]+1
    blocks=np.split(order,starts)
    elev=(1.,)
    rad=np.asarray([.141])
    rr=float(rad.max())
    corners=np.array([[*np.min(pts[g],axis=0),*np.max(pts[g],axis=0)] for g in blocks])
    supply=np.full(len(pts),np.inf)
    corners[:,:3]+=np.asarray([-rr,-rr,-.26]);corners[:,3:]+=np.asarray([rr,rr,1.8])
    badset=defaultdict(list)
    for name,ns,tt in groups:
        t0=time.time();n=sum(len(q) for q in ns);tn=len(tt)//3
        assert all(np.isfinite(q).all() for q in ns+[tt])
        totals[name]=dict(instances=n,triangles=tn)
        for it,A in enumerate(ns+[tt]):
            if not len(A):continue
            if it==5:
                tr=A[:,:3].reshape(-1,3,3)
                lo=tr.min(axis=1);hi=tr.max(axis=1)
            else:
                pivot=A[:,:3]
                mat=A[:,3:12].reshape(-1,3,3)
                lengths=np.linalg.norm(mat,axis=-1)
                axes=mat/np.maximum(lengths[:,:,None],1e-9)
                half=lengths*np.asarray([[.5,.5,.5],[1.,1.,1.],[1.,1.,.5],[1.,1.,.5],[1.,1.,1.]])[it]
                box=np.sum(np.abs(axes)*half[:,:,None],axis=1)
                lo=pivot-box;hi=pivot+box
            x0,y0,z0=lo.T;x1,y1,z1=hi.T
            close=((x1>pts[:,0].min()-rr)&(y1>pts[:,1].min()-rr)&(z1>-.26+pts[:,2].min())&(x0<pts[:,0].max()+rr)&(y0<pts[:,1].max()+rr)&(z0<pts[:,2].max()+1.82))
            shortlist=np.where(close)[0]
            if not len(shortlist):continue
            x0,y0,z0=lo[shortlist].T;x1,y1,z1=hi[shortlist].T
            for (a,b,c,x,y,z),g in zip(corners,blocks):
                s=shortlist[(x1>=a)&(y1>=b)&(z1>=c)&(x0<=x)&(y0<=y)&(z0<=z)]
                if not len(s):continue
                for i in range(0,len(s),1024):
                    q=s[i:i+1024];pp=pts[g]


                    ok=np.all((pp[:,None,:2]+rr>=lo[q,:2])&(pp[:,None,:2]-rr<=hi[q,:2]),axis=2)
                    ok&=(pp[:,None,2]+1.8>lo[q,2])&(pp[:,None,2]+.19<hi[q,2])
                    m,k=np.nonzero(ok)
                    if not len(m):continue
                    w=q[k];u=g[m]
                    ii,jj=np.where((pts[u,2,None]+np.asarray(elev)+rad>=lo[w,2,None])&(pts[u,2,None]+np.asarray(elev)-rad<=hi[w,2,None]))
                    if not len(ii):continue
                    k=w[ii];n0=u[ii];p=pts[n0].copy();p[:,2]+=np.asarray(elev)[jj]
                    if it==5:d2=dist_tri(p,tr[k])
                    else:
                        delta=p-pivot[k]
                        qlocal=np.abs(np.einsum('nj,nij->ni',delta,axes[k]))
                        gap=np.maximum(qlocal-half[k],0.);d2=np.sum(gap**2,axis=1)
                    hits=np.flatnonzero(d2<(rad[jj]-EPS)**2)
                    for h in hits:
                        m=int(n0[h]);j=int(k[h]);r=labels[target[m]]
                        if len(badset[r])<6:
                            if any(v['id']==[name,it,j] for v in badset[r]):continue
                            info=dict(id=[name,it,j],eye=(pts[m]+[0.,0.,1.]).round(3).tolist(),bound=np.array([lo[j],hi[j]]).astype(float).round(3).tolist(),level=elev[jj[h]])
                            badset[r].append(info);print(r,info,flush=True)
        print(name,n,tn,round(time.time()-t0,2),flush=True)
    return totals,dict(badset),{},supply
def inspect(tag):
    calibrate()
    scope={}
    trace={};micro={}
    for i,p in enumerate(L):
        cameras=[camera_at(f) for f in range(p['first'],p['last'])]
        XYZ=np.asarray([c.eye for c in cameras]);dirs=np.asarray([c.z for c in cameras])
        assert np.isfinite(XYZ).all()
        trace[p['name']]=XYZ-V([.0,.0,1.0])
        vel=np.linalg.norm(np.diff(XYZ,axis=0),axis=1)*24
        turns=np.degrees(2*np.arcsin(np.linalg.norm(np.diff(dirs,axis=0),axis=1)*.5))*24.
        scope[p['name']]=dict(start=p['first'],end=p['last'],eyefirst=XYZ[0].tolist(),eyelast=XYZ[-1].tolist(),max_mps=round(float(vel.max()),3),peak_turn_deg_per_sec=round(float(turns.max()),3))
        micro[p['name']]=[round(float(vel.sum()/24.),2),round(float(turns.max()),2)]
    with contextlib.redirect_stdout(io.StringIO()):
        totals,issues,_,_=test(trace,groups())
    print('camera probes',sum(map(len,trace.values())),len(L),'shots: static suspects',list(issues.keys()),'extreme pans',[(k,micro[k][1]) for k in micro if micro[k][1]>42.],flush=True)
    data=dict(test='Optical-centre, 14.1 cm stationary envelope over all frames; conservative basic clearance checks. Near contact requires inspection. Does not count actors, moving door, trains or cast.',intervals=scope,suspects=issues,scene=totals)
    (OUT/(tag+'.json')).write_text(json.dumps(data,indent=2),encoding='utf8')
if __name__=='__main__':inspect(sys.argv[1])
